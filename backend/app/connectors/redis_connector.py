import logging
import json

import redis.asyncio as redis


class RedisManager:
    _redis: redis.Redis

    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port

    async def connect(self):
        logging.info(f"Начинаю подключение к Redis host={self.host}, port={self.port}")
        self._redis = redis.Redis(host=self.host, port=self.port, decode_responses=False)
        logging.info(f"Успешное подключение к Redis host={self.host}, port={self.port}")

    async def set(self, key: str, value: str, expire: int | None = None):
        try:
            if expire:
                await self._redis.set(key, value, ex=expire)
            else:
                await self._redis.set(key, value)
        except Exception:
            return None

    async def get(self, key: str):
        try:
            return await self._redis.get(key)
        except Exception:
            return None

    async def mget(self, keys: list[str]):
        if not keys:
            return []
        try:
            return await self._redis.mget(keys)
        except Exception:
            return [None for _ in keys]

    async def delete(self, key: str):
        try:
            await self._redis.delete(key)
        except Exception:
            return None

    async def incr(self, key: str, amount: int = 1) -> int:
        return int(await self._redis.incrby(key, amount))

    async def zincrby(self, key: str, amount: int, member: str) -> float:
        return float(await self._redis.zincrby(key, amount, member))

    async def zrevrange_withscores(self, key: str, start: int, stop: int):
        return await self._redis.zrevrange(key, start, stop, withscores=True)

    async def close(self):
        if self._redis:
            await self._redis.close()

    async def is_available(self) -> bool:
        try:
            pong = await self._redis.ping()
            return bool(pong)
        except Exception:
            return False

    @staticmethod
    def decode_json(raw: bytes | None):
        if raw is None:
            return None
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            return None

    @staticmethod
    def decode_number(raw: bytes | None) -> float | None:
        if raw is None:
            return None
        try:
            value = raw.decode("utf-8")
            if value == "null":
                return None
            return float(value)
        except Exception:
            return None