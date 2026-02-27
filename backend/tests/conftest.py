import sys
from pathlib import Path
from types import ModuleType


# Ensure tests can import the backend package as `app.*`.
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))


# Provide a lightweight redis stub when local deps are not installed.
try:
    import redis  # noqa: F401
except ModuleNotFoundError:
    redis_module = ModuleType("redis")
    redis_exceptions = ModuleType("redis.exceptions")

    class RedisError(Exception):
        pass

    class Redis:
        def __init__(self, *args, **kwargs):
            self._store = {}

        def ping(self):
            return True

        def hset(self, key, mapping):
            self._store.setdefault(key, {}).update(mapping)

        def expire(self, key, ttl):
            return True

        def hgetall(self, key):
            return self._store.get(key, {})

        def exists(self, key):
            return key in self._store

    redis_module.Redis = Redis
    redis_exceptions.RedisError = RedisError
    redis_module.exceptions = redis_exceptions
    sys.modules["redis"] = redis_module
    sys.modules["redis.exceptions"] = redis_exceptions
