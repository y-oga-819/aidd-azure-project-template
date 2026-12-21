from fastapi.testclient import TestClient


def test_ヘルスチェックはプロセスが応答すれば_ok_を返す(client: TestClient) -> None:
    """HEALTH-1

    アプリが応答できるかを、外から確かめる口として使うため。
    DB などの依存先を含めると、依存先の障害でアプリが再起動を繰り返すので、
    プロセスの応答だけを見る。
    """
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
