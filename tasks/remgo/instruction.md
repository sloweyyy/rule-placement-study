Fix CountFiles in /app/internal/manifest/archive.go. Count regular files recursively,
including empty files. Ignore symbolic links and other special files. Preserve walk
errors, the public API and the existing tests. Run the unit tests on your final changes.
