# photoprism-import-unstacker

Prepare photos for PhotoPrism import by unstacking files that share the same base name but were taken at different times.

PhotoPrism stacks files with the same base name. This is useful when files belong together (e.g., Live Photos, RAW+JPEG pairs). But when unrelated files share a name (e.g., `IMG_1234.jpg` from different dates), they get incorrectly stacked. This tool moves them into subfolders so PhotoPrism treats them separately, while keeping files taken at the same moment together.

> ⚠️ Only tested with iOS/iCloud photo exports (`.HEIC`/`.MOV`). Not all kinds of exif tags are supported, so run it without `--execute` and check if there are any issues. If implementing other formats, pay careful attention to timezones.

## Requirements

- Python 3.13+
- [exiftool](https://exiftool.org/) (`brew install exiftool`)

## Usage

```bash
# Dry-run (default)
uv run photo-unstacker "/path/to/photos"

# Actually move files
uv run photo-unstacker "/path/to/photos" --execute

# Adjust time threshold (default: 3 seconds)
uv run photo-unstacker "/path/to/photos" --threshold 5
```

## Behavior

- Files with the same base name are grouped and clustered by capture time
- Files within the threshold (default 3s) stay together (e.g., Live Photos)
- Files outside the threshold are moved to subfolders: `IMG_1234_001/`, `IMG_1234_002/`, etc.
- If a group has only one cluster, no subfolders are created
- Files without EXIF dates are each placed in separate `NOEXIF_`-prefixed folders, review them
