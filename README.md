# MY-QVAULT

**Encrypt today. Protect tomorrow.**

MY-QVAULT is an open-source, local-first encryption application for Windows and Linux, designed to protect files and folders using modern cryptography and hybrid post-quantum public-key encryption.

The application allows you to protect personal data, secure backups and exchange confidential files without relying on external servers or sharing passwords with recipients.

No accounts. No cloud dependency. Your data stays under your control.

## Features

- File and folder encryption and restoration.
- Dedicated `.zqvault` encrypted archive format.
- Passphrase-based encryption for personal data and backups.
- Hybrid public-key encryption using **ML-KEM-768 + X25519**.
- Passphrase-protected private identities and public-key export.
- Desktop graphical interface supporting 20 languages.
- Command-line interface (CLI).
- Local and offline operation.
- Windows and Linux support.

## Download & Installation

Download the latest packages from the [GitHub Releases](../../releases) section.

### Windows (x64)

Download and run the `.exe` installer, then follow the installation instructions.

Python and Tk are included.

### Linux (Ubuntu / Linux Mint amd64)

Download the `.deb` package and install it using your system's software manager or the terminal:

```bash
sudo apt install ./my-qvault_*_amd64.deb
```

The complete source code is also available.

## How It Works

MY-QVAULT provides two protection methods:

### Passphrase Protection

Encrypt files or entire folders using a personal passphrase. The same passphrase is required to restore the encrypted archive.

Ideal for personal documents, backups, external drives, NAS and cloud storage.

### Hybrid Public-Key Protection

Encrypt files using the recipient's public key. Only the holder of the corresponding private identity can decrypt the archive.

The recipient's private identity is protected by a personal passphrase that never needs to be shared with the sender.

This allows confidential file exchanges without exchanging a shared password.

## Post-Quantum Security

MY-QVAULT combines two cryptographic mechanisms for public-key protection:

- **ML-KEM-768** — a post-quantum key encapsulation mechanism standardized by NIST under FIPS 203.
- **X25519** — an established classical elliptic-curve key agreement mechanism.

This hybrid approach is designed to address emerging cryptographic threats, including **Harvest Now, Decrypt Later (HNDL)** attacks, where encrypted information collected today could potentially be decrypted in the future.

## Documentation

User guides are included with the distribution, covering installation, encryption, archive restoration, identity management and secure file sharing.

## Project Status

MY-QVAULT is currently in active development and distributed as a pre-release.

The installers are not digitally signed. SHA-256 checksums are provided with the release packages.

The software has not undergone an independent security audit. Always test encryption and restoration before relying on it for critical data, and maintain secure backups of your passphrases and private identities.

## Contributing

Bug reports, suggestions, code contributions and independent security reviews are welcome.

Please report potential security vulnerabilities privately.

## License

Released under the **Apache License 2.0**.

See the [LICENSE](LICENSE) file for details.

Copyright © 2026 ZetaLvX.

## Developer

Developed by **ZetaLvX**.

- Website: [zetalvx.com](https://zetalvx.com)
- YouTube: [ZetaLvX](https://www.youtube.com/@zetalvx)
- Contact: zetalvx_contact@proton.me

---

**MY-QVAULT — Encrypt today. Protect tomorrow.**
