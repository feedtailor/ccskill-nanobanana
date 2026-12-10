# ccskill-nanobanana

[English README](README.md)

Google Nano Banana を使った Claude Code 用の画像生成スキルです。

## 特徴

- Nano Banana 2 Lite、Nano Banana 3、Nano Banana Pro に対応しています。
- 縦横比(アスペクト比)や解像度が指定できます。
- Nano Banana 3 では、背景が透明な PNG の作成、画像のレイヤーへの分解、文字を後から編集できる SVG の作成、最大 8K への拡大、マスクで指定した部分だけの編集ができます。
- 既存画像を元に一部を書き換えたり加工することが可能です。
- ユーザレベルのスキルとしてインストールされるため、すべてのプロジェクトから使用できます。
- 画像生成時のプロンプトやモデル、オプション等の情報をJSONに保存します。
- 生成した画像は共通のギャラリーストアに蓄積され、ccskill-gallery で振り返れます。

## 作例
[作例集](docs/gallery.ja.md) を参照してください。

## インストール
### 必要環境

- **Python 3.11 以上**
- **Gemini API キー** — [Google AI Studio](https://aistudio.google.com/apikey) で取得
  > Nano Banana は有償APIのため、課金設定が必要です

### 手順

```bash
# 1. cloneで取得する
git clone https://github.com/feedtailor/ccskill-nanobanana.git
cd ccskill-nanobanana

# 2. APIキーの設定する
echo 'GEMINI_API_KEY=your-api-key-here' > .env

# 3. インストールする
./install.sh
```

### インストール処理詳細
`install.sh` では以下の2つが登録されます。

- `ccskill-nanobanana` コマンドの登録 (`~/.local/bin`)
- ユーザレベルで Claude Code スキルを登録（`~/.claude/skills/ccskill-nanobanana`）

特定のプロジェクトでのみ使いたい場合は、プロジェクト配下にスキルを移動して下さい。

### 旧バージョンからの移行

本スキルを2026年7月3日より前にご利用の場合、`./install.sh` を実行して下さい。以下が不要となりますので、手動で削除して下さい。

- プロジェクト毎の `.claude/skills/nano-banana-pro`
- シェル設定の `CCSKILL_NANOBANANA_DIR`



## 使い方
### Claude Code に依頼する
作りたい画像を言葉で伝えて下さい。

> 「富士山から昇る朝日のヒーロー画像を生成して」

モデル選定・プロンプト作成・コマンド実行は Claude が行います。

### ccskill-nanobanana コマンド
ターミナルからワンライナーで以下のように使用することも可能です。

```bash
# 標準（Lite）で生成
ccskill-nanobanana generate "水彩画風のピアノを弾く猫"

# Pro を使い、解像度と縦横比を指定
ccskill-nanobanana generate "夕焼けの海岸線" --model pro --resolution 4K --aspect 16:9

# 手元の画像を渡して描き変える
ccskill-nanobanana generate "背景を夕焼けに変える" --reference ./original.png

# Nano Banana 3 で背景が透明なステッカーを作る
ccskill-nanobanana generate "ロケットのダイカットステッカー" --model nb3 --background transparent --aspect 1:1

# Nano Banana 3 で手元の画像を 4K に拡大する（プロンプトは指定しない）
ccskill-nanobanana generate --task upscale --model nb3 --reference ./approved.png --resolution 4K
```

オプション一覧は以下の通りです。

| オプション | 内容 | 既定値 |
|---|---|---|
| `--model` | `lite`、`nb3`、`pro` のいずれか | `lite` |
| `--resolution` | `1K` / `2K` / `4K` / `8K`（Lite は 1K のみ、8K は Nano Banana 3 のみ） | Lite=1K, Nano Banana 3=1K（`--task` 指定時は 2K）, Pro=2K |
| `--aspect` | 縦横比（例 `16:9`, `1:1`。Nano Banana 3 は `1:4`, `4:1`, `1:8`, `8:1` も可） | `16:9`（参照画像があるときは参照画像の比率） |
| `--thinking` | 思考の深さ `minimal` / `medium` / `high`（Lite は `minimal` と `high` のみ、Pro は指定不可） | モデルの既定 |
| `--background` | Nano Banana 3 のみ。背景を `auto` / `transparent`（透明） / `opaque` から選びます | モデルの既定 |
| `--task` | Nano Banana 3 のみ。`svg` でレイヤー付き SVG を作り、`upscale` で参照画像を拡大します（拡大ではプロンプト・`--aspect`・`--thinking` を指定しません） | なし |
| `--mask` | Nano Banana 3 のみ。部分編集に使うマスクの PNG で、編集対象の1枚目の参照画像と同じ大きさにします。白い部分だけを編集します | なし |
| `--reference` | 参照する画像（`--mask` と合わせて最大14枚） | なし |


## 更新

```bash
cd /path/to/ccskill-nanobanana && git pull
```

Nano Banana 3 に対応する前のバージョンから更新する場合は、続けて `./install.sh` を実行して下さい。Python 3.11 以上と google-genai 3.8.0 以上の環境に作り直します。

## アンインストール

```bash
ccskill-nanobanana uninstall
```

## 生成画像の保存とギャラリー
生成した画像は `~/.ccskill-nanobanana/gallery/` に蓄積されます。Webアプリの [ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) を使って以下のようにブラウザで生成画像を振り返ることができます。詳しくは [ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) をご覧ください。

![ccskill-gallery で複数スキル横断の生成画像を一覧表示している様子](assets/ccskill-gallery/browse.png)



## 技術情報
### 画像生成モデル比較

| | Lite（デフォルト） | Nano Banana 3 | Pro |
|---|---|---|---|
| モデルID | `gemini-3.1-flash-lite-image` | `gemini-nano-banana-3` | `gemini-3-pro-image` |
| コスト(目安) | 約 $0.034 / 枚 | 約 $0.034 (1K)〜$0.34 (8K) / 枚 | 約 $0.134〜$0.24 / 枚 |
| 解像度 | 1K | 1K / 2K / 4K / 8K | 1K / 2K / 4K |
| 得意分野 | 日常的な画像、高速な反復 | 透過、レイヤー分解、SVG、拡大、マスク編集 | 高密度テキスト、インフォグラフィック、2K/4K |

## 生成情報JSONファイル
生成した画像と同一フォルダに以下のようなJSONを出力します。

```json
{
  "model": "gemini-3.1-flash-lite-image",
  "model_alias": "lite",
  "prompt": "水彩画スタイルでピアノを弾く猫",
  "resolution": "1K",
  "aspect_ratio": "16:9",
  "reference_images": [],
  "mime_type": "image/png",
  "timestamp": "2026-07-02T15:30:45"
}
```

レイヤー分解などで1回の生成から複数の画像が返った場合は、`{タイムスタンプ}_00.png`、`{タイムスタンプ}_01.png` … の名前で保存します。各 JSON には、共通の `group_id` と、`part_index`・`part_count` も記録します。

### トラブルシューティング
`ccskill-nanobanana doctor` で環境の確認ができます。

| 症状 | 対処 |
|---|---|
| `command not found` | `./install.sh` を再実行して下さい。`~/.local/bin` が PATH にあるか確認して下さい |
| APIキーのエラー | リポジトリ直下の `.env` か環境変数に `GEMINI_API_KEY` が設定されているか確認して下さい。 |


## ライセンス
MIT


