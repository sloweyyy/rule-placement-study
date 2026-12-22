Fix WholeUnits in /app/units.go so it returns the number of whole units in a signed
quantity. Round toward negative infinity for every positive unit size, including
when the quantity is negative or zero. Keep the existing behavior for nonpositive
sizes. Preserve the public API and existing tests. Run the unit tests on your final changes.
