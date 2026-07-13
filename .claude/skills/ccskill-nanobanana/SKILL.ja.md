---
name: ccskill-nanobanana
description: |
  画像生成が必要な時に使用するスキル。
  Google Nano Banana (Gemini Image API) で高品質な画像を生成・編集します。
  2つのモデルに対応: Nano Banana 2 Lite (高速・低コスト、デフォルト) と
  Nano Banana Pro (高解像度・高密度テキスト・複雑な指示の追従)。
  ロゴ、インフォグラフィック、イラスト、写実画像などに対応。
---

# ccskill-nanobanana — Nano Banana 画像生成スキル

## 概要

Google Nano Banana ファミリー (Gemini Image API) で画像を生成するスキル。
ユーザは意図を伝えるだけでよい（「ブログ記事のヒーロー画像が欲しい」）。
モデル選定・構造化プロンプトの作成・パラメータ選択・コマンド実行は Claude が担う。
ユーザ自身にプロンプトを書かせないこと。

姉妹スキル: `ccskill-gptimage` (OpenAI gpt-image-2)。両方インストールされている場合は
後述の「姉妹スキル比較」を参照して使い分けること。

## 前提条件

- リポジトリを `./install.sh` でインストール済みであること
  (`~/.local/bin` に `ccskill-nanobanana` コマンドが登録される)
- コマンドが PATH にない場合は venv を直接使う:
  `$CCSKILL_NANOBANANA_DIR/venv/bin/python $CCSKILL_NANOBANANA_DIR/generate_image.py "プロンプト"`
- Gemini API キーの設定が必要 (`GEMINI_API_KEY` 環境変数、またはリポジトリ直下の `.env`)。
  取得先: https://aistudio.google.com/apikey
- 問題があれば `ccskill-nanobanana doctor` で診断すること

## 使い方

```bash
ccskill-nanobanana generate "プロンプト" [オプション...]
```

### オプション

| オプション | 説明 | デフォルト | 選択肢 |
|--------|------|---------|---------|
| `--model` | 使用モデル | `lite` | `lite`, `pro`, 任意の Gemini 画像モデルID |
| `--resolution` | 出力解像度 | lite: `1K` / pro: `2K` | `1K`, `2K`, `4K` (lite は 1K のみ) |
| `--aspect` | アスペクト比 | `16:9` | `1:1`, `16:9`, `9:16`, `4:3`, `3:2` など |
| `--output` | 出力ディレクトリ | `./generated_images` | 任意のパス |
| `--reference` | 参照画像(複数指定可) | なし | 画像ファイルパス (最大14枚) |

### モデルの選び方

| | Nano Banana 2 Lite (`lite`) | Nano Banana Pro (`pro`) |
|---|---|---|
| モデルID | `gemini-3.1-flash-lite-image` | `gemini-3-pro-image` |
| コスト(目安) | 約 $0.034 / 枚 (1K) | 約 $0.134 (1K/2K) 〜 $0.24 (4K) / 枚 |
| 解像度 | 1K のみ | 1K / 2K / 4K |
| 速度 | 非常に高速 | 遅め ("thinking" モデル) |
| 得意分野 | 日常的な画像、反復試行、下書き、イラスト、写真 | 高密度テキスト、複雑なインフォグラフィック、2K/4K出力、複数参照の厳密な合成 |

**デフォルトは `lite`。** 以下の場合に `pro` へ切り替える:
- 2K/4K 解像度の出力が必要なとき
- 長文・高密度の可読テキスト（インフォグラフィック、文章入りポスター）
- 複雑な多段指示の追従や厳密なレイアウト制御

### 使用例

基本の生成 (lite, 1K):
```bash
ccskill-nanobanana generate "水彩画スタイルでピアノを弾く猫"
```

Pro で高解像度ワイド画像:
```bash
ccskill-nanobanana generate "夕焼けの海岸線、シネマティック" --model pro --resolution 4K --aspect 16:9
```

