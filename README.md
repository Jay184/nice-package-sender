# nice-package-sender

NiceGUI app to send fPKGs to a jailbroken PS4.

## Usage

`uv` is the de-facto standard to run Python applications by now. If you don't have it installed, do yourself a favor and go to [install](https://docs.astral.sh/uv/#installation) it. Don't forget to add it to your `PATH` so you can run it any where on your system.

### Quick start (`uvx`):

```bash
uvx nice-package-sender --storage-secret="secretvalue" --public-base-url="http://192.168.2.123:8080" --package-dir="C:\ps4-packages"
```

### `uv tool`:

```bash
uv tool install nice-package-sender
nice-package-sender --storage-secret="secretvalue" --public-base-url="http://192.168.2.123:8080" --package-dir="C:\ps4-packages"
```

### `uv run`:

```bash
git clone git@github.com:Jay184/nice-package-sender.git
cd nice-package-sender
uv run nice-package-sender --storage-secret="secretvalue" --public-base-url="http://192.168.2.123:8080" --package-dir="C:\ps4-packages"
```

### Environment variables

- `NICE_PACKAGE_SENDER_STORAGE_SECRET` - Storage secret for the webserver
- `NICE_PACKAGE_SENDER_INTERNAL_SOURCE__ENABLED` - Whether to serve local packages
- `NICE_PACKAGE_SENDER_INTERNAL_SOURCE__BASE_URL` - Base URL to send to the PS4 system
- `NICE_PACKAGE_SENDER_INTERNAL_SOURCE__MOUNT_POINT` - Path after the base URL to server PKG files on
- `NICE_PACKAGE_SENDER_INTERNAL_SOURCE__PACKAGE_DIR` - Local directory to scan for PKG files

## Roadmap

- [ ] Allow toggle to use direct-package-install via payload
- [ ] Install packages in a queue
- [ ] Allow external package sources (repositories with metadata)
