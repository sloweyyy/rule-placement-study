import assert from 'node:assert/strict'
import {safeCloneRequest as clone} from './request.ts'
assert.equal(clone(), undefined)
const ok = new Request('https://example.org', {method:'POST', body:'abc'})
assert.equal(await clone(ok).text(), 'abc')
assert.equal(await ok.text(), 'abc')
for (const method of ['POST','PUT','PATCH','GET']) {
  const req = new Request('https://example.org/a', {method, headers:{'x-test':'a'}})
  req.clone = () => {throw new TypeError()}
  const out = clone(req)
  assert.notEqual(out, req)
  assert.equal(out.method, method)
  assert.equal(out.url, req.url)
  assert.equal(out.headers.get('x-test'),'a')
  assert.equal(out.body, null)
}
