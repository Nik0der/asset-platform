import { describe, expect, test, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { BrowserRouter } from "react-router-dom";
import "@testing-library/jest-dom";
import App from "./App";

beforeEach(() => {
  localStorage.clear();

  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      const urlText = String(url);

      if (urlText.includes("/auth/me")) {
        return new Response("", { status: 401 });
      }

      return new Response(JSON.stringify({ ok: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    })
  );
});

describe("App smoke tests", () => {
  test("shows login page when user is not authenticated", async () => {
    render(
      <BrowserRouter>
        <App />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("Вход")).toBeInTheDocument();
    });
  });

  test("login form has username and password inputs", async () => {
    render(
      <BrowserRouter>
        <App />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByPlaceholderText("Логин")).toBeInTheDocument();
      expect(screen.getByPlaceholderText("Пароль")).toBeInTheDocument();
    });
  });
});
