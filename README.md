# MY-QVAULT

**Encrypt today. Protect tomorrow.**

MY-QVAULT is a source-available, local-first encryption application for Windows and Linux, designed to protect files and folders using modern cryptography and hybrid post-quantum public-key encryption.

Protect personal documents, secure backups and exchange confidential files without relying on external servers or sharing passwords with recipients.

**No accounts. No cloud dependency. Your data stays under your control.**

Free for personal and non-commercial use. Commercial licensing is available upon request.

## Features

- File and folder encryption and restoration.
- Dedicated `.zqvault` encrypted archive format.
- Passphrase-based encryption.
- Hybrid public-key encryption using ML-KEM-768 + X25519.
- Passphrase-protected private identities.
- Public-key export for secure file sharing.
- Desktop graphical interface supporting 20 languages.
- Command-line interface (CLI).
- Local and offline operation.
- Windows and Linux support.

## Download & Installation

Download the latest packages from the [GitHub Releases](../../releases) section.

### Windows (x64)

Download and run the `.exe` installer, then follow the installation instructions.

Python and Tk are included. No separate Python installation is required.

### Linux (Ubuntu / Linux Mint amd64)

Download the `.deb` package and install it using your system's software manager or the terminal:

```bash
sudo apt install ./my-qvault_*_amd64.deb
```

The source code is also available in this repository.

## How It Works

MY-QVAULT provides two protection methods.

### Passphrase Protection

Encrypt individual files or entire folders using a personal passphrase. The same passphrase is required to restore the encrypted archive.

Suitable for personal documents, backups, external drives, NAS systems and cloud storage.

### Hybrid Public-Key Protection

Encrypt files using the recipient's public key without exchanging a shared password.

The recipient decrypts the archive using their corresponding private identity, protected by their own personal passphrase.

Public keys can be shared. Private identities and their passphrases must remain confidential.

## Post-Quantum Security

MY-QVAULT combines two cryptographic mechanisms for public-key protection:

- **ML-KEM-768:** a post-quantum key encapsulation mechanism standardized by NIST under FIPS 203.
- **X25519:** an established classical elliptic-curve key agreement mechanism.

This hybrid approach is designed to address emerging cryptographic threats, including Harvest Now, Decrypt Later (HNDL) attacks, where encrypted information collected today could potentially be decrypted in the future.

## Documentation

User guides are included with the distribution, covering installation, file protection, archive restoration, identity management and secure file sharing.

## Project Status

MY-QVAULT is under active development and currently distributed as a pre-release.

The installers are not digitally signed. SHA-256 checksums are provided with the release packages.

The application has not undergone an independent security audit. Always test encryption and restoration before relying on it for critical data, and maintain secure backups of your passphrases and private identities.

## Licensing

MY-QVAULT is distributed under a dual licensing model: a free Community Non-Commercial License and a separate Commercial License.

### Community Non-Commercial License

The Community Edition is available free of charge for:

- Personal and private use.
- Non-commercial projects.
- Non-commercial education and research.
- Source code inspection and study.
- Personal, non-commercial modifications.
- Non-commercial redistribution of unmodified copies, subject to the license terms.

Public redistribution of modified versions requires prior written authorization.

The Community License does not grant permission for commercial, business or professional use.

### Commercial License

A separate written commercial license is required for:

- Business and professional use.
- Internal use within commercial organizations.
- Enterprise deployment.
- Integration into commercial products or services.
- Commercial redistribution, resale or sublicensing.
- Providing paid services using MY-QVAULT.
- Commercial exploitation of modified or derivative versions.

Commercial licensing terms are negotiated individually.

For commercial licensing, business inquiries or integration requests, please contact:

**zetalvx_contact@proton.me**

### Third-Party Licenses

The MY-QVAULT Community Non-Commercial License applies to the original project code and materials owned by ZetaLvX.

Third-party libraries, dependencies and runtime components retain their respective licenses.

The Go components are covered by their original BSD 3-Clause License. Other dependencies retain the licenses provided with their respective source code.

For further details, see:

- [LICENSE](LICENSE) — MY-QVAULT Community Non-Commercial License.
- [LICENSE-Go](LICENSE-Go) — Go license.
- [vendor/](vendor/) — Third-party dependencies and associated licenses.

MY-QVAULT is source-available software. Public access to the source code does not constitute permission for unrestricted commercial use.

## Contributions & Feedback

Bug reports, suggestions, compatibility testing and independent security reviews are welcome.

Please report potential security vulnerabilities privately using the contact address below.

## Developer

Developed by **ZetaLvX**.

- Website: [zetalvx.com](https://zetalvx.com)
- YouTube: [ZetaLvX](https://www.youtube.com/@zetalvx)
- Contact: zetalvx_contact@proton.me

Copyright © 2026 ZetaLvX. All rights reserved.

---

**MY-QVAULT — Encrypt today. Protect tomorrow.**
