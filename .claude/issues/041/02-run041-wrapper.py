"""issue 041 の実測用ラッパー（リポジトリのコードは変更しない）

generate_image.main() をそのまま実行し、API 呼び出しごとの所要時間と
usage_metadata（トークン数）を log041.jsonl に追記する。

使い方:
    python run041.py <ラベル> -- <generate_image.py に渡す引数...>
"""

import json
import sys
import time
from pathlib import Path

# このファイルは .claude/issues/041/ に置かれているので、3つ上がリポジトリの最上位
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

import generate_image  # noqa: E402

LOG = Path(__file__).parent / "log041.jsonl"


def main() -> int:
    if "--" not in sys.argv:
        print("usage: run041.py <label> -- <args...>")
        return 2
    sep = sys.argv.index("--")
    label = sys.argv[1]
    cli_args = sys.argv[sep + 1:]

    real_client_cls = generate_image.genai.Client
    records = []

    class LoggingClient:
        def __init__(self, *a, **kw):
            self._inner = real_client_cls(*a, **kw)
            self.models = self

        def generate_content(self, **kw):
            start = time.monotonic()
            response = self._inner.models.generate_content(**kw)
            elapsed = time.monotonic() - start
            usage = response.usage_metadata
            records.append({
                "label": label,
                "args": cli_args,
                "elapsed_sec": round(elapsed, 2),
                "usage": usage.model_dump(mode="json", exclude_none=True) if usage else None,
                "parts": [
                    {
                        "thought": bool(p.thought),
                        "mime": p.inline_data.mime_type if p.inline_data else None,
                        "bytes": len(p.inline_data.data) if p.inline_data and p.inline_data.data else 0,
                        "text": (p.text[:200] if p.text else None),
                    }
                    for p in (response.parts or [])
                ],
                "finish_reason": (
                    response.candidates[0].finish_reason.value
                    if response.candidates and response.candidates[0].finish_reason
                    else None
                ),
            })
            return response

    generate_image.genai.Client = LoggingClient
    sys.argv = ["generate_image.py", *cli_args]
    exit_code = 0
    try:
        generate_image.main()
    except SystemExit as e:
        exit_code = e.code or 0
    finally:
        with LOG.open("a", encoding="utf-8") as f:
            for r in records:
                r["exit_code"] = exit_code
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        for r in records:
            print(f"[041] {label}: {r['elapsed_sec']}s usage={r['usage']}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
