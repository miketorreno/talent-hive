"""Object storage for user-uploaded artifact files.

The artifact model keeps a *storage key* for uploaded files. In production that
key points at an object in S3 (``s3://<bucket>/<key>``); when no bucket is
configured the bot falls back to the Telegram file id, which Telegram can
redeliver directly. This module is a thin I/O shell: no domain rules live here.
"""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Any

import boto3

from .config import Settings


class StorageError(RuntimeError):
    """Raised when an artifact file cannot be stored or fetched."""


class ArtifactStorage(ABC):
    """Store and retrieve uploaded artifact bytes by key."""

    @abstractmethod
    async def put(
        self, key: str, data: bytes, content_type: str = "application/octet-stream"
    ) -> str:
        """Persist ``data`` and return the artifact storage key."""

    @abstractmethod
    async def get(self, storage_key: str) -> bytes:
        """Return the bytes for a previously stored key."""


class S3ArtifactStorage(ArtifactStorage):
    """S3-compatible artifact storage.

    Works with AWS S3 and S3-compatible services (e.g. LocalStack or MinIO) by
    accepting an endpoint URL. boto3 is blocking, so calls run in a worker
    thread.
    """

    def __init__(
        self,
        bucket: str,
        client: Any,
        *,
        prefix: str = "artifacts",
    ) -> None:
        self._bucket = bucket
        self._client = client
        self._prefix = prefix.strip("/")

    async def put(
        self, key: str, data: bytes, content_type: str = "application/octet-stream"
    ) -> str:
        object_key = f"{self._prefix}/{key}" if self._prefix else key
        try:
            await asyncio.to_thread(
                self._client.put_object,
                Bucket=self._bucket,
                Key=object_key,
                Body=data,
                ContentType=content_type,
            )
        except Exception as exc:  # pragma: no cover - provider-specific
            raise StorageError(f"could not store artifact: {exc}") from exc
        return f"s3://{self._bucket}/{object_key}"

    async def get(self, storage_key: str) -> bytes:
        bucket, object_key = parse_s3_uri(storage_key)
        try:
            obj = await asyncio.to_thread(
                self._client.get_object, Bucket=bucket, Key=object_key
            )
            return await asyncio.to_thread(obj["Body"].read)
        except Exception as exc:  # pragma: no cover - provider-specific
            raise StorageError(f"could not fetch artifact: {exc}") from exc


def parse_s3_uri(storage_key: str) -> tuple[str, str]:
    """Split ``s3://bucket/key`` into ``(bucket, key)``."""
    if not storage_key.startswith("s3://"):
        raise StorageError(f"not an S3 storage key: {storage_key!r}")
    bucket, _, key = storage_key[len("s3://") :].partition("/")
    if not bucket or not key:
        raise StorageError(f"malformed S3 storage key: {storage_key!r}")
    return bucket, key


def build_storage(settings: Settings) -> ArtifactStorage | None:
    """Build S3 storage when a bucket is configured, else ``None``."""
    if not settings.s3_bucket:
        return None
    client = boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url or None,
        region_name=settings.s3_region,
    )
    return S3ArtifactStorage(
        settings.s3_bucket, client, prefix=settings.s3_prefix
    )


__all__ = [
    "ArtifactStorage",
    "S3ArtifactStorage",
    "StorageError",
    "build_storage",
    "parse_s3_uri",
]
