---
name: ccskill-nanobanana
description: |
  画像生成が必要な時に使用するスキル。
  Google Nano Banana (Gemini Image API) で高品質な画像を生成・編集します。
  3つのモデルに対応: Nano Banana 3 (デフォルト。透過 PNG、レイヤー分解、
  文字を編集できるレイヤー付き SVG、拡大、マスクによる部分編集、最大 8K)、
  Nano Banana 2 Lite (最速)、Nano Banana Pro (高密度テキスト・複雑な指示の追従)。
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

プロンプトは必須。ただし `--task upscale` のときはプロンプトを指定しない。

### オプション

| オプション | 説明 | デフォルト | 選択肢 |
|--------|------|---------|---------|
| `--model` | 使用モデル | `nb3` | `nb3`, `lite`, `pro`, 任意の Gemini 画像モデルID |
| `--resolution` | 出力解像度 | nb3: `1K` / lite: `1K` / pro: `2K`。`--task svg` と `upscale` では送らない (API の既定の `2K`) | lite: `1K` のみ / nb3: `1K`, `2K`, `4K`, `8K` / pro: `1K`, `2K`, `4K` |
| `--aspect` | アスペクト比 | `16:9`。`--reference` があるときは送らない (参照画像の比率のまま)。`--task upscale` では指定不可 | `1:1`, `16:9`, `9:16`, `4:3`, `3:2` など。nb3 は `1:4`, `4:1`, `1:8`, `8:1`, `21:9` を含む14種 |
| `--thinking` | 思考の深さ | モデルの既定 (nb3: `medium` / lite: `minimal`) | lite: `minimal`, `high` / nb3: `minimal`, `medium`, `high` / pro: 指定不可 |
| `--background` | 背景 (nb3 のみ) | 送らない (モデルの既定) | `auto`, `transparent`, `opaque` |
| `--task` | 特殊な処理 (nb3 のみ) | なし | `svg` (レイヤー付き SVG とプレビュー PNG)、`upscale` (`--reference` の画像を拡大。`--reference` が1枚以上必要で、プロンプト・`--aspect`・`--mask`・`--thinking` は指定できない) |
| `--mask` | 部分編集用のマスク PNG (nb3 のみ) | なし | 1枚目の `--reference` (PNG/JPEG/WebP) が編集対象で、マスクはそれと同じ画素数の PNG にする。白 (値 127 より大きい) の部分が編集される。`--task` とは併用できない |
| `--output` | 出力ディレクトリ | `./generated_images` | 任意のパス |
| `--reference` | 参照画像(複数指定可) | なし | 画像ファイルパス (`--mask` と合わせて最大14枚) |

### モデルの選び方

| | Nano Banana 3 (`nb3`、デフォルト) | Nano Banana 2 Lite (`lite`) | Nano Banana Pro (`pro`) |
|---|---|---|---|
| モデルID | `gemini-nano-banana-3` | `gemini-3.1-flash-lite-image` | `gemini-3-pro-image` |
| 1枚あたりの単価 | $0.0336 (1K) / $0.0504 (2K) / $0.113 (4K) / $0.3402 (8K)。ほかに入力と思考の分がかかる | 約 $0.034 (1K) | 約 $0.134 (1K/2K) 〜 $0.24 (4K) |
| 試行の結果 (各1回) | 1K: 8.5 秒・約 $0.039。2K: 16 秒・約 $0.056。4K: 24 秒・約 $0.12。8K: 43 秒・約 $0.35。レイヤー分解: 31〜82 秒・約 $0.16〜0.21。SVG: 57 秒・約 $0.15 | 1K: 3.8 秒・約 $0.034 | 未計測 |
| 解像度 | 1K / 2K / 4K / 8K | 1K のみ | 1K / 2K / 4K |
| 思考の深さ | `minimal` / `medium` (既定) / `high` | `minimal` (既定) / `high` | 固定 (変更不可) |
| 得意分野 | 日常的な画像、透過素材、レイヤー分解、編集できる SVG、拡大、マスク編集、ほかの部分を変えない編集 | 速さを優先する下書きや、手早い試行の繰り返し | 高密度テキスト、複雑なインフォグラフィック、複数参照の厳密な合成 |

**デフォルトは `nb3`。** 同じプロンプトで比べた1回の試行では、nb3 はプロンプトにある物だけで画像を構成し、
lite は指示していない物を描き足した。

速さを優先するとき（手早い下書きを何枚も作るときなど）は `lite` に切り替える。1回の試行では、1K で nb3 の
約2倍の速さで、費用もわずかに安かった。

