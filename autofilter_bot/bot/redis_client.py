import redis.asyncio as redis
from .config import REDIS_URL

# Initialize Redis client if REDIS_URL is provided
redis_client = redis.from_url(REDIS_URL, decode_responses=True) if REDIS_URL else None

# --- Verification Status Management ---

# TTL for a completed step A verification (e.g., 24 hours to complete step B)
VERIFICATION_TTL_A = 24 * 60 * 60
# TTL for a fully verified user (12 hours of direct access)
VERIFICATION_TTL_B = 12 * 60 * 60


async def set_verified_a(user_id: int):
    """Marks a user as having completed Shortener A verification."""
    if not redis_client:
        return
    await redis_client.set(f"verified:A:{user_id}", "1", ex=VERIFICATION_TTL_A)


async def set_verified_b(user_id: int):
    """Marks a user as having completed Shortener B verification."""
    if not redis_client:
        return
    # When B is verified, the temporary A status is no longer needed.
    await redis_client.delete(f"verified:A:{user_id}")
    await redis_client.set(f"verified:B:{user_id}", "1", ex=VERIFICATION_TTL_B)


async def is_verified_a(user_id: int) -> bool:
    """Checks if a user has a valid 'A' verification status."""
    if not redis_client:
        # If no Redis, assume no verification is required
        return True
    return bool(await redis_client.exists(f"verified:A:{user_id}"))


async def is_verified_b(user_id: int) -> bool:
    """Checks if a user has a valid 'B' (fully verified) verification status."""
    if not redis_client:
        # If no Redis, assume no verification is required
        return True
    return bool(await redis_client.exists(f"verified:B:{user_id}"))


# --- Verification Token Management ---

# TTL for a verification token (e.g., 10 minutes for the user to click the link)
VERIFY_TOKEN_TTL = 10 * 60


async def create_verify_token(token: str, user_id: int, file_db_id: int, shortener_type: str):
    """Stores a temporary verification token with user and file info."""
    if not redis_client:
        return
    key = f"verify_token:{token}"
    value = f"{user_id}:{file_db_id}:{shortener_type}"
    await redis_client.set(key, value, ex=VERIFY_TOKEN_TTL)


async def consume_verify_token(token: str) -> str | None:
    """Retrieves and deletes a verification token, ensuring it's used only once."""
    if not redis_client:
        return None
    key = f"verify_token:{token}"
    # Use GETDEL to atomically get and delete the key
    return await redis_client.getdel(key)
