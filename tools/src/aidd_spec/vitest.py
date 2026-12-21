"""Vitest のテスト一覧(`vitest list --json`)を、pytest のプラグインと同じ形の収集結果に変える。

テストは実行しない。Vitest 5 の `vitest list` はテストのファイルを静的に読むので、
Angular のコンパイルが要らない。
- テスト ID とテスト名は、テスト名の先頭から取る(`it('SCREEN-1 読み込み中は…', …)`)。
  pytest のパラメータの id と同じ形なので、解釈は aidd_spec.spec にそのまま任せる
- `describe` の入れ子はテスト名に含めず、まとまりの名前(pytest の関数名の位置)に入れる
- why は、テストの直前に続く `//` のコメントから取る
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_SEPARATOR = " > "
_COMMENT = re.compile(r"^\s*//\s?(.*)$")


def _why(file: Path, line: int | None) -> str:
    """テスト(1 始まりの行番号)の直前に続く // のコメントを、上から順に返す。"""
    if line is None or not file.is_file():
        return ""
    lines = file.read_text(encoding="utf-8").splitlines()
    comments: list[str] = []
    for index in range(line - 2, -1, -1):
        match = _COMMENT.match(lines[index])
        if not match:
            break
        comments.append(match[1].strip())
    return "\n".join(reversed(comments))


def collect(listed: list[dict[str, Any]], root: Path, component: str) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    for test in listed:
        name: str = test["name"]
        *describes, leaf = name.split(_SEPARATOR)
        file = Path(test["file"])
        path = file.resolve().relative_to(root.resolve()).as_posix()
        location = test.get("location") or {}
        items.append(
            {
                "nodeid": f"{path}::{name}",
                "path": path,
                "function": _SEPARATOR.join(describes) or file.name,
                "doc": _why(file, location.get("line")),
                "param_id": leaf,
                "params": {},
            }
        )
    return {"component": component, "items": items}