以下の場合は `pro` へ切り替える:
- 長文・高密度の可読テキスト（インフォグラフィック、文章入りポスター）
- 複雑な多段指示の追従や厳密なレイアウト制御

### 使用例

基本の生成 (nb3, 1K):
```bash
ccskill-nanobanana generate "水彩画スタイルでピアノを弾く猫"
```

lite で手早く下書き:
```bash
ccskill-nanobanana generate "水彩画スタイルでピアノを弾く猫" --model lite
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

透過 PNG (nb3):
```bash
ccskill-nanobanana generate "a die-cut sticker of a rocket launching, thick even white die-cut contour, isolated on a transparent background" \
  --model nb3 --background transparent --aspect 1:1
```

レイヤー分解 (nb3。分けたい層をプロンプトで指示し、1152x864 の部分は入力画像の実際の画素数に書き換える。`--background` は指定しない):
```bash
ccskill-nanobanana generate "Split this photo into 3 pixel-aligned layers. Every layer must use the same 1152x864 canvas as the input, and each object must stay at exactly the same pixel coordinates and size. Do not move, enlarge, shrink, center, or crop anything. Layer 1: the background with the objects removed and inpainted. Layer 2: the mug, on transparency. Layer 3: the plant, on transparency." \
  --model nb3 --reference ./photo.png --thinking high
```

文字を編集できるレイヤー付き SVG (nb3):
```bash
ccskill-nanobanana generate "A layered jazz festival poster with editable text: title 'PARIS JAZZ 2026'" \
  --model nb3 --task svg --aspect 3:4
```

確定した画像の拡大 (nb3。プロンプトは指定しない):
```bash
ccskill-nanobanana generate --task upscale --model nb3 --reference ./approved.png --resolution 4K
```

マスクによる部分編集 (nb3。マスクの白い部分が編集される):
```bash
ccskill-nanobanana generate "Replace the masked mug with a matte terracotta mug. Keep everything else unchanged." \
  --model nb3 --reference ./photo.png --mask ./mask.png
