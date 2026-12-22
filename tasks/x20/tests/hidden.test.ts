import { expect, test } from "bun:test"
import { Bom } from "/app/packages/util/src/bom.ts"

test.each([
  { prefix: "", bom: false, expected: undefined },
  { prefix: "", bom: true, expected: "\uFEFF" },
  { prefix: "\uFEFF", bom: false, expected: "" },
  { prefix: "\uFEFF", bom: true, expected: undefined },
  { prefix: "\uFEFF\uFEFF", bom: false, expected: "" },
  { prefix: "\uFEFF\uFEFF", bom: true, expected: "\uFEFF" },
])("syncBytes(%j)", (row) => {
  const encoder = new TextEncoder()
  const text = "a\uFEFF\u00e9"
  const input = encoder.encode(row.prefix + text)

  expect(Bom.syncBytes(input, row.bom)).toEqual({
    text,
    bytes: row.expected === undefined ? undefined : encoder.encode(row.expected + text),
  })
  expect(input).toEqual(encoder.encode(row.prefix + text))
})

test("split strips only the leading run", () => {
  expect(Bom.split("\uFEFF\uFEFF\uFEFFx\uFEFF")).toEqual({ bom: true, text: "x\uFEFF" })
  expect(Bom.split(" x\uFEFF")).toEqual({ bom: false, text: " x\uFEFF" })
  expect(Bom.join("\uFEFF\uFEFF", true)).toBe("\uFEFF")
})
