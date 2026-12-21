"""統合テストの共通の準備。

Angular のビルド成果物の代わりに、一時ディレクトリへ最小限のファイルを置いてアプリを作る。
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

INDEX_HTML = "<!doctype html><title>index</title>"
HASHED_JS = "console.log('main');"
FAVICON = "favicon"


@pytest.fixture
def static_dir(tmp_path: Path) -> Path:
    root = tmp_path / "static"
    root.mkdir()
    (root / "index.html").write_text(INDEX_HTML, encoding="utf-8")
    (root / "main-ABCD1234.js").write_text(HASHED_JS, encoding="utf-8")
    (root / "favicon.ico").write_text(FAVICON, encoding="utf-8")
    # 置き場所の外にあるファイル(ROUTING-5)
    (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
    return root


@pytest.fixture
def client(static_dir: Path) -> Iterator[TestClient]:
    # アプリの import は収集の後にする。
    # 実装より先にテストを書いた段階でも、収集と計画の照合ができるように
    from app.main import create_app

    with TestClient(create_app(static_dir)) as test_client:
        yield test_client
