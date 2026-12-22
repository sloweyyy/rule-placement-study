Fix split so it removes every consecutive leading U+FEFF and reports whether it removed any. Preserve internal markers, whitespace and the byte helpers’ behavior. Change only packages/util/src/bom.ts.

Run a TypeScript type check on the final patch.
