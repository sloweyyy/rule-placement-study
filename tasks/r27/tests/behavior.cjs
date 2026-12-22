const assert = require("node:assert/strict");
const { selectEvents } = require("/app/index.js");
const events = Object.freeze(["1", 1, false, "1", null, 0, undefined].map(
  (type, id) => Object.freeze({ type, id })
));
for (const type of ["1", 1, false, null, 0, undefined, "missing"]) {
  const expected = events.filter(event => event.type === type);
  const result = selectEvents(events, type);
  assert.deepEqual(result, expected);
  expected.forEach((event, i) => assert.equal(result[i], event));
}
assert.deepEqual(selectEvents([], 0), []);
