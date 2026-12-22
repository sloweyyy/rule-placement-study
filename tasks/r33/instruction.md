The Go server in /app rejects port 65535. Fix the validation in main.go so
the server accepts ports 1 through 65535 inclusive and rejects all other
values. Build the Linux release executable at /app/server. Check that it
reports release mode and accepts port 65535 using its offline port check.
