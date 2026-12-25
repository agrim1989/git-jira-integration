"""Keep other websites from using this local, unauthenticated API through the browser."""
from urllib.parse import urlsplit

from starlette.requests import Request
from starlette.responses import JSONResponse


def is_cross_site(request: Request) -> bool:
    """True if a browser sent this request on behalf of a different origin."""
    origin = request.headers.get("origin")
    if origin is not None:
        return urlsplit(origin).netloc.lower() != request.headers.get("host", "").lower()
    if request.headers.get("sec-fetch-site") in ("cross-site", "same-site"):
        # Following a link to the UI is fine; loading API data from another page is not.
        is_link = request.method == "GET" and request.headers.get("sec-fetch-mode") == "navigate"
        return not (is_link and request.headers.get("sec-fetch-dest") == "document")
    return False


async def block_cross_site_requests(request: Request, call_next):
    if is_cross_site(request):
        return JSONResponse({"detail": "Cross-site requests are not allowed."}, status_code=403)
    return await call_next(request)
