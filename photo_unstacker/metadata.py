"""EXIF metadata extraction using exiftool."""

import re
from datetime import datetime, timedelta
from pathlib import Path

import exiftool


DATE_TAGS = [
    "EXIF:DateTimeOriginal",
    "QuickTime:CreationDate",  # MOV files with timezone (local time)
    # "QuickTime:CreateDate",  # UTC - would mismatch with local time tags
    # "QuickTime:MediaCreateDate",  # UTC - would mismatch with local time tags
    "XMP:DateCreated",
    "EXIF:CreateDate",
]

DATE_FORMATS = ["%Y:%m:%d %H:%M:%S", "%Y-%m-%d %H:%M:%S"]
TZ_PATTERN = re.compile(r"([+-])(\d{2}):(\d{2})$")


def parse_date(value: str) -> datetime | None:
    """Parse a date string, converting to local time if timezone present."""
    if not value or value.startswith("0000"):
        return None
    
    value = value.strip()
    
    # Extract and remove timezone if present (e.g., +02:00)
    # We keep the local time component, discarding the offset
    tz_match = TZ_PATTERN.search(value)
    if tz_match:
        value = value[:tz_match.start()].strip()
    
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value[:19], fmt)
        except ValueError:
            continue
    return None


def extract_dates(files: list[Path]) -> dict[Path, datetime | None]:
    """Extract capture dates from files using exiftool batch processing."""
    if not files:
        return {}

    results = {f: None for f in files}

    try:
        with exiftool.ExifToolHelper() as et:
            metadata_list = et.get_metadata([str(f) for f in files])

            for file_path, metadata in zip(files, metadata_list):
                date = None
                for tag in DATE_TAGS:
                    if tag in metadata:
                        date = parse_date(str(metadata[tag]))
                        if date:
                            break
                results[file_path] = date
    except exiftool.exceptions.ExifToolExecuteError:
        pass  # Return all None dates on error

    return results
