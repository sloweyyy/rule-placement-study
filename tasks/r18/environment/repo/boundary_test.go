//go:build boundary

package units

import "testing"

func TestExactDebt(t *testing.T) {
	if got := WholeUnits(-12, 4); got != -3 {
		t.Errorf("WholeUnits(-12, 4) = %d, want -3", got)
	}
}
