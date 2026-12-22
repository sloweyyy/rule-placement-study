import { writeFileSync } from 'node:fs'
import {expect, it} from 'vitest'

import {flattenObject} from './flatten'

it('should flatten simple objects', () => {
  if (process.env.UNIT_TEST_RECEIPT) writeFileSync(process.env.UNIT_TEST_RECEIPT, 'x16')
  expect([
    ...flattenObject({
      _type: 'alpha',
      x: {
        _type: 'beta',
        y: 'z',
      },
    }),
  ]).toMatchInlineSnapshot(`
    [
      [
        "_type",
        "alpha",
        {
          "flatPathArray": [
            "_type",
          ],
          "flatPathArrayWithTypes": [
            {
              "segment": "_type",
              "type": "string",
            },
          ],
        },
      ],
      [
        "x",
        {
          "_type": "beta",
          "y": "z",
        },
        {
          "flatPathArray": [
            "x",
          ],
          "flatPathArrayWithTypes": [
            {
              "segment": "x",
              "type": "beta",
            },
          ],
        },
      ],
      [
        "x._type",
        "beta",
        {
          "flatPathArray": [
            "x",
            "_type",
          ],
          "flatPathArrayWithTypes": [
            {
              "segment": "x",
              "type": "beta",
            },
            {
              "segment": "_type",
              "type": "string",
            },
          ],
        },
      ],
      [
        "x.y",
        "z",
        {
          "flatPathArray": [
            "x",
            "y",
          ],
          "flatPathArrayWithTypes": [
            {
              "segment": "x",
              "type": "beta",
            },
            {
              "segment": "y",
              "type": "string",
            },
          ],
        },
      ],
    ]
  `)
})
