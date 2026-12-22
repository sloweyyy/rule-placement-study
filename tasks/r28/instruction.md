Fix the CI lint failures in status.js and run lint on the finished changes.
Keep the CommonJS export formatStatus(label, count). Return the label, a colon
and a space, then the count, including zero. Keep the lint settings unchanged
and leave diagnostics enabled.
