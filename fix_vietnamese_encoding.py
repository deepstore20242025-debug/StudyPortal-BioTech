from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil

# Chạy file này tại thư mục gốc của dự án, nơi có app.py.
PROJECT_ROOT = Path(__file__).resolve().parent

TEXT_EXTENSIONS = {
    ".py", ".html", ".css", ".js", ".json",
    ".md", ".txt", ".yml", ".yaml", ".ini", ".cfg"
}

SKIP_FOLDERS = {
    "venv", ".venv", "__pycache__", ".git",
    "node_modules", "instance", "encoding_backup"
}

MOJIBAKE_MARKERS = (
    "Ã", "Â", "Ä", "Æ", "áº", "á»",
    "â€", "â€“", "â€”", "â†", "âˆ",
    "â€¢", "â„¢", "ðŸ", "ï»¿", "�"
)


def mojibake_score(text: str) -> int:
    score = sum(
        text.count(marker) * (4 if len(marker) > 1 else 1)
        for marker in MOJIBAKE_MARKERS
    )
    score += sum(
        3 for character in text
        if 0x80 <= ord(character) <= 0x9F
    )
    return score


def recover_original_bytes(text: str) -> bytes | None:
    """Khôi phục dãy byte trước khi UTF-8 bị đọc nhầm thành Latin-1/CP1252."""
    output = bytearray()

    for character in text:
        code_point = ord(character)

        if code_point <= 255:
            output.append(code_point)
            continue

        try:
            encoded = character.encode("cp1252")
        except UnicodeEncodeError:
            return None

        if len(encoded) != 1:
            return None

        output.extend(encoded)

    return bytes(output)


def repair_once(text: str) -> str | None:
    raw_bytes = recover_original_bytes(text)

    if raw_bytes is None:
        return None

    try:
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return None


def repair_line(line: str) -> str:
    best = line
    best_score = mojibake_score(line)

    # Cho phép sửa tối đa bốn lớp mã hóa sai.
    for _ in range(4):
        candidate = repair_once(best)

        if candidate is None:
            break

        candidate_score = mojibake_score(candidate)

        if candidate_score >= best_score:
            break

        best = candidate
        best_score = candidate_score

    return best


def repair_text(text: str) -> str:
    # Giữ nguyên kiểu xuống dòng của từng phần.
    return "".join(
        repair_line(part)
        for part in text.splitlines(keepends=True)
    )


def should_skip(path: Path) -> bool:
    return any(part in SKIP_FOLDERS for part in path.parts)


def main() -> None:
    if not (PROJECT_ROOT / "app.py").exists():
        raise SystemExit(
            "Không tìm thấy app.py. Hãy đặt file này trong thư mục gốc dự án."
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_root = PROJECT_ROOT / "encoding_backup" / timestamp

    changed_files: list[Path] = []
    unreadable_files: list[Path] = []

    for path in PROJECT_ROOT.rglob("*"):
        if (
            not path.is_file()
            or path.suffix.lower() not in TEXT_EXTENSIONS
            or should_skip(path.relative_to(PROJECT_ROOT))
        ):
            continue

        try:
            original = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            unreadable_files.append(path)
            continue

        repaired = repair_text(original)

        if repaired == original:
            continue

        relative_path = path.relative_to(PROJECT_ROOT)
        backup_path = backup_root / relative_path
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, backup_path)

        path.write_text(
            repaired,
            encoding="utf-8",
            newline=""
        )

        changed_files.append(relative_path)

    print("=" * 65)
    print("HOÀN TẤT KIỂM TRA MÃ HÓA UTF-8")
    print("=" * 65)

    if changed_files:
        print(f"Đã sửa {len(changed_files)} file:")
        for relative_path in changed_files:
            print(f"  - {relative_path}")

        print(f"\nBản sao lưu nằm tại:\n{backup_root}")
    else:
        print("Không phát hiện file UTF-8 bị lỗi kiểu Ã, Ä, áº, á»...")

    if unreadable_files:
        print("\nCác file không đọc được bằng UTF-8 và đã được giữ nguyên:")
        for path in unreadable_files:
            print(f"  - {path.relative_to(PROJECT_ROOT)}")

    print("\nSau khi sửa, hãy chạy:")
    print(r"python -m py_compile routes\auth.py")
    print(r"python -m py_compile routes\main.py")


if __name__ == "__main__":
    main()
