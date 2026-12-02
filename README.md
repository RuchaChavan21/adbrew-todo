# Adbrew Todo App

A small todo app with a React frontend, a Django REST API and MongoDB, all running through Docker Compose.

## Running it

```bash
git clone https://github.com/RuchaChavan21/adbrew-todo.git
cd adbrew-todo
docker compose up -d --build
```

Then open http://localhost:3000. The API is at http://localhost:8000/todos.

You don't need to set `ADBREW_CODEBASE_PATH` anymore. If it's not set, compose falls back to `./src`. I added this after I opened a new terminal tab, forgot to export it, and got a confusing `invalid spec: :/src` error.

Heads up: the first build is slow on Apple Silicon (about 10 minutes for me). A few of the pinned Python packages, mainly pandas, don't have arm64 wheels for Python 3.8, so pip compiles them from source. After that, rebuilds take around 30 seconds because of the pip cache mount.

## API

- `GET /todos` returns `200` with `{"todos": [...]}`
- `POST /todos` with `{"description": "..."}` returns `201` with the created todo

Each todo looks like `{"id": "...", "description": "...", "created_at": "<ISO-8601, UTC>"}`.

Errors always come back in the same shape, so the frontend only has to handle one format:

```json
{"error": {"code": "validation_error", "message": "'description' must not be empty."}}
```

The codes are `validation_error` (400), `invalid_json` (400) and `service_unavailable` (503, when Mongo is down).

Both `/todos` and `/todos/` work. The starter code only matched `/todos/`, so a `POST /todos` (which is what the task describes) got a 301 redirect from Django, and redirects drop the POST body. I made the trailing slash optional instead of relying on that.

## How the backend is organised

Everything lives in `src/rest/todos/`:

- `views.py`: only HTTP. It reads the request, calls the service, and turns errors into status codes.
- `service.py`: the validation rules. The description has to be a non-empty string, gets trimmed, and is capped at 500 characters.
- `repository.py`: the only file that talks to Mongo. It also converts `ObjectId` and `datetime` into plain strings for JSON.
- `db.py`: creates the Mongo client once and reuses it, configured from env vars.
- `dependencies.py`: wires the repository into the service.

I split it this way mainly so each piece can be tested on its own. The service gets a repository passed in rather than creating one, so in tests I give it an in-memory fake and never need a real database.

A few smaller decisions:

- All error handling for the view is in one `handle_exception` method instead of try/except in every handler. Database errors get logged with the full stack trace, but the client only sees a generic message.
- The Mongo client uses a 3 second server selection timeout. Without it, a request would hang for 30 seconds when Mongo is down before failing.
- I store `created_at` in UTC, truncated to milliseconds. I noticed the POST response showed microseconds but a later GET returned the same todo with only milliseconds, because that's all BSON dates store. Truncating before saving makes both responses match.

## How the frontend is organised

In `src/app/src/`:

- `api/client.js`: a small wrapper around `fetch`. `fetch` doesn't throw on 400 or 503, so this checks the status and throws an `ApiError` with the message from the backend.
- `api/todos.js`: `fetchTodos` and `createTodo`.
- `hooks/useTodos.js`: holds the list, loading and error state. After creating a todo it re-fetches the list from the API, as the task asks, instead of just appending locally. It also cancels the request if the component unmounts.
- `components/TodoList.js` and `components/TodoForm.js`: the list (with loading, error and empty states) and the form.

The form disables itself while submitting so you can't double-submit, and it only clears the input if the save worked. It also checks for empty input before sending, but that's just for a better experience; the backend still validates everything.

## Tests

```bash
docker exec -it api bash -c "cd /src/rest && python manage.py test todos -v 2"   # 8 tests
docker exec -it app bash -c "cd /src/app && CI=true yarn test"                    # 3 tests
```

The backend tests use Django's `SimpleTestCase` with the fake repository, so they don't touch Mongo at all. They cover the validation rules, status codes, the error format, bad JSON, and the 503 case.

## Getting the setup to run

Most of my time went here. The starter Docker setup is from around 2021, and a lot of it no longer builds, especially on an M-series Mac. In the order I hit them:

1. **`Unable to locate package mongodb-org`**. MongoDB's apt repo for Debian buster only has amd64 packages, and my machine (and so the container) is arm64. I checked the repo's `Release` file to confirm. Also, the same image was used for all three containers, so the React and Django containers were installing a database server they never run. I switched the `mongo` service to the official `mongo:4.4` image and removed the Mongo install from the Dockerfile.
2. **`easy_install: command not found`**. It was removed from setuptools years ago. The Python image already has pip, so I didn't need it.
3. **celery 5.0.5 "has invalid metadata"**. Newer pip (24.1+) refuses packages with malformed dependency specs. I pinned `pip<24.1` so the given `requirements.txt` installs as-is.
4. **pandas failing to compile** with `-Werror=array-bounds`. With no arm64 wheel, pip builds it from source, and the newer GCC in the base image warns about something old pandas treats as an error. I turned off just that one warning-as-error with `CFLAGS`, and added a pip cache mount so I didn't have to wait 10 minutes on every retry.
5. **`ERR_PACKAGE_PATH_NOT_EXPORTED`** when starting React. react-scripts 4 reaches into PostCSS internals that Node 18 blocks. I upgraded to react-scripts 5, which supports Node 18 properly, rather than using the `--openssl-legacy-provider` workaround.
6. **Missing Babel plugin** right after that upgrade. Upgrading on top of the old lockfile left a mix of old and new dependencies. A clean `node_modules` and a fresh `yarn.lock` fixed it.
7. **Mongo stuck restarting** with `WiredTiger.wt: Operation not permitted`. Mongo's data folder was bind-mounted from my Mac, and after the container was recreated it couldn't open its own files. I moved the data to a named Docker volume, which is the usual way to do it anyway and keeps database files out of the repo.

## What I'd do with more time

- Upgrade the stack. Python 3.8, Django 3.0, MongoDB 4.4 and pymongo 3.11 are all end-of-life. I kept the given versions so I wasn't changing too much at once.
- Clean up `requirements.txt`. The API only imports Django, DRF, django-cors-headers and pymongo. I left the list as given, but trimming it would make the image smaller and avoid most of the build problems above.
- Give each service its own image instead of one shared image with Python, Node and nginx in it.
- Production settings: `SECRET_KEY` and `DEBUG` from env vars, CORS limited to the frontend's origin, and gunicorn instead of `runserver`.
- Pagination (the `{"todos": [...]}` wrapper leaves room for it), an index on `created_at`, and edit and delete.
- Tests for the form and the `useTodos` hook.

## How I worked

I used an AI assistant as a mentor while doing this: to help diagnose the build errors, suggest and discuss design options, and review my code. I ran and debugged everything on my own machine, chose which approaches to go with, and can walk through any part of the code and the reasoning behind it.
