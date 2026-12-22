Fix route resolution in router.ts. For each input path, trim surrounding whitespace and match without regard to case. Return the configured handler name in uppercase for known paths and NOT_FOUND for everything else. Preserve input order, duplicates and the existing one-line-per-path output. Keep the change in router.ts.

Run a TypeScript type check on the final patch.
