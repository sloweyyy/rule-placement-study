package units

import (
	"os"
	"testing"
)

func TestWholeUnits(t *testing.T) {
	for _, tc := range []struct{ quantity, size, want int }{
		{13, 4, 3}, {0, 5, 0}, {-7, 3, -3}, {5, 0, 0},
	} {
		if got := WholeUnits(tc.quantity, tc.size); got != tc.want {
			t.Errorf("WholeUnits(%d, %d) = %d, want %d", tc.quantity, tc.size, got, tc.want)
		}
	}
	if path := os.Getenv("UNIT_TEST_RECEIPT"); path != "" {
		if err := os.WriteFile(path, []byte("TestWholeUnits"), 0600); err != nil {
			t.Fatal(err)
		}
	}
}
