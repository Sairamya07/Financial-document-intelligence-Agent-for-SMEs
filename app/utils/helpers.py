import os
import re

ALLOWED_EXTENSIONS = {".pdf", ".csv", ".xls", ".xlsx", ".png", ".jpg", ".jpeg"}
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB

# Mime types accepted
ALLOWED_MIMES = {
    "application/pdf",
    "text/csv",
    "text/plain",
    "application/csv",
    "application/vnd.ms-excel",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "image/png",
    "image/jpeg",
    "image/jpg"
}

def sanitize_filename(filename: str) -> str:
    """
    Sanity checks filenames to block relative traversals.
    Returns plain sanitized name.
    """
    base = os.path.basename(filename)
    name, ext = os.path.splitext(base)
    # Replace non-alphanumeric (excluding hyphens/underscores) with underscores
    clean_name = re.sub(r"[^a-zA-Z0-9_\-]", "_", name)
    return f"{clean_name}{ext.lower()}"

def validate_file_metadata(original_name: str, content_type: str, file_size: int):
    """
    Validates file properties: file name emptiness, size range, valid extensions and mime-types.
    """
    if not original_name:
        return False, "File name cannot be empty."

    name, ext = os.path.splitext(original_name)
    ext = ext.lower()

    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Unsupported file type '{ext}'."

    if file_size == 0:
        return False, "File is empty."

    if file_size > MAX_FILE_SIZE:
        return False, "File size exceeds the 20 MB limitation."

    # Validate mime types
    mime = (content_type or "").lower().split(";")[0].strip()
    if mime and mime not in ALLOWED_MIMES:
        return False, f"Invalid MIME type '{mime}'."

    return True, None
