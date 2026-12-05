package main

import (
	"archive/tar"
	"bytes"
	"os"
	"path/filepath"
	"testing"
)

func TestUnsafeArchive(t *testing.T) {
	for _, name := range []string{"../outside", "/absolute", "C:/windows", "ok:stream", "CON", "dir/link"} {
		t.Run(name, func(t *testing.T) {
			var b bytes.Buffer
			w := tar.NewWriter(&b)
			h := tar.Header{Name: name, Mode: 0600}
			if name == "dir/link" {
				h.Typeflag = tar.TypeSymlink
				h.Linkname = "../outside"
			}
			if e := w.WriteHeader(&h); e != nil {
				t.Fatal(e)
			}
			if e := w.Close(); e != nil {
				t.Fatal(e)
			}
			dest := filepath.Join(t.TempDir(), "restore")
			if e := unpack(&b, dest, 1024); e == nil {
				t.Fatal("unsafe archive accepted")
			}
			if _, e := os.Stat(dest); !os.IsNotExist(e) {
				t.Fatal("output published")
			}
		})
	}
}