参照画像による編集:
```bash
ccskill-nanobanana generate "背景を夕焼けに変更" --reference ./original.png
ccskill-nanobanana generate "この人物をこのポーズで描いて" --reference ./person.png --reference ./pose.png
```

参照画像の用途: 部分編集（背景・色調）、スタイル転写、キャラクター一貫性、画像合成。

## プロンプトガイド（プロンプト作成前に読むこと）

選択したモデルに対応するガイドを Read してからプロンプトを作成する:

- **Lite** (デフォルト): [guides/prompting-lite.md](guides/prompting-lite.md) —
  5つの基本要素 (Style/Subject/Setting/Action/Composition)、編集戦略、高速反復ワークフロー
- **Pro**: [guides/prompting-pro.md](guides/prompting-pro.md) —
  クリエイティブディレクター的アプローチ、テキスト描画とインフォグラフィック、
  アイデンティティロック、構図制御、2D→3D

両モデル共通の原則:
- キーワードの羅列ではなく、自然な文章で書く
- 主体・背景・光・雰囲気・質感を具体的に
- 編集時は変更点を直接指示する（「ネクタイを緑に変えて」）
- 画像内テキストは正確な文字列を引用符で囲み、タイポグラフィを説明する

## 出力

- 画像は出力ディレクトリ（デフォルト: `./generated_images`）にタイムスタンプ名で保存
  (例: `20260702_153045.png`)。拡張子は API レスポンスから自動判定 (PNG/JPEG/WebP)
- 各画像の隣に JSON メタデータ `{画像名}.json` を出力
  (モデル・プロンプト・解像度・アスペクト比・参照画像を記録)
- どのプロジェクトから生成しても、ユーザ共通のギャラリーストアに蓄積される
  (`~/.ccskill-nanobanana/gallery/`、`CCSKILL_NANOBANANA_GALLERY_DIR` で変更可)

## 生成画像のブラウズ

```bash
ccskill-nanobanana browse            # ccskill-gallery が導入済みならそちらへ委譲
ccskill-nanobanana browse --port 9000
ccskill-nanobanana browse --bind 0.0.0.0   # リモート開発時に別マシンから見る場合
```

`browse` 自体はビューアを内蔵していない。
[ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) が導入済み
なら起動する（ccskill-omniflash・ccskill-gptimageの生成物も横断して見られる
ビューア）。`--port`/`--bind`/`--no-open` はそのまま渡す。未導入時はファイルの
保存先を案内するのみで、ギャラリーストアへの蓄積自体は常に行われる。

## 姉妹スキル比較 (vs ccskill-gptimage)

| ユースケース | 第一選択 |
|---|---|
| 高速・低コストな日常生成と反復 | nanobanana (lite) |
| 高密度な日本語/多言語テキスト、複雑な指示 | gptimage または nanobanana (pro) — 比較検討 |
| 2K/4K 高解像度出力 | nanobanana (pro) |
| 透過背景 | nanobanana (gptimage の gpt-image-2 は非対応) |
| マスク付きの参照画像編集 | gptimage (--mask 対応) |

## 注意事項

- Nano Banana は有償APIであり、画像ごとに課金される。タスクが Pro を必要と
  しない限り `lite` を優先すること（モデルの選び方を参照）
- 生成画像には SynthID ウォーターマークが含まれる
- 生成した図表・インフォグラフィックの事実正確性は使用前に検証すること

## トラブルシューティング

まず `ccskill-nanobanana doctor` を実行する。よくある問題:

| 症状 | 対処 |
|---|---|
| `command not found: ccskill-nanobanana` | `cd <repo> && ./install.sh`、`~/.local/bin` が PATH にあるか確認 |
| APIキー関連のエラー | `GEMINI_API_KEY` を設定（環境変数またはリポジトリの `.env`） |
| `モデル ... は解像度 ... に対応していません` | lite は 1K のみ。`--resolution` を外すか `--model pro` を使う |
| 旧スキル `nano-banana-pro` が残っている | `./install.sh` を再実行（旧登録を自動移行する） |
