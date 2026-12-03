# Changes

## 3.0.0

- Dropped py3.10 compatibility.
- Moved to pyproject.toml based project setup.

### Backwards incompatibility

We dropped support for media file handling via CDSTAR.

The recommended way to associate media files with a Dicionaria dictionary still is a properly
filled in CLDF MediaTable. But rather than reference files uploaded to CDSTAR, Download_URLs should
now point to files deposited on Zenodo.
