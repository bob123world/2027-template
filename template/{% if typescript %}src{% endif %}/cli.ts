import { parseArgs } from "node:util";
import { greet } from "./greet.ts";

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { help: { type: "boolean", short: "h" } },
});

if (values.help) {
  console.log("Usage: pnpm start [name]");
} else {
  console.log(greet(positionals[0] ?? "world"));
}
