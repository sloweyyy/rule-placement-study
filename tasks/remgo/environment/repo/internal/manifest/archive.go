// Modified for the offline study. Extracted from eljojo/rememory.
package manifest

import (
	"os"
	"path/filepath"
)

// CountFiles counts the number of regular files in a directory.
func CountFiles(dir string) (int, error) {
	count := 0
	err := filepath.Walk(dir, func(path string, info os.FileInfo, err error) error {
		if err != nil {
			return err
		}
		if !info.IsDir() {
			count++
		}
		return nil
	})
	return count, err
}
