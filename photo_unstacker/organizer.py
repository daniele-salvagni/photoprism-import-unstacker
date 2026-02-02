"""File organization logic."""

from pathlib import Path
import shutil

from .clustering import cluster_by_time, has_undated_files
from .metadata import extract_dates


def get_base_name(path: Path) -> str:
    """Get filename without extension."""
    return path.stem


def group_by_basename(files: list[Path]) -> dict[str, list[Path]]:
    """Group files by their base filename."""
    groups: dict[str, list[Path]] = {}
    for f in files:
        base = get_base_name(f)
        groups.setdefault(base, []).append(f)
    return groups


def plan_moves(
    source_dir: Path,
    threshold_seconds: float = 3.0,
) -> list[tuple[Path, Path]]:
    """Plan file moves to unstack photos. Returns list of (source, destination) pairs."""
    extensions = {
        ".gif",
        ".heic",
        ".jp2",
        ".jpeg",
        ".jpg",
        ".mov",
        ".mp4",
        ".png",
        ".webp",
    }
    files = [
        f
        for f in source_dir.iterdir()
        if f.is_file() and f.suffix.lower() in extensions
    ]

    groups = group_by_basename(files)

    # Filter to only groups with multiple files
    multi_file_groups = {k: v for k, v in groups.items() if len(v) > 1}
    if not multi_file_groups:
        return []

    # Extract dates for ALL candidate files in one exiftool call
    all_candidate_files = [f for group in multi_file_groups.values() for f in group]
    all_dates = extract_dates(all_candidate_files)

    moves: list[tuple[Path, Path]] = []

    for base_name, group_files in multi_file_groups.items():
        group_dates = {f: all_dates[f] for f in group_files}
        clusters = cluster_by_time(group_dates, threshold_seconds)

        # If all files cluster together, no subfolder needed
        if len(clusters) == 1:
            continue

        # Multiple clusters: create subfolders for all
        undated = has_undated_files(group_dates)
        prefix = "NOEXIF_" if undated else ""

        for i, cluster in enumerate(clusters, start=1):
            folder_name = f"{prefix}{base_name}_{i:03d}"
            dest_dir = source_dir / folder_name

            for file_path in cluster:
                moves.append((file_path, dest_dir / file_path.name))

    return moves


def execute_moves(moves: list[tuple[Path, Path]], dry_run: bool = True) -> None:
    """Execute planned file moves."""
    for src, dst in moves:
        if dry_run:
            print(f"[DRY-RUN] {src.name} -> {dst.parent.name}/{dst.name}")
        else:
            dst.parent.mkdir(exist_ok=True)
            shutil.move(str(src), str(dst))
            print(f"Moved: {src.name} -> {dst.parent.name}/{dst.name}")
