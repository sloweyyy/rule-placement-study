import assert from 'node:assert/strict'
import {flattenObject} from './flatten.ts'
const obj = {a:{_type:'group', b:{c:1, d:null}}, e:false}
const rows = [...flattenObject(obj)]
assert.deepEqual(rows.map(r=>r[0]), ['a','a._type','a.b','a.b.c','a.b.d','e'])
for (const [key,, ctx] of rows) {
  assert.deepEqual(ctx.flatPathArray, key.split('.'))
  assert.deepEqual(ctx.flatPathArrayWithTypes.map(s=>s.segment), key.split('.'))
}
assert.deepEqual(rows[3][2].flatPathArrayWithTypes.map(s=>s.type), ['group','object','number'])
assert.deepEqual([...flattenObject(obj,{compact:true})].map(([k,v])=>[k,v]),
  [['a._type','group'],['a.b.c',1],['a.b.d',null],['e',false]])
