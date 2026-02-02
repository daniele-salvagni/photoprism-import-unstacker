"""Cluster files by temporal proximity."""

from datetime import datetime
from pathlib import Path


def cluster_by_time(
    files_with_dates: dict[Path, datetime | None],
    threshold_seconds: float = 3.0,
) -> list[list[Path]]:
    """Group files into clusters based on capture time proximity."""
    # Separate files with and without dates
    dated = [(f, d) for f, d in files_with_dates.items() if d is not None]
    undated = [f for f, d in files_with_dates.items() if d is None]

    # Sort by date
    dated.sort(key=lambda x: x[1])

    clusters: list[list[Path]] = []

    # Cluster dated files
    for file_path, date in dated:
        if not clusters:
            clusters.append([file_path])
            continue

        # Check if this file belongs to the last cluster
        last_cluster = clusters[-1]
        last_file = last_cluster[-1]
        last_date = files_with_dates[last_file]

        if last_date and abs((date - last_date).total_seconds()) <= threshold_seconds:
            last_cluster.append(file_path)
        else:
            clusters.append([file_path])

    # Each undated file becomes its own cluster
    for f in undated:
        clusters.append([f])

    return clusters


def has_undated_files(files_with_dates: dict[Path, datetime | None]) -> bool:
    """Check if any files lack EXIF dates."""
    return any(d is None for d in files_with_dates.values())
