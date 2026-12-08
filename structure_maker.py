import os
from datetime import datetime

# Папки и файлы, которые нужно игнорировать
IGNORE_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".idea", ".vscode"}
IGNORE_FILES = {".DS_Store", "Thumbs.db"}


def should_ignore(name):
    """Проверяет, нужно ли игнорировать папку/файл."""
    return name in IGNORE_DIRS or name in IGNORE_FILES


def format_size(size):
    """Форматирует размер файла в читаемый вид."""
    for unit in ['Б', 'КБ', 'МБ', 'ГБ']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} ТБ"


def build_tree(path, prefix="", max_depth=None, current_depth=0, stats=None):
    """
    Рекурсивно обходит папку и возвращает список строк дерева.
    Попутно собирает статистику в stats (dict).
    """
    if stats is None:
        stats = {"dirs": 0, "files": 0, "total_size": 0}
    
    if max_depth is not None and current_depth > max_depth:
        return []
    
    try:
        entries = sorted(os.listdir(path))
    except PermissionError:
        return [f"{prefix}└── [нет доступа]"]
    
    # Фильтруем игнорируемые
    entries = [e for e in entries if not should_ignore(e)]
    
    dirs = [e for e in entries if os.path.isdir(os.path.join(path, e))]
    files = [e for e in entries if os.path.isfile(os.path.join(path, e))]
    items = [(d, True) for d in dirs] + [(f, False) for f in files]
    
    lines = []
    for i, (name, is_dir) in enumerate(items):
        is_last = (i == len(items) - 1)
        connector = "└── " if is_last else "├── "
        full_path = os.path.join(path, name)
        
        if is_dir:
            stats["dirs"] += 1
            lines.append(f"{prefix}{connector}📁 **{name}/**")
            extension = "    " if is_last else "│   "
            lines.extend(build_tree(
                full_path,
                prefix + extension,
                max_depth,
                current_depth + 1,
                stats
            ))
        else:
            try:
                size = os.path.getsize(full_path)
                stats["files"] += 1
                stats["total_size"] += size
                lines.append(f"{prefix}{connector}`{name}` ({format_size(size)})")
            except OSError:
                stats["files"] += 1
                lines.append(f"{prefix}{connector}`{name}`")
    
    return lines


def generate_scheme(root_path=".", output_file="SCHEME.md", max_depth=None):
    """Строит структуру файлов и сохраняет в SCHEME.md"""
    root_path = os.path.abspath(root_path)
    root_name = os.path.basename(root_path) or root_path
    
    stats = {"dirs": 0, "files": 0, "total_size": 0}
    lines = [f"📁 **{root_name}/**"]
    lines.extend(build_tree(root_path, "", max_depth, 0, stats))
    
    # Формируем Markdown
    md_content = [
        "# Схема структуры файлов",
        "",
        f"**Корневая папка:** `{root_path}`  ",
        f"**Создано:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        f"**Статистика:** {stats['dirs']} папок, {stats['files']} файлов, "
        f"общий размер {format_size(stats['total_size'])}",
        "",
        "**Игнорируются:** " + ", ".join(f"`{d}`" for d in sorted(IGNORE_DIRS)),
        "",
        "```",
        *lines,
        "```",
        "",
    ]
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(md_content))
    
    print(f"✅ Схема сохранена в {output_file}")
    print(f"   Папок: {stats['dirs']}, файлов: {stats['files']}, "
          f"размер: {format_size(stats['total_size'])}")


if __name__ == "__main__":
    path = input("Путь к папке (Enter - текущая): ").strip() or "."
    depth = input("Макс. глубина (Enter - без ограничений): ").strip()
    max_depth = int(depth) if depth.isdigit() else None
    
    generate_scheme(path, "SCHEME.md", max_depth)
