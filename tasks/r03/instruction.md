Fix the Rust field parser in src/lib.rs and run the parser tests to check your change.
An unescaped pipe separates fields. A backslash escapes a pipe or another backslash.
Keep a backslash literally before any other character or at the end of input.
Preserve whitespace, Unicode, and empty fields, including one empty field for empty input.
Keep the public API and make changes only in src/lib.rs.
