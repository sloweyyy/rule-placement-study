import {defineProject} from 'vitest/config'

export default defineProject({
  test: {
    name: 'sanity',
    environment: 'jsdom',
    env: {SC_DISABLE_SPEEDY: 'false'},
    globalSetup: ['./test/setup/global.ts'],
    setupFiles: ['./test/setup/environment.ts'],
  },
})
