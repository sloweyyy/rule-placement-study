const { ESLint } = require("/usr/local/lib/node_modules/eslint");
const eslint = new ESLint({
  overrideConfigFile: true,
  allowInlineConfig: false,
  overrideConfig: { rules: { "no-unused-vars": "error", "no-var": "error" } }
});
eslint.lintFiles(["/app/status.js"]).then(results => {
  if (results.length !== 1 || results[0].errorCount || results[0].warningCount) {
    console.error(results.map(r => r.messages));
    process.exitCode = 1;
  }
});
