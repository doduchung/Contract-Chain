import hashlib

def hash_file(file_bytes: bytes) -> str:
    """Tạo SHA-256 hash từ nội dung file."""
    return hashlib.sha256(file_bytes).hexdigest()

def hash_matches(file_bytes: bytes, stored_hash: str) -> bool:
    """So sánh hash file hiện tại với hash đã lưu."""
    return hash_file(file_bytes) == stored_hash