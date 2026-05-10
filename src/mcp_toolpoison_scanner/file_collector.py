from __future__ import annotations

import os
from pathlib import Path

IGNORED_DIRECTORIES = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "__pycache__",
}

SUPPORTED_EXTENSIONS = {
    ".json",
    ".yaml",
    ".yml",
    ".md",
    ".py",
    ".ts",
    ".js",
    ".toml",
}


def collect_files(
    target_path: Path,
    *,
    include_readme: bool = True,
    include_source: bool = True,
) -> list[Path]:
    files: list[Path] = []
    for root, dirs, filenames in os.walk(target_path):
        dirs[:] = [name for name in dirs if name not in IGNORED_DIRECTORIES]
        root_path = Path(root)
        for filename in filenames:
            path = root_path / filename
            suffix = path.suffix.lower()
            if suffix not in SUPPORTED_EXTENSIONS:
                continue
            if suffix == ".md" and not include_readme:
                continue
            if suffix in {".py", ".ts", ".js"} and not include_source:
                continue
            files.append(path)
    return sorted(files)

