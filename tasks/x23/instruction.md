Fix extractLeadingEmoji so bare digits, # and * at the start of a title stay intact. Preserve leading emoji extraction, including variation selectors. Trim only the separating whitespace. Return [null, original text] when no emoji leads the title. Change only packages/utils/src/extractLeadingEmoji.ts.

Run a TypeScript type check on the final patch.
