import builtins

from domain.identities import Role, User
from shared.store import (
    RedisApplicationRepository,
    RedisArtifactRepository,
    RedisCompanyRepository,
    RedisJobRepository,
    RedisSeekerProfileRepository,
    RedisUserRepository,
    Store,
)

Set = builtins.set


class FakeRedis:
    """In-memory stand-in for the redis commands the repositories use."""

    def __init__(self) -> None:
        self._strings: dict[str, str] = {}
        self._sets: dict[str, Set[bytes]] = {}

    async def get(self, key: str) -> str | None:
        return self._strings.get(key)

    async def set(self, key: str, value: str) -> None:
        self._strings[key] = value

    async def delete(self, key: str) -> int:
        existed = key in self._strings
        self._strings.pop(key, None)
        return 1 if existed else 0

    async def smembers(self, key: str) -> Set[bytes]:
        return Set(self._sets.get(key, Set()))

    async def sadd(self, key: str, *values: str) -> int:
        self._sets.setdefault(key, Set()).update(v.encode() for v in values)
        return len(values)

    async def srem(self, key: str, *removals: str) -> int:
        bucket = self._sets.get(key, Set())
        removed = 0
        for v in removals:
            if v.encode() in bucket:
                bucket.remove(v.encode())
                removed += 1
        return removed

    async def smismember(self, key: str, *members: str) -> list[int]:
        bucket = self._sets.get(key, Set())
        return [1 if m.encode() in bucket else 0 for m in members]


class FakeChat:
    def __init__(self) -> None:
        self.messages: list[str] = []
        self.documents: list[object] = []
        self.last_reply_markup: object | None = None

    async def send_message(self, text: str, **kwargs: object) -> None:
        self.messages.append(text)
        if "reply_markup" in kwargs:
            self.last_reply_markup = kwargs["reply_markup"]

    async def send_document(self, document: object, **_: object) -> None:
        self.documents.append(document)


class FakeUser:
    def __init__(self, user_id: int) -> None:
        self.id = user_id


class FakeDownloadedFile:
    def __init__(self, data: bytes) -> None:
        self._data = data

    async def download_as_bytearray(self) -> bytearray:
        return bytearray(self._data)


class FakeDocument:
    def __init__(
        self,
        file_id: str,
        data: bytes = b"uploaded-bytes",
        file_name: str | None = "resume.pdf",
        mime_type: str | None = "application/pdf",
    ) -> None:
        self.file_id = file_id
        self._data = data
        self.file_name = file_name
        self.mime_type = mime_type

    async def get_file(self) -> FakeDownloadedFile:
        return FakeDownloadedFile(self._data)


class FakeStorage:
    """In-memory stand-in for S3 artifact storage."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    async def put(
        self, key: str, data: bytes, content_type: str = "application/octet-stream"
    ) -> str:
        storage_key = f"s3://talent-hive-test/{key}"
        self.objects[storage_key] = data
        return storage_key

    async def get(self, storage_key: str) -> bytes:
        return self.objects[storage_key]


class FakeMessage:
    def __init__(self, document: FakeDocument | None = None) -> None:
        self.document = document


class FakeCallbackQuery:
    def __init__(self, data: str) -> None:
        self.data = data
        self.edited: list[str] = []
        self.answered = False

    async def answer(self) -> None:
        self.answered = True

    async def edit_message_text(self, text: str, **_: object) -> None:
        self.edited.append(text)


class FakeUpdate:
    def __init__(
        self,
        user_id: int,
        document: FakeDocument | None = None,
        callback_query: FakeCallbackQuery | None = None,
    ) -> None:
        self.effective_user = FakeUser(user_id)
        self.effective_chat = FakeChat()
        self.callback_query = callback_query
        self.message = FakeMessage(document)


class FakeArq:
    """In-memory stand-in for the arq pool used by the bot to enqueue jobs."""

    def __init__(self) -> None:
        self.jobs: list[tuple[str, tuple[object, ...], dict[str, object]]] = []

    async def enqueue_job(
        self,
        name: str,
        *args: object,
        **kwargs: object,
    ) -> None:
        self.jobs.append((name, args, kwargs))


class FakeContext:
    def __init__(
        self,
        store: Store,
        args: list[str] | None = None,
        arq: FakeArq | None = None,
        storage: FakeStorage | None = None,
    ) -> None:
        self.bot_data: dict[str, object] = {"store": store}
        if arq is not None:
            self.bot_data["arq"] = arq
        if storage is not None:
            self.bot_data["storage"] = storage
        self.args = args or []


def make_store() -> Store:
    redis = FakeRedis()
    return Store(
        users=RedisUserRepository(redis),  # type: ignore[arg-type]
        companies=RedisCompanyRepository(redis),  # type: ignore[arg-type]
        jobs=RedisJobRepository(redis),  # type: ignore[arg-type]
        profiles=RedisSeekerProfileRepository(redis),  # type: ignore[arg-type]
        applications=RedisApplicationRepository(redis),  # type: ignore[arg-type]
        artifacts=RedisArtifactRepository(redis),  # type: ignore[arg-type]
    )


async def register(store: Store, user_id: int, role: Role) -> None:
    await store.users.save(
        User(telegram_id=user_id, roles=frozenset({role}))
    )


async def register_seeker(store: Store, user_id: int) -> None:
    await register(store, user_id, Role.JOB_SEEKER)


async def register_employer(store: Store, user_id: int) -> None:
    await register(store, user_id, Role.EMPLOYER)
