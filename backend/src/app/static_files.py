"""Angular のビルド成果物を返す。

- ファイルがあれば返す。名前にハッシュが付いたものは長くキャッシュさせ、それ以外はキャッシュさせない
- 拡張子のあるパスでファイルが無ければ 404(古いファイル名を HTML として読んで失敗するのを避ける)
- 拡張子の無いパスは画面のパスとみなし、index.html を返す
  (どの画面があるかは Angular のルーターが知る)
- 置き場所の外を指すパスは、ファイルを返さず 404
"""

import re
from pathlib import Path, PurePosixPath

from fastapi.responses import FileResponse, PlainTextResponse, Response

INDEX = "index.html"
NO_CACHE = "no-cache"
IMMUTABLE = "public, max-age=31536000, immutable"

# Angular のビルドが付けるハッシュ(例: main-ABCD1234.js)
_HASHED = re.compile(r"-[A-Z0-9]{8}\.[A-Za-z0-9]+$")


def _not_found() -> Response:
    return PlainTextResponse("Not Found", status_code=404)


def _file(path: Path, cache_control: str) -> Response:
    return FileResponse(path, headers={"Cache-Control": cache_control})


def static_response(static_dir: Path, request_path: str) -> Response:
    root = static_dir.resolve()
    candidate = (root / request_path).resolve()
    if not candidate.is_relative_to(root):
        return _not_found()

    if request_path and candidate.is_file():
        cache = IMMUTABLE if _HASHED.search(candidate.name) else NO_CACHE
        return _file(candidate, cache)

    if PurePosixPath(request_path).suffix:
        return _not_found()

    index = root / INDEX
    if not index.is_file():
        return _not_found()
    return _file(index, NO_CACHE)
