import assert from 'node:assert/strict'
import {computeWallClockTime as duration} from './utils.ts'
assert.equal(duration([]),0)
for (const [pairs, expected] of [
  [[[1,9],[3,5],[7,12]],11], [[[0,1],[3,5]],3],
  [[[6,7],[1,4],[3,6],[2,3]],6], [[[2,2]],0], [[[1,2],[1,2]],1]
]) {
  const input = Object.freeze(pairs.map(([start,end])=>Object.freeze({start,end})))
  assert.equal(duration(input),expected)
}
