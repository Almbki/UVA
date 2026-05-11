"""Aliyun OSS upload / delete helper."""

import oss2

from app.config import get_settings


def _get_bucket() -> oss2.Bucket:
    """Build and return an OSS Bucket handle from current settings."""
    settings = get_settings()
    auth = oss2.Auth(settings.OSS_ACCESS_KEY, settings.OSS_SECRET_KEY)
    bucket = oss2.Bucket(auth, settings.OSS_ENDPOINT, settings.OSS_BUCKET_NAME)
    return bucket


def upload_file(file_bytes: bytes, object_name: str) -> str:
    """Upload *file_bytes* to OSS under *object_name* and return the public URL."""
    bucket = _get_bucket()
    bucket.put_object(object_name, file_bytes)
    settings = get_settings()
    return f"https://{settings.OSS_BUCKET_NAME}.{settings.OSS_ENDPOINT}/{object_name}"


def delete_file(object_name: str) -> None:
    """Delete *object_name* from OSS."""
    bucket = _get_bucket()
    bucket.delete_object(object_name)
