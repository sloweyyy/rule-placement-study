// Modified for the rule-placement-study benchmark, 2026: excerpt and changes for the experiment. See THIRD_PARTY.md.

package bundle

import (
	"archive/zip"
	"fmt"
	"io"
)

// ExtractShareFromZip opens a bundle ZIP and reads the share text from the
// README.txt inside it.
func ExtractShareFromZip(zipPath string) ([]byte, error) {
	r, err := zip.OpenReader(zipPath)
	if err != nil {
		return nil, nil
	}
	defer r.Close()

	for _, f := range r.File {
		if f.Name != "README.txt" && f.Name != "LEEME.txt" {
			continue
		}

		rc, err := f.Open()
		if err != nil {
			return nil, fmt.Errorf("opening %s in zip: %w", f.Name, err)
		}

		data, err := io.ReadAll(rc)
		if closeErr := rc.Close(); closeErr != nil && err == nil {
			err = closeErr
		}
		if err != nil {
			return nil, fmt.Errorf("reading %s from zip: %w", f.Name, err)
		}

		return data, nil
	}

	return nil, fmt.Errorf("no README file (.txt) found in zip")
}
