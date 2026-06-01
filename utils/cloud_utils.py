import cloudinary
import cloudinary.uploader
import os

cloudinary.config(
    cloud_name  = os.getenv('CLOUDINARY_CLOUD_NAME'),
    api_key     = os.getenv('CLOUDINARY_API_KEY'),
    api_secret  = os.getenv('CLOUDINARY_API_SECRET'),
    secure      = True
)

def upload_pdf(file_bytes: bytes, filename: str) -> str:
    """Upload PDF lên Cloudinary, trả về URL."""
    result = cloudinary.uploader.upload(
        file_bytes,
        resource_type = 'raw',
        public_id     = f"contracts/{filename}",
        format        = 'pdf'
    )
    return result['secure_url']