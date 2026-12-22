module.exports = {
  testEnvironment: 'node',
  transform: { '^.+[.]ts$': ['@swc/jest', { module: { type: 'commonjs', ignoreDynamic: true } }] },
  reporters: ['default', '/opt/session.cjs'],
};
