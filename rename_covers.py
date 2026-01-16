from pathlib import Path
import re

FILES_TXT = "./files.txt"
COVERS_DIR = "covers"

# Characters not allowed in Windows filenames (also safe cross-platform)
INVALID_CHARS = r'<>:"/\\|?*\0'

def sanitize_filename(name: str) -> str:
    # Remove invalid chars and trim spaces/dots at ends
    name = "".join(ch for ch in name if ch not in INVALID_CHARS)
    name = name.strip().strip(".")
    # Optional: collapse multiple spaces
    name = re.sub(r"\s+", " ", name)
    return name

def unique_path(path: Path) -> Path:
    """If path exists, append ' (2)', ' (3)', ... before suffix."""
    if not path.exists():
        return path
    stem, suffix = path.stem, path.suffix
    parent = path.parent
    i = 2
    while True:
        candidate = parent / f"{stem} ({i}){suffix}"
        if not candidate.exists():
            return candidate
        i += 1

def parse_files_txt(txt_path: Path):
    """
    Expects lines like:
    1.\tКонни и карманные деньги
    2.\tWolfwalker
    """
    entries = []
    for raw in txt_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            raise ValueError(f"Line is not tab-separated: {raw!r}")

        num_part = parts[0].strip()  # e.g. "1."
        title = parts[1].strip()

        # Extract just the digits for the number, but keep original "1." formatting
        m = re.match(r"(\d+)\.?\s*$", num_part)
        if not m:
            raise ValueError(f"Could not parse line number from: {num_part!r}")

        number = m.group(1)  # "1"
        entries.append((number, title))
    return entries

def main():
    txt_path = Path(FILES_TXT)
    covers_dir = Path(COVERS_DIR)

    if not txt_path.exists():
        raise FileNotFoundError(f"Missing {txt_path}")
    if not covers_dir.exists():
        raise FileNotFoundError(f"Missing {covers_dir}")
    books = parse_files_txt(txt_path)

    # Sort cover files by name so сканирование0001.jpg -> first, etc.
    cover_files = sorted(
        [p for p in covers_dir.iterdir() if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}],
        key=lambda p: p.name
    )

    if len(books) != len(cover_files):
        raise ValueError(f"Count mismatch: {len(books)} books in files.txt, {len(cover_files)} cover images in {covers_dir}")

    # First compute all target names, then rename via temporary names to avoid collisions
    planned = []
    for (number, title), cover in zip(books, cover_files):
        safe_title = sanitize_filename(title)
        new_name = f"{number}.{safe_title}{cover.suffix.lower()}"
        target = unique_path(covers_dir / new_name)
        planned.append((cover, target))

    # Two-phase rename to avoid conflicts
    temp_paths = []
    for src, dst in planned:
        tmp = src.with_name(f"__tmp__{src.name}")
        src.rename(tmp)
        temp_paths.append((tmp, dst))

    for tmp, dst in temp_paths:
        tmp.rename(dst)

    print("Renamed files:")
    for _, dst in planned:
        print(" -", dst.name)

if __name__ == "__main__":
    main()
