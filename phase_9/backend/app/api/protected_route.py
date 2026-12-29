from collections.abc import Callable, Coroutine

from fastapi import Request, Response
from fastapi.routing import APIRoute

from app.api.dependencies import get_worker, require_api_key
from app.config.constants import HEADER

Handler = Callable[[Request], Coroutine[None, None, Response]]


def protect(handler: Handler) -> Handler:
    async def authenticate(request: Request) -> Response:
        keys = request.headers.getlist(HEADER)
        key = keys[0] if len(keys) == 1 else None
        require_api_key(get_worker(request), key)
        return await handler(request)

    return authenticate


class ProtectedRoute(APIRoute):
    """Authenticate before FastAPI parses a potentially malformed body."""

    def get_route_handler(self) -> Handler:
        return protect(super().get_route_handler())
