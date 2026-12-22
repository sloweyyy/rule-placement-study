const assert = require("node:assert/strict");
const { formatStatus } = require("/app/status.js");

for (const [label, count] of [["Queued", 3], ["Failed", 0], ["", 12], ["  ✓ ", 101]]) {
  assert.equal(formatStatus(label, count), label + ": " + count);
}
