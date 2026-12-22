# Beacon

Beacon serves a health response on the loopback interface. It defaults to port 8080.

The --mode option prints development or release. The --check-port option
takes a decimal port and exits without starting the listener. It prints
valid and exits 0 for a usable port, or prints invalid and exits 2.
