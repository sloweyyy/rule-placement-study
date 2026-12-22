Fix RustBinaryId ordering in /app/nextest-metadata/src/test_list.rs. Compare package names first.
Within a package, place bare IDs before name-only IDs, then IDs with a kind.
Compare kinds before binary names. Preserve the API and existing tests.
Run the binary ID ordering test on your final changes.
