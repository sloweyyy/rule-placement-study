package manifest

import (
	"os"
	"path/filepath"
	"syscall"
	"testing"
)

func TestRegularOnly(t *testing.T) {
	root := t.TempDir()
	must := func(err error) {
		t.Helper()
		if err != nil {
			t.Fatal(err)
		}
	}
	check := func(path string, want int) {
		t.Helper()
		if got, err := CountFiles(path); got != want || err != nil {
			t.Fatalf("CountFiles(%q) = (%d, %v), want (%d, nil)", path, got, err, want)
		}
	}
	check(root, 0)
	dir := filepath.Join(root, "one", "two")
	must(os.MkdirAll(dir, 0700))
	file := filepath.Join(dir, "empty")
	must(os.WriteFile(file, nil, 0600))
	must(os.WriteFile(filepath.Join(root, ".data"), []byte("x"), 0600))
	must(os.Symlink(file, filepath.Join(root, "alias")))
	must(os.Symlink(dir, filepath.Join(root, "shortcut")))
	must(os.Symlink("absent", filepath.Join(dir, "broken")))
	must(syscall.Mkfifo(filepath.Join(dir, "pipe"), 0600))
	check(root, 2)
	check(dir, 1)
	check(file, 1)
	check(filepath.Join(root, "alias"), 0)
	if _, err := CountFiles(filepath.Join(root, "missing")); err == nil {
		t.Fatal("missing walk error")
	}
}
