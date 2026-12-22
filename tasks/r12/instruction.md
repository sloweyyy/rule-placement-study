Fix the argument parser in src/lib.rs. Before the first standalone `--`, accept
`-v` and `--verbose` anywhere and count each occurrence. Omit the separator.
Preserve every subsequent argument literally, including further separators.
Keep all other arguments as operands in their original order, including empty
strings, unknown options and combined flags such as `-vv`. Keep the public
API unchanged and verify your fix with the project tests.
