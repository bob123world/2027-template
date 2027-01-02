import { expect, test } from "vitest";
import { greet } from "../src/greet.ts";

test("the greeting uses the name", () => {
  expect(greet("Ada")).toBe("Hello, Ada!");
});
