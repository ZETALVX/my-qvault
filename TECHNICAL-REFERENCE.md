# MY-QVAULT — Technical Reference

[Installation and user guide](USER-GUIDE.md)

## Command-line interface

Run these Linux examples from a folder containing the executable. In PowerShell, use `.\my-qvault.exe` instead of `./my-qvault`. Use example paths that exist on your system.

```sh
./my-qvault encrypt -in Documents -out Backup.zqvault -gzip
./my-qvault decrypt -in Backup.zqvault -out Documents_restored
./my-qvault identity -out personal.identity.age
./my-qvault public -identity personal.identity.age -out personal.pub
./my-qvault encrypt -in Documents -recipient personal.pub -out NASBackup.zqvault
./my-qvault decrypt -in NASBackup.zqvault -identity personal.identity.age -out NASRestore
```

Enter passphrases at the hidden prompt. The `-pass-stdin` flag is intended for frontends using a private UTF-8 pipe. Restoration is limited to 256 GiB per operation and one million entries. For a larger archive, use a value such as `-max-gib 512`. Gzip compression is optional. Empty files and empty folders are supported. For an active database, use a consistent dump. Avoid modifying the source during a backup.

## Format and independent recovery

The archive profile is an age v1 file containing a TAR (Go archive/tar) or gzip-compressed TAR payload. The root file or folder name is stored within the encrypted TAR. The external file size remains visible. The age library handles the algorithms, header, randomness, chunk sequencing and authentication. Passphrase mode uses scrypt. Recipient mode uses the age hybrid ML-KEM-768 + X25519 profile. The private key is an age PQ identity string stored in a passphrase-encrypted age file. The public key is UTF-8 text.

Using an age CLI with PQ support (1.3 or later), decrypt a recipient-protected archive as follows:

```sh
age -d -i personal.identity.age -o recovered.tar NASBackup.zqvault
tar -tf recovered.tar
```

For passphrase mode, omit `-i` and its path. If compression was enabled, choose recovered.tar.gz and use `tar -tzf`. Run the commands separately and inspect the TAR only after the decryption command succeeds. The intermediate TAR contains plaintext. Retain copies of the software, the age specification and your credentials.

## Security boundaries

| Scenario | Behavior |
|---|---|
| Third parties read NAS or cloud storage | They see the encrypted container and its size. The backup server can use the public key alone. |
| Modified or truncated archive | Restoration reads the stream through final verification before publishing the destination folder. |
| Extracted paths | Only regular files and directories with portable relative names are accepted. Links and special files are rejected. Executable permissions, ACLs, NTFS streams and extended attributes are not restored. |
| Compromised computer or shared folder writable by third parties | Credentials and plaintext may be exposed. Use private local paths for identities and restoration. On Windows, check inherited ACLs. |
| Unexpected interruption | Original files remain available. Forced termination may leave .qvault-* files or a temporary .qvault-restore-* directory containing plaintext. |
| Lost credentials or replacement of an archive with an older valid copy | Separate backups, secure credential storage and version control are needed. The format does not authenticate the sender's identity. |

Final publication requires a rename on the same filesystem that refuses to overwrite existing destinations. If a NAS operation fails, create the container on a local disk and copy it to the NAS. Further testing and an independent security audit are needed before relying on the project for critical or irreplaceable data.

## Optional LAN web interface

On Ubuntu Server, run `START_WEB_LINUX.sh` with Bash. It requires Python 3 and OpenSSL. The first launch generates a self-signed certificate. Verify the displayed SHA-256 fingerprint over a trusted SSH connection before accepting the certificate in your browser, or use a certificate that is already trusted.

At the prompt, set the web password for the admin user, which remains valid for the current run. Keep the session open or use tmux. Optional environment variables: `MY_QVAULT_IP`, `MY_QVAULT_PORT` and `MY_QVAULT_WORKSPACE`. Press Ctrl+C to stop the service.

The default workspace is `$HOME/MY-QVAULT-Data`. If upgrading from an earlier distribution, set `MY_QVAULT_WORKSPACE` to your existing workspace path to keep accessing existing files. The launcher does not rename or migrate existing data.

The page lists files in the workspace; **Select** chooses the source. Under **Advanced options**, enter the relative key path. The upload button transfers one file at a time (up to 4 GiB) over HTTPS. Uploaded and restored data are plaintext in the server's data folder: choose a trusted server and a dedicated private directory. The web administrator can download any regular file present in the workspace. Private identities are encrypted files.

The service is intended for one administrator and one job at a time. The upload limit does not apply to files already on the server. Uploads require a filesystem that supports hard links.

On Windows, with an existing PEM TLS certificate and key:

```powershell
py -3 .\web.py --listen 192.168.1.20 --port 8443 --workspace C:\VaultData --cert C:\TLS\cert.pem --key C:\TLS\key.pem
```

Replace the IP address and paths with your own values.

## Licensing

See [LICENSE](LICENSE) for first-party Community Non-Commercial terms and contact **zetalvx_contact@proton.me** for a commercial license. [LICENSE-Go](LICENSE-Go) and the notices in `vendor/` apply separately to third-party components.
