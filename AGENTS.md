## Cursor Cloud specific instructions

This repository is **not a software project** — it contains no source code, build system, dependencies, or runnable services.

### Repository contents

| File | Purpose |
|------|---------|
| `Version.txt` | Stores a version string (e.g. `1.1`) |
| `Download.txt` | Stores a Discord CDN URL to a Windows executable |

### Development environment

- **No dependencies** to install (no `package.json`, `requirements.txt`, etc.).
- **No lint, test, or build** commands exist.
- **No services** to start or stop.
- The update script is a no-op (`echo "No dependencies to install"`).

### Workflow

Changes to this repo are limited to updating the version string in `Version.txt` and/or the download URL in `Download.txt`.
