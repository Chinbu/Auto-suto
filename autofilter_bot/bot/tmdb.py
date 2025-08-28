import aiohttp
from .config import TMDB_API_KEY

API_URL = "https://api.themoviedb.org/3"
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"


async def search_tmdb(query: str) -> list | None:
    """Searches TMDB for a query."""
    if not TMDB_API_KEY:
        return None

    params = {"api_key": TMDB_API_KEY, "query": query}
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{API_URL}/search/multi", params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    # Filter out results that are not movies or TV shows
                    return [
                        item
                        for item in data.get("results", [])
                        if item.get("media_type") in ["movie", "tv"]
                    ]
                return None
        except Exception:
            return None


async def get_tmdb_details(tmdb_id: int, media_type: str) -> dict | None:
    """Gets details for a specific movie or TV show from TMDB."""
    if not TMDB_API_KEY:
        return None

    params = {"api_key": TMDB_API_KEY}
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(
                f"{API_URL}/{media_type}/{tmdb_id}", params=params
            ) as response:
                if response.status == 200:
                    return await response.json()
                return None
        except Exception:
            return None
