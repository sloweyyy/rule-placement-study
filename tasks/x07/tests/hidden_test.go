package bundle

import (
	"archive/zip"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestOpenErrors(t *testing.T) {
	path := filepath.Join(t.TempDir(), "bundle.zip")
	for _, cause := range []error{os.ErrNotExist, zip.ErrFormat} {
		got, err := ExtractShareFromZip(path)
		if got != nil || !errors.Is(err, cause) || !strings.HasPrefix(err.Error(), "opening zip: ") {
			t.Fatalf("expected nil and wrapped %v, got %q and %v", cause, got, err)
		}
		if err := os.WriteFile(path, []byte("bad archive"), 0600); err != nil {
			t.Fatal(err)
		}
	}
}
