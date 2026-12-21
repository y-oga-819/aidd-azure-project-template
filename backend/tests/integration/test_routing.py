from fastapi.testclient import TestClient

from .conftest import FAVICON, HASHED_JS, INDEX_HTML


def test_api_の下の存在しないパスは_JSON_の_404_を返す(client: TestClient) -> None:
    """ROUTING-1

    API の呼び間違いが 200 の HTML で返ると、画面側で原因を追えないため。
    """
    nothing = client.get("/api/nothing")
    api_root = client.get("/api")

    assert nothing.status_code == 404
    assert nothing.headers["content-type"].startswith("application/json")
    assert api_root.status_code == 404
    assert api_root.headers["content-type"].startswith("application/json")


def test_画面のパスは_index_の_HTML_を返す(client: TestClient) -> None:
    """ROUTING-2

    どの画面のパスが存在するかは Angular のルーターだけが知るので、
    深いリンクを開いても画面が出るようにするため。
    """
    root = client.get("/")
    deep_link = client.get("/orders/1")

    assert root.status_code == 200
    assert root.text == INDEX_HTML
    assert deep_link.status_code == 200
    assert deep_link.text == INDEX_HTML


def test_存在する静的ファイルはそのファイルを返す(client: TestClient) -> None:
    """ROUTING-3

    Angular のビルド成果物を、画面と同じコンテナから配るため。
    """
    hashed = client.get("/main-ABCD1234.js")
    favicon = client.get("/favicon.ico")

    assert hashed.status_code == 200
    assert hashed.text == HASHED_JS
    assert favicon.status_code == 200
    assert favicon.text == FAVICON


def test_拡張子のある存在しないファイルは_404_を返す(client: TestClient) -> None:
    """ROUTING-4

    デプロイ直後に古いファイル名を取りにきたとき、index.html を返すと
    JavaScript として HTML を読んで失敗し、原因が分かりにくいため。
    """
    response = client.get("/main-OLD00000.js")

    assert response.status_code == 404


def test_静的ファイルの置き場所の外を指すパスはファイルを返さない(client: TestClient) -> None:
    """ROUTING-5

    パスからファイルを探すので、置き場所の外のファイルを読ませないため。
    """
    encoded_slash = client.get("/..%2Fsecret.txt")
    encoded_dots = client.get("/%2e%2e/secret.txt")

    assert encoded_slash.status_code == 404
    assert "secret" not in encoded_slash.text
    assert encoded_dots.status_code == 404
    assert "secret" not in encoded_dots.text
