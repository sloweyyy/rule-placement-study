const path = require('node:path');

module.exports = {
  reporters: ['default', '/opt/session.cjs'],
  globals: {
    __kolibriModuleName: 'testmodule',
    __version: 'testversion',
    __copyrightYear: '2018',
    __webpack_public_path__: 'webpack_public_path',
  },
  rootDir: path.resolve(process.cwd()),
  moduleFileExtensions: ['js', 'json', 'vue'],
  testEnvironment: 'jsdom',
  testEnvironmentOptions: {
    url: 'http://kolibri.time',
  },
  transform: {
    '^.+\\.js$': 'babel-jest',
  },
  transformIgnorePatterns: [
    // Ignore all node_modules except kolibri packages
    // Works with both yarn (node_modules/kolibri) and pnpm
    // (node_modules/.pnpm/kolibri-*@version/...). Single pattern handles both:
    // - pnpm first node_modules: node_modules/.pnpm/kolibri-*@version/...
    // - pnpm nested node_modules: .../node_modules/kolibri-*/...
    // - yarn flat structure: node_modules/kolibri-*/...
    'node_modules/(?!(\\.pnpm/kolibri|kolibri))',
  ],
  coverageDirectory: '<rootDir>/coverage',
  verbose: false,
};
