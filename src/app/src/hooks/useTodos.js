import { useCallback, useEffect, useState } from "react";

import { createTodo, fetchTodos } from "../api/todos";

export function useTodos() {
  const [todos, setTodos] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadTodos = useCallback(async (signal) => {
    setIsLoading(true);
    setError(null);
    try {
      setTodos(await fetchTodos(signal));
    } catch (err) {
      if (err.name !== "AbortError") setError(err.message);
    } finally {
      if (!signal?.aborted) setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    loadTodos(controller.signal);
    return () => controller.abort();
  }, [loadTodos]);

  const addTodo = useCallback(
    async (description) => {
      await createTodo(description);
      await loadTodos();
    },
    [loadTodos]
  );

  return { todos, isLoading, error, addTodo };
}
