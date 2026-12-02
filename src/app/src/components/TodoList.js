export function TodoList({ todos, isLoading, error }) {
  if (isLoading && todos.length === 0) {
    return <p>Loading todos…</p>;
  }
  if (error) {
    return <p role="alert">Could not load todos: {error}</p>;
  }
  if (todos.length === 0) {
    return <p>No todos yet. Add one below!</p>;
  }
  return (
    <ul>
      {todos.map((todo) => (
        <li key={todo.id}>{todo.description}</li>
      ))}
    </ul>
  );
}
