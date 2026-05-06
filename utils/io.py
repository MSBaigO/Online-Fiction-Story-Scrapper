import os

def ensure_folder(path: str):
    os.makedirs(path, exist_ok=True)

def save_chapter(folder: str, chapter_num: str, text: str):
    filename = os.path.join(folder, f"chapter_{chapter_num}.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(text)
