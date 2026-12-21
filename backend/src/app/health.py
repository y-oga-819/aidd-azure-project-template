"""ヘルスチェック(`/api/health`)が返す内容。プロセスが応答できるかだけを表す。"""

from typing import TypedDict


class HealthStatus(TypedDict):
    status: str


def health() -> HealthStatus:
    return {"status": "ok"}
