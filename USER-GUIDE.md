# MY-QVAULT — User Guide

## Interface language

Choose one of the 20 languages from the menu below the desktop navigation or at the top of the web page. Language names are displayed in their native languages. Changes take effect immediately and are remembered per user on the desktop and per browser in the web interface. Translations are included in the package. Native system dialogs follow your device settings.

## Installation

**Windows x64.** Run the Windows x64 setup from [Releases](../../releases) and follow the installation instructions. Open **MY-QVAULT - ZETALVX** from the Start menu. Python and Tk are included for the current user. To remove the application, use Windows Settings.

**Ubuntu and Linux Mint x86-64.** Open the DEB package with the software manager or run the following command from your download folder (replace the filename with the exact package you downloaded):

```sh
sudo apt install ./my-qvault_0.5.2_amd64.deb
```

The package manager resolves the required dependencies, including python3-tk. Find **MY-QVAULT - ZETALVX** in the application menu. On a server without a desktop, use the `my-qvault` command.

## Your first passphrase-protected archive

1. Open **Protect → Browse…** next to **File or folder**. To protect a file, select it and press **Open**. To protect a folder, navigate into it and press **Use this folder**. You can also paste the path.
2. Check **Save as**. For example, when protecting Documents, choose Backup.zqvault outside the Documents folder. The destination must not already exist.
3. Press **Create archive**. Choose and confirm a long, random passphrase of at least 12 characters. Save it in your password manager.
4. To verify the backup, select **Open**, choose Backup.zqvault, specify a new restore folder and press **Extract archive**. Enter the same passphrase and compare the extracted files with the originals.

The application keeps the original files. In this mode, the archive passphrase is essential. MY-QVAULT does not generate recovery words.

## Personal identity

Create the identity on the device of the person who will open the archives. Under **Create identity**, choose a filename such as Alice.identity.age and a passphrase to protect it. The file contains the encrypted private key. Make an offline backup and store its passphrase separately. To test recovery on another computer, you need the archive, the backed-up private identity and its passphrase.

Under **Export public key**, select Alice.identity.age, choose Alice.pub as the destination and enter the identity passphrase. You can share Alice.pub with multiple senders and reuse it. Creating a new identity generates different keys. Keep the original identity for existing archives.

## File exchange over the Internet

1. Alice sends Bob only Alice.pub. Before their first exchange, they compare the full SHA-256 fingerprint of the public key file over a phone call using a previously known phone number. On Windows, calculate it with `Get-FileHash -Algorithm SHA256 -LiteralPath ".\Alice.pub"`. On Linux, use `sha256sum -- "Alice.pub"`.
2. Bob opens **Protect**, selects the Photos folder, sets Delivery.zqvault as the destination and chooses Alice.pub under **Advanced options → Public key**. He presses **Create archive**. He does not need Alice's passphrase.
3. Bob sends only Delivery.zqvault as an attachment or cloud link. The archive's external filename is visible, so he can choose a neutral name.
4. Alice downloads the file and opens **Open → Advanced options → Private identity**. She selects Alice.identity.age, chooses a new restore folder, presses **Extract archive** and enters her identity passphrase.
5. To reply, Alice uses Bob's public key. Anyone with Alice.pub can send her an encrypted archive. To verify the sender of an important delivery, compare the archive's fingerprint via an authenticated channel.

## Sending the same document to multiple recipients

To send a document to Alice and Charlie, obtain and verify Alice.pub and Charlie.pub. Protect the original document twice. Create Delivery-A.zqvault using Alice.pub and Delivery-C.zqvault using Charlie.pub, and send each recipient their own archive. This release supports one recipient per archive. To keep an encrypted copy that you can open yourself, create a third archive with your own public key. The sender does not automatically retain access.

For an occasional exchange, you can create a single passphrase-protected archive and communicate the secret separately, for example by voice. Anyone who receives both the archive and its passphrase can open it and share the secret. For a group that collaborates regularly, individual identities avoid a shared password.

## Periodic NAS backups

Create an identity on the recovery computer, copy only its .pub file to the backup server and use that public key for each new archive. Keep the private identity offline. Test the restoration of a small archive before relying on this workflow.

The optional web service performs operations on the server and requires a trusted server. To send an attachment over the Internet, you can simply encrypt it on the desktop and then transfer it using your usual service.

## If restoration fails

Check the original protection method. An archive created without a .pub key requires that archive's passphrase. An archive created using a .pub key requires the corresponding private identity and the passphrase that unlocks it. Choose a new destination and ensure sufficient disk space. Keep the original if the application reports an incomplete or altered archive.

## Licensing

Personal and other permitted non-commercial use is governed by the [Community Non-Commercial License](LICENSE). Commercial, business or professional use requires a separate written commercial license. Contact **zetalvx_contact@proton.me**. Third-party licenses remain unchanged.

See the [technical reference](TECHNICAL-REFERENCE.md) for CLI usage, independent recovery and security limitations.
