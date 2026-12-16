import { afterEach, describe, it, vi } from "vitest";
import { expect } from "@storybook/test";
import { render, screen } from "@testing-library/react";
import Home from "./page";

describe("Home page", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("renders heading and platform runtime status", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn((input: string) =>
        Promise.resolve({
          ok: true,
          status: 200,
          json: () =>
            Promise.resolve(
              input.includes("/api/platform")
                ? {
                    name: "eaip-platform",
                    version: "0.0.2",
                    environment: "local",
                    phase: "running",
                    plugins: [],
                    capabilities: [],
                    feature_flags: [],
                  }
                : {
                    status: "healthy",
                    component: "platform",
                    message: "no health checks registered",
                  },
            ),
        }),
      ),
    );

    render(<Home />);
    await expect(screen.getByRole("heading")).toBeDefined();
    await expect(await screen.findByText(/eaip-platform v0\.0\.2/)).toBeDefined();
    await expect(
      screen.getByText(/healthy \(no health checks registered\)/),
    ).toBeDefined();
  });
});
