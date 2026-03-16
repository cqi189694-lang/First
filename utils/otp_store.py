import json
import random
from typing import Optional

import redis

from config import settings
from utils.logger import logger


_redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    password=settings.REDIS_PASSWORD,
    decode_responses=True
)


def _key(email: str) -> str:
    return f"email_otp:{email.lower()}"


def generate_code() -> str:
    return f"{random.randint(0, 999999):06d}"


def store_code(email: str, code: str) -> None:
    payload = {
        "code": code,
        "attempts": 0
    }
    _redis_client.setex(
        _key(email),
        settings.EMAIL_OTP_EXPIRE_SECONDS,
        json.dumps(payload)
    )


def verify_code(email: str, code: str) -> bool:
    key = _key(email)
    value = _redis_client.get(key)
    if not value:
        return False

    try:
        payload = json.loads(value)
    except json.JSONDecodeError:
        _redis_client.delete(key)
        return False

    attempts = int(payload.get("attempts", 0))
    if attempts >= settings.EMAIL_OTP_MAX_ATTEMPTS:
        _redis_client.delete(key)
        return False

    if payload.get("code") != code:
        attempts += 1
        payload["attempts"] = attempts
        ttl = _redis_client.ttl(key)
        if ttl and ttl > 0:
            _redis_client.setex(key, ttl, json.dumps(payload))
        else:
            _redis_client.delete(key)
        return False

    _redis_client.delete(key)
    return True


def can_send(email: str) -> bool:
    key = _key(email)
    value = _redis_client.get(key)
    if not value:
        return True
    try:
        payload = json.loads(value)
    except json.JSONDecodeError:
        _redis_client.delete(key)
        return True
    attempts = int(payload.get("attempts", 0))
    if attempts >= settings.EMAIL_OTP_MAX_ATTEMPTS:
        logger.warning(f"OTP attempts exceeded for {email}")
        return False
    return True
