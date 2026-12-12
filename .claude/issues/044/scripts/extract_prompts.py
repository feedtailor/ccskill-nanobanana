"""企画書 01-showcase-plan.md からプロンプトを取り出し、prompts/<ID>.txt に保存する

- 「P01-1」のような ID の行の直後にある ```text ブロックを、その ID のプロンプトとする
- 表の行「| P12-B | `...` |」は、バッククォートの中身をプロンプトとする
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
plan = (HERE / "01-showcase-plan.md").read_text(encoding="utf-8").splitlines()
out = HERE / "prompts"
out.mkdir(exist_ok=True)

found: dict[str, str] = {}
current = None
i = 0
while i < len(plan):
    line = plan[i]
    m = re.match(r"^(P\d\d-[A-Za-z0-9-]+)", line)
    if m:
        current = m.group(1)
    elif line.strip() == "```text" and current:
        body = []
        i += 1
        while plan[i].strip() != "```":
            body.append(plan[i])
            i += 1
        found[current] = "\n".join(body).strip()
        current = None
    else:
        row = re.match(r"^\| (P\d\d-[A-Z]) \| `(.+)` \|$", line)
        if row:
            found[row.group(1)] = row.group(2)
    i += 1

for pid, text in found.items():
    (out / f"{pid}.txt").write_text(text + "\n", encoding="utf-8")
print(len(found), "prompts:", " ".join(sorted(found)))
