from pathlib import Path

from aidd_spec.vitest import collect

from aidd_spec.spec import to_item

SPEC = """\
describe('画面', () => {
  describe('読み込み', () => {
    // 待たされていることが分からないと、二度押しされるため。
    // 二行目の理由。
    it('SCREEN-1 読み込み中は表示する', () => {});
  });
  it('ID のないテスト', () => {});
});
"""


def _listed(root: Path) -> list[dict[str, object]]:
    spec = root / "src" / "app" / "screen.spec.ts"
    spec.parent.mkdir(parents=True)
    spec.write_text(SPEC, encoding="utf-8")
    return [
        {
            "name": "画面 > 読み込み > SCREEN-1 読み込み中は表示する",
            "file": str(spec),
            "location": {"line": 5, "column": 5},
        },
        {"name": "画面 > ID のないテスト", "file": str(spec), "location": {"line": 7, "column": 3}},
    ]


def test_Vitest_のテスト名の先頭から_ID_とテスト名を取り出す(tmp_path: Path) -> None:
    """SPEC-VITEST-1

    画面のテストも、バックエンドのテストと同じ ID の書き方で計画と結ぶため。
    """
    collected = collect(_listed(tmp_path), tmp_path, "frontend")

    item = to_item("frontend", collected["items"][0])

    assert (item.test_id, item.name) == ("SCREEN-1", "読み込み中は表示する")


def test_ID_の無いテストは_ID_なしとして集める(tmp_path: Path) -> None:
    """SPEC-VITEST-2

    ID の書き漏れを、バックエンドと同じく test:ids で見つけられるようにするため。
    """
    collected = collect(_listed(tmp_path), tmp_path, "frontend")

    item = to_item("frontend", collected["items"][1])

    assert (item.test_id, item.name) == (None, "ID のないテスト")


def test_describe_の入れ子はテスト名に含めない(tmp_path: Path) -> None:
    """SPEC-VITEST-3

    入れ子の名前がテスト名に混ざると、計画のテスト名との照合がずれるため。
    """
    collected = collect(_listed(tmp_path), tmp_path, "frontend")

    item = to_item("frontend", collected["items"][0])

    assert (item.name, item.group) == ("読み込み中は表示する", "画面 > 読み込み")


def test_vitest_list_の結果を_pytest_の収集と同じ形に変える(tmp_path: Path) -> None:
    """SPEC-VITEST-4

    仕様一覧・計画の照合・ID の検査が、収集結果の形だけを読んで、
    そのまま画面のテストにも使えるようにするため。
    テストの直前のコメントを why として読む。
    """
    collected = collect(_listed(tmp_path), tmp_path, "frontend")

    assert collected["component"] == "frontend"
    assert collected["items"][0] == {
        "nodeid": "src/app/screen.spec.ts::画面 > 読み込み > SCREEN-1 読み込み中は表示する",
        "path": "src/app/screen.spec.ts",
        "function": "画面 > 読み込み",
        "doc": "待たされていることが分からないと、二度押しされるため。\n二行目の理由。",
        "param_id": "SCREEN-1 読み込み中は表示する",
        "params": {},
    }
