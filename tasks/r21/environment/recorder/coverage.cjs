// Observe reads by the real compiler, including project and response-file inputs.
const fs = require("node:fs");
const path = require("node:path");
const read = fs.readFileSync;
fs.readFileSync = function (file, ...args) {
  const data = read.call(this, file, ...args);
  if (typeof file === "string" && path.resolve(file) === "/app/cli.ts") {
    fs.writeSync(Number(process.env.COVERAGE_FD), "1");
  }
  return data;
};
