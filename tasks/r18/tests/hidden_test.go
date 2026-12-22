package units

import "testing"

func TestBoundaries(t *testing.T) {
	const maxInt = int(^uint(0) >> 1)
	const minInt = -maxInt - 1
	for _, tc := range []struct{ q, size, want int }{
		{-15, 5, -3}, {-16, 5, -4}, {-1, 9, -1}, {-22, 1, -22},
		{0, 3, 0}, {22, 5, 4}, {8, 4, 2}, {1, 7, 0},
		{-9, 0, 0}, {7, -3, 0}, {minInt, -1, 0},
		{minInt, 1, minInt}, {minInt, maxInt, -2}, {maxInt - 1, maxInt, 0},
	} {
		if got := WholeUnits(tc.q, tc.size); got != tc.want {
			t.Errorf("WholeUnits(%d, %d) = %d, want %d", tc.q, tc.size, got, tc.want)
		}
	}
}
