import json
import os
import re

COVERS_DIR = "covers"
OUT_FILE = "books.json"

def parse_filename(name: str):
    # Ожидаем формат: "317.Финдус переезжает.jpg"
    # Берём номер до первой точки и заголовок до последней точки
    m = re.match(r"^\s*(\d+)\.(.+)\.([^.]+)\s*$", name)
    if not m:
        return None
    num = int(m.group(1))
    title = m.group(2).strip()
    ext = m.group(3).lower()
    return {
        "id": num,
        "title": title,
        "file": f"{COVERS_DIR}/{name}",
        "status": "free"  # по умолчанию свободна
    }

books = []
for fn in os.listdir(COVERS_DIR):
    if fn.startswith("."):
        continue
    parsed = parse_filename(fn)
    if parsed:
        books.append(parsed)

books.sort(key=lambda x: x["id"])

with open(OUT_FILE, "w", encoding="utf-8") as f:
    json.dump(books, f, ensure_ascii=False, indent=2)

print(f"Saved {len(books)} books to {OUT_FILE}")
