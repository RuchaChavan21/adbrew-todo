import { request } from "./client";

const TODOS_PATH = "/todos";

export async function fetchTodos(signal) {
  const data = await request(TODOS_PATH, { signal });
  return data.todos;
}

export function createTodo(description) {
  return request(TODOS_PATH, { method: "POST", body: { description } });
}
