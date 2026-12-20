from fastapi.testclient import TestClient


def test_index_の_HTML_を返すときはキャッシュさせない(client: TestClient) -> None:
    """CACHING-1

    ハッシュ付きのファイルはデプロイで名前が変わるので、
    古い index.html がキャッシュされるとデプロイ直後に白画面になるため。
    """
    root = client.get("/")
    deep_link = client.get("/orders/1")

    assert root.headers["cache-control"] == "no-cache"
    assert deep_link.headers["cache-control"] == "no-cache"


def test_ハッシュ付きのビルド成果物は長くキャッシュさせる(client: TestClient) -> None:
    """CACHING-2

    中身が変われば名前が変わるので、長く置いても古い中身は返らず、配信の負荷を下げられるため。
    """
    response = client.get("/main-ABCD1234.js")

    assert response.headers["cache-control"] == "public, max-age=31536000, immutable"


def test_ハッシュの無い静的ファイルはキャッシュさせない(client: TestClient) -> None:
    """CACHING-3

    名前が変わらないので、キャッシュさせると更新しても古い中身が返り続けるため。
    """
    response = client.get("/favicon.ico")

    assert response.headers["cache-control"] == "no-cache"


def test_API_の応答は共有のキャッシュに保存させない(client: TestClient) -> None:
    """CACHING-4

    Front Door などの共有のキャッシュに API の応答が残ると、他の人の応答が返り、情報が漏れるため。
    """
    health = client.get("/api/health")
    nothing = client.get("/api/nothing")

    assert health.headers["cache-control"] == "no-store"
    assert nothing.headers["cache-control"] == "no-store"