```

## プロンプトガイド（プロンプト作成前に読むこと）

選択したモデルに対応するガイドを Read してからプロンプトを作成する:

- **nb3** (デフォルト): [guides/prompting-nb3.md](guides/prompting-nb3.md) —
  編集時に変えないものを並べる書き方、思考の深さの使い分け、
  透過・レイヤー分解・SVG・拡大・マスク編集のプロンプトとオプション、この CLI で試した結果
- **Lite**: [guides/prompting-lite.md](guides/prompting-lite.md) —
  5つの基本要素 (Style/Subject/Setting/Action/Composition)、編集戦略、高速反復ワークフロー
- **Pro**: [guides/prompting-pro.md](guides/prompting-pro.md) —
  クリエイティブディレクター的アプローチ、テキスト描画とインフォグラフィック、
  アイデンティティロック、構図制御、2D→3D

全モデル共通の原則:
- キーワードの羅列ではなく、自然な文章で書く
- 主体・背景・光・雰囲気・質感を具体的に
- 編集時は変更点を直接指示する（「ネクタイを緑に変えて」）
- 画像内テキストは正確な文字列を引用符で囲み、タイポグラフィを説明する

## 出力

- 画像は出力ディレクトリ（デフォルト: `./generated_images`）にタイムスタンプ名で保存
  (例: `20260702_153045.png`)。拡張子は API レスポンスから自動判定 (PNG/JPEG/WebP/SVG)
- 1回の生成で複数の画像が返る場合（レイヤー分解、`--task svg`、複数の参照画像の拡大）は、
  返ってきた順に `{タイムスタンプ}_00`、`{タイムスタンプ}_01` … の名前ですべて保存する。
  `--task svg` では `{タイムスタンプ}_00.svg` (編集できる SVG) と `{タイムスタンプ}_01.png`
  (平坦化したプレビュー) を保存する。SVG が返らなかったときは `{タイムスタンプ}.png` だけになる
- 各画像の隣に JSON メタデータ `{画像名}.json` を出力
  (モデル・プロンプト・解像度・アスペクト比・参照画像を記録。思考の深さ・背景・task・マスクは
  指定したときのみ記録。解像度や縦横比を API や参照画像に任せたときは `resolution`・`aspect_ratio` が、
  `--task upscale` では `prompt` が `null` になる。`--task upscale` では各出力の元画像を `source_image` に記録する)。同じ生成で出た画像には共通の `group_id` と、
  `part_index` / `part_count` を記録する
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
| 日常的な生成と反復 | nanobanana (nb3。速さを優先するときは lite) |
| 高密度な日本語/多言語テキスト、複雑な指示 | gptimage または nanobanana (pro) — 比較検討 |
| 2K/4K 高解像度出力 | nanobanana (pro または nb3) |
| 透過背景 | nanobanana (nb3 のみ。gptimage の gpt-image-2 は非対応) |
| マスクによる部分編集 | gptimage (--mask) または nanobanana (nb3、--mask) — 比較検討 |

## 注意事項

- Nano Banana は有償APIであり、画像ごとに課金される。1K の画像1枚なら nb3 と lite の費用はほぼ同じ
  （1回の試行で約 $0.039 と約 $0.034）だが、解像度を上げる、`--thinking high` にする、レイヤー分解や
  SVG を使う、といった場合は費用が大きく増える（モデルの選び方の「試行の結果」の行を参照）。下書きは 1K で作り、
  設定を上げるのは仕上げの1枚だけにすること
- レイヤー分解では、返ってきたレイヤー1枚ごとに画像1枚分の料金がかかる
- 何十枚もまとめて生成する前に、月の利用額の上限と今月の利用額を https://ai.studio/spend で確かめるよう、ユーザに伝える
- まとめて生成するときも1回ずつ実行し、エラーが出たら次の呼び出しをしない
- 生成画像には SynthID ウォーターマークが含まれる。Nano Banana 3 の画像には
  C2PA のコンテンツ認証情報 (Content Credentials) も付く
- 生成した図表・インフォグラフィックの事実正確性は使用前に検証すること

## トラブルシューティング

まず `ccskill-nanobanana doctor` を実行する。よくある問題:

| 症状 | 対処 |
|---|---|
| `command not found: ccskill-nanobanana` | `cd <repo> && ./install.sh`、`~/.local/bin` が PATH にあるか確認 |
| APIキー関連のエラー | `GEMINI_API_KEY` を設定（環境変数またはリポジトリの `.env`） |
| `doctor` で google-genai に ✗ が付く (`>= 3.8.0 required`) | `cd <repo> && ./install.sh` |
| `モデル ... は解像度 ... に対応していません` | lite は 1K のみ、8K は nb3 のみ。`--resolution` を外すか `--model` を変える |
| `モデル ... は --background の指定に対応していません` (`--task` / `--mask` も同様) | nb3 専用のオプション。`--model nb3` を付ける |
| `モデル ... は思考の深さ ... に対応していません` | pro は `--thinking` を指定できない。lite は `minimal` / `high` のみ |
| `--task upscale では ...` | 拡大には画像だけを渡す。`--reference` を1枚以上指定し、プロンプト・`--aspect`・`--mask`・`--thinking` を外す |
| `--task svg では --mask を指定できません` | SVG の生成ではマスクを使えない。どちらかを外す |
| `--mask を使うときは、...` / `--mask には PNG を指定してください` / `マスクの寸法 ... と違います` / `マスク編集の編集対象は ... にしてください` | 1枚目の `--reference` が編集対象 (PNG/JPEG/WebP)。マスクはそれと同じ画素数の PNG にする |
| マスク編集が API のエラーになる | 編集対象の画像は 512x512 〜 2K にする |
| `[Error] 応答に内容がありませんでした（finish_reason=... / ...）` | 応答がブロックされたか、途中で止まった。理由は括弧内に出る。プロンプトを書き直す。透過画像は不透明な画像よりブロックされやすい |
| 透過画像に市松模様が描かれる、輪郭に明るい縁が残る | プロンプトから "checkerboard" や背景を表す語を取り除く |
| レイヤーの枚数が指示と違う、同じレイヤーが重複する | 指示した枚数どおりに返るとは限らない。重複を削除するか、生成し直す |
| レイヤーが拡大されたり位置がずれたりする | 入力画像の画素数をプロンプトに書き（"Every layer must use the same 1152x864 canvas as the input ..."）、`--thinking high` のままにする。詳しくは prompting-nb3.md |
| `--task svg` に `--background transparent` を付けたのにプレビューが透過にならない | 1回の試行ではプレビューの PNG は透過しなかった。透過 PNG が欲しいときは `--task svg` を付けずに `--background transparent` を使う |
| `[Info] SVG は返りませんでした。返ってきた画像だけを保存します` | SVG が返らないことがあり、プレビューの PNG だけが保存された。生成し直す |
| 429 で `exceeded its monthly spending cap` | 月の利用額の上限に達した。ユーザが https://ai.studio/spend で上限を上げるまで続くため、リトライしない |
| 8K への拡大が失敗する | 8K には 2K 以上の入力が必要。先に 2K へ拡大する |
| 旧スキル `nano-banana-pro` が残っている | `./install.sh` を再実行（旧登録を自動移行する） |
