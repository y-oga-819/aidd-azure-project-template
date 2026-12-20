from aidd_spec.plan import pending

PLAN = """\
# 計画: 骨格

## 5. テストケース一覧

| ID | テスト名 | 状態 |
|---|---|---|
| HEALTH-1 | ヘルスチェックはプロセスが応答すれば ok を返す | 変更 |
| HEALTH-2 | 画面を開くと API の状態が表示される | 新規(後の PR) |
"""


def test_後の_PR_で足す行だけを残っている行として挙げる() -> None:
    """PLAN-PENDING-1

    後の PR が作られないまま止まると、計画のテストが足されないまま残るので、
    残っている行を見えるようにするため。
    """
    rows = pending(PLAN)

    assert [(row.test_id, row.name) for row in rows] == [
        ("HEALTH-2", "画面を開くと API の状態が表示される")
    ]
