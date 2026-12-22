import {isRecord} from '../../util/isRecord.ts'

type Path = string[]
const toString = (path: Path) => path.join('.')

/**
 * @internal
 */
export interface PathSegmentWithType {
  segment: number | string
  type: string
}

/**
 * @internal
 */
export type PathWithTypes = PathSegmentWithType[]

/**
 * @internal
 */
export interface FlattenOptions {
  /**
   * When compact mode is switched on, object and array fields will not be yielded. They will still
   * be iterated, and their descendant nodes that are primitive types will be yielded.
   */
  compact?: boolean
}

export type FlattenedPair = [
  flatPath: string,
  value: unknown,
  context: {
    /**
     * The node's path as an array.
     */
    flatPathArray: Path

    /**
     * The node's path as an array, enriched with the content type found at each segment.
     */
    flatPathArrayWithTypes: PathWithTypes
  },
]

/**
 * Flatten a Sanity object, yielding a `[flatPath: string, value: unknown]` tuple for every
 * descendant node, found at any depth.
 *
 * This is very similar to `Object.entries`, but it flattens the object and produces a JSONMatch
 * path that reflects the full path of each descendant node.
 *
 * Given the object:
 *
 * ```ts
 * {
 *   x: {
 *     y: 'z'
 *   }
 * }
 * ```
 *
 * This generator will yield:
 *
 * ```ts
 * ['x', { y: 'z' }] // Skipped when operating in compact mode.
 * ['x.y', 'z']
 * ```
 *
 * @internal
 */
export function* flattenObject(
  object: Record<string, unknown>,
  {compact = false}: FlattenOptions = {},
  path: Path = [],
  pathWithTypes: PathWithTypes = [],
): Generator<FlattenedPair> {
  if (path.length !== 0 && !compact) {
    yield [
      toString(path),
      object,
      {
        flatPathArray: path,
        flatPathArrayWithTypes: pathWithTypes,
      },
    ]
  }

  for (const [key, value] of Object.entries(object)) {
    const currentPath = [key]

    const currentPathWithTypes = pathWithTypes.concat({
      segment: key,
      type: readType(value),
    })

    if (Array.isArray(value)) {
      continue
    }

    if (typeof value === 'object' && value !== null) {
      if (isRecord(value)) {
        yield* flattenObject(value, {compact}, currentPath, currentPathWithTypes)
      }
      continue
    }

    yield [
      toString(currentPath),
      value,
      {
        flatPathArray: currentPath,
        flatPathArrayWithTypes: currentPathWithTypes,
      },
    ]
  }
}

function readType(value: unknown): string {
  if (isRecord(value) && '_type' in value && typeof value._type === 'string') {
    return value._type
  }

  if (Array.isArray(value)) {
    return 'array'
  }

  return typeof value
}

