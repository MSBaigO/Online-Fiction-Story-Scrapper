import aiohttp
import asyncio

from config import HTTP_RETRY_DELAY


async def fetch(session: aiohttp.ClientSession | None, url: str) -> str:
    """Fetch the HTML content of a URL, retrying on failure.

    If no session is provided, a temporary one is created and closed after the request.
    """
    close_session = session is None
    if close_session:
        session = aiohttp.ClientSession()

    try:
        async with session.get(url) as resp:
            return await resp.text()

    except Exception as e:
        print(f"Error fetching {url}: {e}. Retrying in {HTTP_RETRY_DELAY}s")
        await asyncio.sleep(HTTP_RETRY_DELAY)
        return await fetch(session, url)

    finally:
        if close_session:
            await session.close()
