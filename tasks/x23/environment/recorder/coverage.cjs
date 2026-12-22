// Capture the exact source read by the compiler.
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const read = fs.readFileSync;
fs.readFileSync = function (file, ...args) {
  const data = read.call(this, file, ...args);
  if (typeof file === "string" && path.resolve(file) === "/app/packages/utils/src/extractLeadingEmoji.ts") {
    fs.writeSync(Number(process.env.COVERAGE_FD), crypto.createHash("sha256").update(data).digest("hex"));
  }
  return data;
};
