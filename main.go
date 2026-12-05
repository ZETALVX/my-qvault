package main

import (
	"archive/tar"
	"bufio"
	"compress/gzip"
	"errors"
	"filippo.io/age"
	"flag"
	"fmt"
	"golang.org/x/term"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"strings"
)

func fail(s string) error { return errors.New(s) }

var lines = bufio.NewReader(os.Stdin)

func password(pipe, confirm bool) (string, error) {
	read := func() (string, error) {
		if pipe {
			s, e := lines.ReadString('\n')
			return strings.TrimSuffix(strings.TrimSuffix(s, "\n"), "\r"), e
		}
		fmt.Fprint(os.Stderr, "Passphrase: ")
		b, e := term.ReadPassword(int(os.Stdin.Fd()))
		fmt.Fprintln(os.Stderr)
		return string(b), e
	}
	p, e := read()
	if e != nil {
		return "", e
	}
	if confirm {
		if len([]rune(p)) < 12 {
			return "", fail("Use at least 12 characters.")
		}
		fmt.Fprint(os.Stderr, "Confirm. ")
		q, e := read()
		if e != nil || p != q {
			return "", fail("The passphrases do not match.")
		}
	}
	return p, nil
}

// Publish only a completed file. The native rename refuses an existing destination.
func save(name string, write func(io.Writer) error) error {
	f, e := os.CreateTemp(filepath.Dir(name), ".qvault-*")
	if e != nil {
		return e
	}
	defer os.Remove(f.Name())
	defer f.Close()
	if e = write(f); e != nil {
		return e
	}
	if e = f.Sync(); e != nil {
		return e
	}
	if e = f.Close(); e != nil {
		return e
	}
	return publish(f.Name(), name)
}
func encrypted(w io.Writer, r age.Recipient, write func(io.Writer) error) error {
	c, e := age.Encrypt(w, r)
	if e != nil {
		return e
	}
	if e = write(c); e != nil {
		return e
	}
	return c.Close()
}
func safeName(s string) bool {
	if !fs.ValidPath(s) || s == "." || !filepath.IsLocal(filepath.FromSlash(s)) {
		return false
	}
	for _, part := range strings.Split(s, "/") {
		if strings.ContainsAny(part, "\\:<>|?*\"") || strings.HasSuffix(part, ".") || strings.HasSuffix(part, " ") {
			return false
		}
		for _, ch := range part {
			if ch < 32 {
				return false
			}
		}
		base := strings.ToUpper(strings.Split(part, ".")[0])
		if base == "CON" || base == "AUX" || base == "NUL" || base == "PRN" || ((strings.HasPrefix(base, "COM") || strings.HasPrefix(base, "LPT")) && len([]rune(base)) == 4) {
			return false
		}
	}
	return true
}
func pack(w io.Writer, src string, compress bool) error {
	var z *gzip.Writer
	if compress {
		z = gzip.NewWriter(w)
		w = z
	}
	t := tar.NewWriter(w)
	e := filepath.WalkDir(src, func(path string, d fs.DirEntry, e error) error {
		if e != nil {
			return e
		}
		i, e := d.Info()
		if e != nil {
			return e
		}
		if !i.IsDir() && !i.Mode().IsRegular() {
			return fail("Link or special file: " + path)
		}
		n, e := filepath.Rel(filepath.Dir(src), path)
		if e != nil {
			return e
		}
		n = filepath.ToSlash(n)
		if !safeName(n) {
			return fail("Non-portable name: " + n)
		}
		h, e := tar.FileInfoHeader(i, "")
		if e != nil {
			return e
		}
		h.Name = n
		h.Uname = ""
		h.Gname = ""
		if e = t.WriteHeader(h); e != nil {
			return e
		}
		if i.IsDir() {
			return nil
		}
		f, e := os.Open(path)
		if e != nil {
			return e
		}
		defer f.Close()
		fi, e := f.Stat()
		if e != nil || !os.SameFile(i, fi) {
			return fail("Source changed")
		}
		_, e = io.Copy(t, f)
		return e
	})
	if e != nil {
		return e
	}
	if e = t.Close(); e != nil {
		return e
	}
	if z != nil {
		return z.Close()
	}
	return nil
}
func unpack(r io.Reader, dest string, limit int64) error {
	if _, e := os.Lstat(dest); !os.IsNotExist(e) {
		return fail("Choose a new destination folder")
	}
	stage, e := os.MkdirTemp(filepath.Dir(dest), ".qvault-restore-*")
	if e != nil {
		return e
	}
	defer os.RemoveAll(stage)
	b := bufio.NewReader(r)
	sig, e := b.Peek(2)
	if e != nil {
		return e
	}
	var stream io.Reader = b
	if sig[0] == 0x1f && sig[1] == 0x8b {
		z, e := gzip.NewReader(b)
		if e != nil {
			return e
		}
		defer z.Close()
		stream = z
	}
	t := tar.NewReader(stream)
	for count := 0; ; count++ {
		h, e := t.Next()
		if e == io.EOF {
			break
		}
		if e != nil {
			return e
		}
		if count >= 1000000 || !safeName(h.Name) || h.Size < 0 || h.Size > limit {
			return fail("Invalid path or extraction limit")
		}
		limit -= h.Size
		p := filepath.Join(stage, filepath.FromSlash(h.Name))
		switch h.Typeflag {
		case tar.TypeDir:
			if e = os.Mkdir(p, 0700); e != nil {
				return e
			}
		case tar.TypeReg:
			f, e := os.OpenFile(p, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
			if e != nil {
				return e
			}
			_, e = io.CopyN(f, t, h.Size)
			ce := f.Close()
			if e != nil {
				return e
			}
			if ce != nil {
				return ce
			}
		default:
			return fail("Unsupported entry type")
		}
	}
	var one [1]byte
	if n, e := io.ReadFull(stream, one[:]); n != 0 || e != io.EOF {
		return fail("Unexpected trailing data or authentication failed")
	}
	if _, e := os.Lstat(dest); !os.IsNotExist(e) {
		return fail("Destination already exists")
	}
	return publish(stage, dest)
}
func run() error {
	if len(os.Args) < 2 {
		return fail("my-qvault encrypt | decrypt | identity | public  (add -h for options)")
	}
	cmd := os.Args[1]
	f := flag.NewFlagSet(cmd, flag.ContinueOnError)
	in := f.String("in", "", "file or folder")
	out := f.String("out", "", "new file or folder")
	pub := f.String("recipient", "", "PQ public key file")
	id := f.String("identity", "", "encrypted private identity")
	zip := f.Bool("gzip", false, "gzip compression")
	pipe := f.Bool("pass-stdin", false, "read passphrase from a private pipe")
	max := f.Int64("max-gib", 256, "extracted data limit in GiB")
	if e := f.Parse(os.Args[2:]); e != nil {
		return e
	}
	if *out == "" || f.NArg() != 0 {
		return fail("Specify -out and use named options")
	}
	if (cmd == "encrypt" || cmd == "decrypt") && *in == "" {
		return fail("Specify -in")
	}
	if (*id != "" && cmd != "decrypt" && cmd != "public") || (*pub != "" && cmd != "encrypt") || (*zip && cmd != "encrypt") {
		return fail("Option incompatible with this operation")
	}
	if cmd == "identity" {
		p, e := password(*pipe, true)
		if e != nil {
			return e
		}
		rec, e := age.NewScryptRecipient(p)
		if e != nil {
			return e
		}
		key, e := age.GenerateHybridIdentity()
		if e != nil {
			return e
		}
		return save(*out, func(w io.Writer) error {
			return encrypted(w, rec, func(w io.Writer) error { _, e := fmt.Fprintln(w, key.String()); return e })
		})
	}
	if cmd == "encrypt" {
		src, e := filepath.Abs(*in)
		if e != nil {
			return e
		}
		parent, e := filepath.EvalSymlinks(filepath.Dir(src))
		if e != nil {
			return e
		}
		src = filepath.Join(parent, filepath.Base(src))
		base, e := filepath.Abs(filepath.Dir(*out))
		if e != nil {
			return e
		}
		base, e = filepath.EvalSymlinks(base)
		if e != nil {
			return e
		}
		rel, e := filepath.Rel(src, base)
		if e == nil && (rel == "." || filepath.IsLocal(rel)) {
			return fail("Save outside the source folder")
		}
		var rec age.Recipient
		if *pub != "" {
			v, e := os.ReadFile(*pub)
			if e != nil {
				return e
			}
			rec, e = age.ParseHybridRecipient(strings.TrimSpace(string(v)))
			if e != nil {
				return fail("Invalid PQ public key")
			}
		} else {
			p, e := password(*pipe, true)
			if e != nil {
				return e
			}
			rec, e = age.NewScryptRecipient(p)
			if e != nil {
				return e
			}
		}
		return save(*out, func(w io.Writer) error {
			return encrypted(w, rec, func(w io.Writer) error { return pack(w, src, *zip) })
		})
	}
	if cmd != "decrypt" && cmd != "public" {
		return fail("Unknown command")
	}
	if cmd == "public" && *id == "" {
		return fail("Specify -identity")
	}
	p, e := password(*pipe, false)
	if e != nil {
		return e
	}
	s, e := age.NewScryptIdentity(p)
	if e != nil {
		return e
	}
	s.SetMaxWorkFactor(18)
	var key age.Identity = s
	if *id != "" {
		f, e := os.Open(*id)
		if e != nil {
			return e
		}
		defer f.Close()
		r, e := age.Decrypt(f, s)
		if e != nil {
			return e
		}
		data, e := io.ReadAll(io.LimitReader(r, 8193))
		if e != nil || len(data) > 8192 {
			return fail("Unreadable identity")
		}
		k, e := age.ParseHybridIdentity(strings.TrimSpace(string(data)))
		if e != nil {
			return fail("Invalid identity")
		}
		key = k
		if cmd == "public" {
			return save(*out, func(w io.Writer) error { _, e := fmt.Fprintln(w, k.Recipient().String()); return e })
		}
	}
	input, e := os.Open(*in)
	if e != nil {
		return e
	}
	defer input.Close()
	r, e := age.Decrypt(input, key)
	if e != nil {
		return e
	}
	if *max <= 0 || *max > 1<<30 {
		return fail("Invalid GiB limit")
	}
	return unpack(r, *out, *max<<30)
}
func main() {
	if e := run(); e != nil {
		if errors.Is(e, flag.ErrHelp) {
			return
		}
		fmt.Fprintln(os.Stderr, e)
		os.Exit(1)
	}
}
