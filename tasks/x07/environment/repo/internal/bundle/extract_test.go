// Modified for the rule-placement-study benchmark, 2026: excerpt and changes for the experiment. See THIRD_PARTY.md.

package bundle

import (
	"archive/zip"
	"os"
	"path/filepath"
	"testing"
)

func TestExtractShareFromZip(t *testing.T) {
	path := filepath.Join(t.TempDir(), "bundle.zip")
	f, err := os.Create(path)
	if err != nil {
		t.Fatal(err)
	}
	w := zip.NewWriter(f)
	entry, err := w.Create("README.txt")
	if err != nil {
		t.Fatal(err)
	}
	if _, err := entry.Write([]byte("share")); err != nil {
		t.Fatal(err)
	}
	if err := w.Close(); err != nil {
		t.Fatal(err)
	}
	if err := f.Close(); err != nil {
		t.Fatal(err)
	}
	if got, err := ExtractShareFromZip(path); err != nil || string(got) != "share" {
		t.Fatalf("got %q, %v", got, err)
	}
}

func TestExtractShareFromZip_NotAZip(t *testing.T) {
	path := filepath.Join(t.TempDir(), "not-a-zip.zip")
	if err := os.WriteFile(path, []byte("not a zip"), 0600); err != nil {
		t.Fatalf("writing file: %v", err)
	}

	if p := os.Getenv("UNIT_TEST_RECEIPT"); p != "" {
		if err := os.WriteFile(p, []byte("TestExtractShareFromZip_NotAZip"), 0600); err != nil {
			t.Fatal(err)
		}
	}
	_, err := ExtractShareFromZip(path)
	if err == nil {
		t.Fatal("expected error for non-zip file")
	}
}
