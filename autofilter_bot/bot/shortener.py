import logging

# This is a mock/dummy function. In a real scenario, this would
# make an HTTP request to the shortener's API endpoint.
async def shorten_link(api_url: str, api_key: str, long_url: str) -> str | None:
    """
    Shortens a URL using a generic API endpoint.
    This is a mock implementation.
    """
    if not api_url or not api_key:
        logging.warning("Shortener API URL or Key is not configured.")
        return None

    # In a real implementation, you would make an HTTP request like this:
    # params = {'api': api_key, 'url': long_url}
    # async with aiohttp.ClientSession() as session:
    #     async with session.get(api_url, params=params) as response:
    #         if response.status == 200:
    #             data = await response.json()
    #             if data.get("status") == "success":
    #                 return data.get("shortenedUrl")
    # return None

    # For this project, we'll simulate the process.
    # The important part is that the user is sent to a link that eventually
    # brings them back to the bot with the correct payload.

    # A dummy "shortened" link for testing purposes
    dummy_shortened_url = f"https://{api_url}/v1?key={api_key}&url={long_url}"
    logging.info(f"Mock shortening {long_url} -> {dummy_shortened_url}")

    return dummy_shortened_url
