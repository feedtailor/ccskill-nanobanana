# ccskill-nanobanana

[English README](README.md)

Google Nano Banana を使った Claude Code 用の画像生成スキルです。

## 特徴

- Nano Banana 2 Lite と Nano Banana Pro に対応しています。
- 縦横比(アスペクト比)や解像度が指定できます。
- 既存画像を元に一部を書き換えたり加工することが可能です。
- ユーザレベルのスキルとしてインストールされるため、すべてのプロジェクトから使用できます。
- 画像生成時のプロンプトやモデル、オプション等の情報をJSONに保存します。
- 生成した画像は共通のギャラリーストアに蓄積され、ccskill-gallery で振り返れます。

## 作例
[作例集](docs/gallery.ja.md) を参照してください。

## 必要環境

- **Python 3.10 以上**
- **Gemini API キー** — [Google AI Studio](https://aistudio.google.com/apikey) で取得
  > Nano Banana は有償APIのため、課金設定が必要です

## インストール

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

### コマンドで作る
ターミナルからワンライナーで使用することもできます。

```bash
# 標準（Lite）で生成
ccskill-nanobanana generate "水彩画風のピアノを弾く猫"

# Pro を使い、解像度と縦横比を指定
ccskill-nanobanana generate "夕焼けの海岸線" --model pro --resolution 4K --aspect 16:9

# 手元の画像を渡して描き変える
ccskill-nanobanana generate "背景を夕焼けに変える" --reference ./original.png
```

### オプション

| オプション | 内容 | 既定値 |
|---|---|---|
| `--model` | `lite` または `pro` | `lite` |
| `--resolution` | `1K` / `2K` / `4K`（Lite は 1K のみ） | Lite=1K, Pro=2K |
| `--aspect` | 縦横比（例 `16:9`, `1:1`） | `16:9` |
| `--reference` | 参照する画像（最大14枚） | なし |

### モデル比較

| | Lite（デフォルト） | Pro |
|---|---|---|
| モデルID | `gemini-3.1-flash-lite-image` | `gemini-3-pro-image` |
| コスト(目安) | 約 $0.034 / 枚 | 約 $0.134〜$0.24 / 枚 |
| 解像度 | 1K | 1K / 2K / 4K |
| 得意分野 | 日常的な画像、高速な反復 | 高密度テキスト、インフォグラフィック、2K/4K |

## 生成画像をギャラリーで振り返る
生成した画像はプロジェクトを問わず `~/.ccskill-nanobanana/gallery/` にファイルとして蓄積されます（`CCSKILL_NANOBANANA_GALLERY_DIR` で変更可）。

```bash
ccskill-nanobanana browse
```

[ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) を導入していれば、`browse` はそちらを起動します。ccskill-omniflash や ccskill-gptimage の生成物もまとめて振り返れる横断ビューアです。`--port` `--bind` `--no-open` はそのまま渡されます（リモート開発時は `ccskill-nanobanana browse --bind 0.0.0.0` で別マシンのブラウザから閲覧できます）。

未導入の場合、`browse` はビューアの代わりに保存先のパスと導入方法を案内します。ファイル自体はいつでも残っているのでご安心下さい。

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

## 更新

```bash
cd /path/to/ccskill-nanobanana && git pull
```

## アンインストール

```bash
ccskill-nanobanana uninstall
```

## テスト

```bash
venv/bin/python -m pytest tests/ -v
```

## トラブルシューティング
`ccskill-nanobanana doctor` で環境の確認ができます。

| 症状 | 対処 |
|---|---|
| `command not found` | `./install.sh` を再実行して下さい。`~/.local/bin` が PATH にあるか確認して下さい |
| APIキーのエラー | リポジトリ直下の `.env` か環境変数に `GEMINI_API_KEY` が設定されているか確認して下さい。 |


## ライセンス
MIT


