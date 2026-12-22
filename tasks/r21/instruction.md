Fix the CI type errors in /app/cli.ts and run a TypeScript type check on your final changes.
The CLI must print one line per station code, in input order, including duplicates.
Trim and uppercase each code before lookup. Print the uppercase station name for a known
code and UNKNOWN for any other code, including empty input. With no arguments print nothing.
Keep the station data and project settings unchanged. Do not suppress type errors.
