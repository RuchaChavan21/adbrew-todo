import { render, screen } from "@testing-library/react";
import { TodoList } from "./TodoList";

test("renders each todo", () => {
  const todos = [
    { id: "1", description: "Learn Docker" },
    { id: "2", description: "Learn React" },
  ];
  render(<TodoList todos={todos} isLoading={false} error={null} />);

  expect(screen.getByText("Learn Docker")).toBeInTheDocument();
  expect(screen.getByText("Learn React")).toBeInTheDocument();
});

test("shows an empty state when there are no todos", () => {
  render(<TodoList todos={[]} isLoading={false} error={null} />);
  expect(screen.getByText(/no todos yet/i)).toBeInTheDocument();
});

test("shows an error message when loading fails", () => {
  render(<TodoList todos={[]} isLoading={false} error="Server down" />);
  expect(screen.getByRole("alert")).toHaveTextContent("Server down");
});