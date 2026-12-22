import {afterEach, vi} from 'vitest'

afterEach(async () => {
  await vi.dynamicImportSettled()
})
;(globalThis as any).IS_REACT_ACT_ENVIRONMENT = true
