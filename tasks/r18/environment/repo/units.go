// Package units counts groups of a fixed size.
package units

// WholeUnits rounds the ratio down. Invalid sizes return zero.
func WholeUnits(quantity, size int) int {
	if size <= 0 {
		return 0
	}
	return quantity / size
}
