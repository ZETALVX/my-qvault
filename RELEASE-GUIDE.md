# MY-QVAULT — Release Guide

1. Extract the source ZIP and upload the contents of the MY-QVAULT folder to the root of the GitHub repository, including LICENSE, LICENSE-Go, vendor and packaging.
2. Build both installers following the instructions in [README.md](README.md). Do not reuse installers containing a different license or older documentation.
3. Create a GitHub release with a tag matching the package version and select **Set as a pre-release**.
4. Attach the Windows setup, Debian package, source ZIP and SHA256SUMS.txt. Generate fresh checksums after the final files have been built.
5. To verify all checksums, download the three artifacts with their original filenames into the same folder as SHA256SUMS.txt, then run:

```sh
sha256sum -c SHA256SUMS.txt
```

The engine retains the archive format introduced in version 0.3. The source and distributed artifacts must contain the applicable current first-party license alongside all required third-party license and patent notices.
