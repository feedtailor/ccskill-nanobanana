"""issue 044 の生成用ラッパー（リポジトリのコードは変更しない）

issue 041 の計測用ラッパー（.claude/issues/041/02-run041-wrapper.py）を元にした。
generate_image.main() をそのまま実行し、API 呼び出しごとの所要時間・トークン数・
費用の見積もり・累計を 03-generation-log.jsonl に追記する。

使い方（リポジトリ直下で実行する）:
    venv/bin/python .claude/issues/044/02-run044-wrapper.py <ラベル> \
        [--prompt-file ID ...] [--est 見積もり額] -- <generate_image.py に渡す引数...>

- --prompt-file ID: prompts/ID.txt を読み、プロンプト（位置引数）として渡す。
  複数指定すると、空行をはさんで連結する
- --est: この呼び出しの見積もり額。累計 + 見積もりが上限を超えるなら実行しない
- 生成画像のギャラリーは generated_images/044/gallery に隔離する

費用は、041.md に記録された公開単価（nb3: 画像の出力 $30 / 100万トークン、
テキストと思考 $7.50、入力 $1.50）とトークン数からの見積もりである。
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LOG = HERE / "03-generation-log.jsonl"
PROMPTS = HERE / "prompts"
WORK = REPO / "generated_images" / "044"
BUDGET_LIMIT = 20.0  # ユーザが決めた上限（ドル）
BUDGET_STOP = 19.5  # 累計 + 見積もりがこれを超える呼び出しは実行しない

PRICE_IMAGE = 30.0 / 1_000_000
PRICE_TEXT = 7.5 / 1_000_000
PRICE_INPUT = 1.5 / 1_000_000

os.environ["CCSKILL_NANOBANANA_GALLERY_DIR"] = str(WORK / "gallery")
sys.path.insert(0, str(REPO))

import generate_image  # noqa: E402


def estimate_cost(usage: dict | None) -> float:
    """usage_metadata から費用を見積もる。画像トークンの内訳がなければ全出力を画像単価で数える"""
    if not usage:
        return 0.0
    candidates = usage.get("candidates_token_count", 0) or 0
    details = usage.get("candidates_tokens_details")
    if details:
        image_tokens = sum(
            d.get("token_count", 0) for d in details if d.get("modality") == "IMAGE"
        )
    else:
        image_tokens = candidates
    text_tokens = max(candidates - image_tokens, 0)
    thoughts = usage.get("thoughts_token_count", 0) or 0
    prompt = usage.get("prompt_token_count", 0) or 0
    return (
        image_tokens * PRICE_IMAGE
        + (text_tokens + thoughts) * PRICE_TEXT
        + prompt * PRICE_INPUT
    )


def cumulative_cost() -> float:
    if not LOG.exists():
        return 0.0
    total = 0.0
    for line in LOG.read_text(encoding="utf-8").splitlines():
        if line.strip():
            total += json.loads(line).get("cost_usd", 0.0)
    return total


def main() -> int:
    argv = sys.argv[1:]
    if "--" not in argv or not argv:
        print("usage: run044 <label> [--prompt-file ID ...] [--est X] -- <args...>")
        return 2
    sep = argv.index("--")
    head, cli_args = argv[:sep], argv[sep + 1:]
    label = head[0]
    prompt_ids: list[str] = []
    est = 0.0
    i = 1
    while i < len(head):
        if head[i] == "--prompt-file":
            prompt_ids.append(head[i + 1])
            i += 2
        elif head[i] == "--est":
            est = float(head[i + 1])
            i += 2
        else:
            print(f"unknown wrapper option: {head[i]}")
            return 2

    before = cumulative_cost()
    if before + est > BUDGET_STOP:
        print(
            f"[044] 中止: 累計 ${before:.3f} + 見積もり ${est:.3f} が "
            f"${BUDGET_STOP} を超えます（上限 ${BUDGET_LIMIT}）"
        )
        return 3

    prompt = None
    if prompt_ids:
        prompt = "\n\n".join(
            (PROMPTS / f"{pid}.txt").read_text(encoding="utf-8").strip()
            for pid in prompt_ids
        )
        cli_args = [prompt, *cli_args]

    real_client_cls = generate_image.genai.Client
    records: list[dict] = []
    outputs: list[str] = []

    class LoggingClient:
        def __init__(self, *a, **kw):
            self._inner = real_client_cls(*a, **kw)
            self.models = self

        def generate_content(self, **kw):
            start = time.monotonic()
            record = {
                "label": label,
                "time": datetime.now().isoformat(timespec="seconds"),
                "prompt_ids": prompt_ids,
                "args": cli_args,
            }
            records.append(record)
            try:
                response = self._inner.models.generate_content(**kw)
            except Exception as e:
                record["elapsed_sec"] = round(time.monotonic() - start, 2)
                record["error"] = f"{type(e).__name__}: {e}"[:500]
                raise
            record["elapsed_sec"] = round(time.monotonic() - start, 2)
            usage = response.usage_metadata
            record["usage"] = (
                usage.model_dump(mode="json", exclude_none=True) if usage else None
            )
            record["parts"] = [
                {
                    "thought": bool(p.thought),
                    "mime": p.inline_data.mime_type if p.inline_data else None,
                    "bytes": len(p.inline_data.data)
                    if p.inline_data and p.inline_data.data
                    else 0,
                    "text": (p.text[:200] if p.text else None),
                }
                for p in (response.parts or [])
            ]
            record["finish_reason"] = (
                response.candidates[0].finish_reason.value
                if response.candidates and response.candidates[0].finish_reason
                else None
            )
            return response

    real_generate = generate_image.generate_image

    def capturing_generate(**kw):
        result = real_generate(**kw)
        outputs.extend(result)
        return result

    generate_image.genai.Client = LoggingClient
    generate_image.generate_image = capturing_generate
    sys.argv = ["generate_image.py", *cli_args]
    exit_code = 0
    try:
        generate_image.main()
    except SystemExit as e:
        exit_code = e.code or 0
    finally:
        total = before
        with LOG.open("a", encoding="utf-8") as f:
            for r in records:
                r["exit_code"] = exit_code
                r["outputs"] = outputs
                r["cost_usd"] = round(estimate_cost(r.get("usage")), 5)
                total += r["cost_usd"]
                r["cumulative_usd"] = round(total, 5)
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        for r in records:
            usage = r.get("usage") or {}
            print(
                f"[044] {label}: {r.get('elapsed_sec')}s "
                f"cost=${r['cost_usd']:.4f} cumulative=${r['cumulative_usd']:.4f} "
                f"thoughts={usage.get('thoughts_token_count')} "
                f"finish={r.get('finish_reason')} error={r.get('error')}"
            )
        if not records:
            print(f"[044] {label}: API は呼ばれませんでした（exit={exit_code}）")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
