# MY-QVAULT

**Encrypt today. Protect tomorrow.**

![MY-QVAULT Desktop Interface](screenshot/MYQVAULT-SCREEN1.png)

MY-QVAULT is a source-available, local-first file and folder encryption application for Windows and Linux. Protect personal files and backups with a passphrase, or exchange encrypted archives using hybrid post-quantum public-key cryptography without sharing a password.

No account or external encryption service is required.

## Features

- Encrypt and restore individual files or entire folders in the `.zqvault` format.
- Passphrase protection using scrypt.
- Hybrid recipient encryption using ML-KEM-768 + X25519 through the age library.
- Passphrase-protected private identities and public-key export.
- Optional gzip compression.
- Desktop interface with native file and folder selection, supporting 20 languages.
- Command-line interface and optional LAN HTTPS interface.

## Download and first use

Download the appropriate installer from [GitHub Releases](../../releases):

- **Windows x64:** run the EXE installer. Python and Tk are included.
- **Ubuntu / Linux Mint amd64:** open the DEB package in the software manager.

Launch MY-QVAULT, choose **Protect**, select a test file or folder and create an archive. Use **Open** to restore it to a new folder.

## Protection methods

- **Passphrase:** use the same archive passphrase to encrypt and restore personal data.
- **Public key:** encrypt an archive for a recipient using their public key. The recipient needs their corresponding private identity and its passphrase to restore the archive. One recipient is supported per archive.

The archive is an encrypted age v1 file containing TAR data, optionally compressed with gzip. Public-key encryption combines classical and post-quantum mechanisms to address long-term confidentiality risks. It does not authenticate the sender's identity.

## Documentation

- [User guide](USER-GUIDE.md) — installation, encryption, restoration, identities and file sharing.
- [Technical reference](TECHNICAL-REFERENCE.md) — CLI, archive format, independent recovery and the optional web interface.

Select one of the 20 interface languages from the desktop or web language menu.

## Building from source

Build on Linux using Go 1.25 or compatible, Python 3.12+, dpkg-deb and NSIS 3. The native Windows file picker also requires Zig 0.13.0. From the repository root:

```sh
CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -mod=vendor -trimpath -buildvcs=false -o my-qvault .
CGO_ENABLED=0 GOOS=windows GOARCH=amd64 go build -mod=vendor -trimpath -buildvcs=false -o my-qvault.exe .
go test -mod=vendor ./...
python3 test_cli.py
zig c++ -target x86_64-windows-gnu -shared -Os -fno-exceptions -fno-rtti -s native/source_dialog.cpp -o source_dialog.dll -lole32 -lshell32 -luuid
python3 packaging/build.py
```

The packaging script creates installers in `dist/`, downloads a pinned Windows Python runtime and verifies its SHA-256 checksum. For an offline build, supply the runtime archive via `QVAULT_PYTHON_ARCHIVE`. Go dependencies are included in `vendor/`. See the [release guide](RELEASE-GUIDE.md) for publication and checksum instructions.

## Project status

MY-QVAULT is a pre-release project. Installers are unsigned. Verify release packages against the published SHA-256 checksums. The project needs independent security review; test restoration before relying on it for important data. Maintain separate backups of passphrases, private identities and original files.

## Licensing

**Community Non-Commercial License:** free for personal and other permitted non-commercial use, including non-commercial education and research. The source can be inspected and modified for personal non-commercial use. Unmodified copies may be redistributed non-commercially under the license terms; public redistribution of modified versions requires written authorization.

**Commercial License:** any commercial, business or professional use, including internal business deployment, paid services, commercial integration and resale, requires a separate written license from ZetaLvX. Licensing terms are negotiated individually. Contact **zetalvx_contact@proton.me**.

MY-QVAULT is source-available rather than open source. The first-party license is in [LICENSE](LICENSE). Third-party components retain their respective terms, including the Go BSD 3-Clause license in [LICENSE-Go](LICENSE-Go) and the notices in [vendor/](vendor/). Earlier copies lawfully distributed under other licenses remain governed by their applicable terms.

## Developer

Developed by **ZetaLvX** · [YouTube](https://www.youtube.com/@zetalvx) · [zetalvx.com](https://zetalvx.com)

Copyright © 2026 ZetaLvX. All rights reserved.
