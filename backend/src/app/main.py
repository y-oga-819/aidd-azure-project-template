"""アプリの入口。

1 つのプロセスで、`/api` の下は API を、それ以外は Angular のビルド成果物を返す。
キャッシュのヘッダーもここで付ける(index.html はキャッシュさせない、ハッシュ付きは長く、
API は共有のキャッシュに保存させない)。
"""

from collections.abc import Awaitable, Callable
from pathlib import Path

from fastapi import APIRouter, FastAPI, Request, Response
from fastapi.responses import JSONResponse

from app.health import HealthStatus, health
from app.static_files import static_response

API_PREFIX = "/api"
API_CACHE_CONTROL = "no-store"

# Angular のビルド成果物の置き場所。イメージを作るときにここへコピーする
DEFAULT_STATIC_DIR = Path(__file__).resolve().parent / "static"

api = APIRouter(prefix=API_PREFIX)


@api.get("/health")
def get_health() -> HealthStatus:
    return health()


def _is_api(path: str) -> bool:
    return path == API_PREFIX or path.startswith(API_PREFIX + "/")


def create_app(static_dir: Path = DEFAULT_STATIC_DIR) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.include_router(api)

    @app.middleware("http")
    async def api_cache_control(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        response = await call_next(request)
        if _is_api(request.url.path):
            response.headers["Cache-Control"] = API_CACHE_CONTROL
        return response

    @app.api_route(API_PREFIX, methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
    @app.api_route(API_PREFIX + "/{rest:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
    def api_not_found() -> JSONResponse:
        return JSONResponse({"detail": "Not Found"}, status_code=404)

    @app.get("/{path:path}")
    def static(path: str) -> Response:
        return static_response(static_dir, path)

    return app


app = create_app()
