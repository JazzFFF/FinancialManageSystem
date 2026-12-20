"""
安全工具：路径校验、文件大小、文本清理等。与 docs/安全开发规范.md 一致。
"""
import re
from pathlib import Path


# 允许的上传扩展名白名单
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
ALLOWED_DOC_EXTENSIONS = {".pdf"}
ALLOWED_UPLOAD_EXTENSIONS = ALLOWED_IMAGE_EXTENSIONS | ALLOWED_DOC_EXTENSIONS

# 单文件大小限制 5MB
MAX_UPLOAD_SIZE = 5 * 1024 * 1024


def validate_file_path(file_path: str, allowed_dir: Path) -> bool:
    """
    校验文件路径，禁止 ../ 等路径遍历。
    返回 True 表示路径在 allowed_dir 下且无遍历。
    """
    if ".." in file_path or file_path.startswith("/"):
        return False
    resolved = (allowed_dir / file_path).resolve()
    try:
        resolved.relative_to(allowed_dir.resolve())
    except ValueError:
        return False
    return True


def validate_file_size(size: int, max_size: int = MAX_UPLOAD_SIZE) -> bool:
    """校验文件大小，防止 DoS。"""
    return 0 <= size <= max_size


def validate_file_extension(filename: str, allowed: set[str] | None = None) -> bool:
    """校验扩展名白名单。"""
    allowed = allowed or ALLOWED_UPLOAD_EXTENSIONS
    ext = Path(filename).suffix.lower()
    return ext in allowed


def sanitize_text_content(text: str, max_length: int = 2000) -> str:
    """
    清理文本：去除 NULL 字节等危险字符，并截断到最大长度。
    """
    if not text:
        return ""
    # 移除 NULL 字节
    text = text.replace("\x00", "")
    # 去除首尾空白
    text = text.strip()
    if len(text) > max_length:
        text = text[:max_length]
    return text
