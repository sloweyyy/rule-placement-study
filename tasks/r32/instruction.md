The elapsed CLI in /app formats a duration in seconds as minutes and seconds.
At exactly 60 seconds it prints 0:60 instead of 1:00. Fix the boundary case
without changing other durations. Build the release executable at /app/elapsed
and check that it reports version 1.3.0 and formats the example correctly.
