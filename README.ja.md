# ccskill-nanobanana

[English README](README.md)

Google Nano Banana を使った Claude Code 用の画像生成スキルです。Atlas Cloud
を任意の文生図プロバイダーとして選択できます。

## 特徴

- Nano Banana 2 Lite と Nano Banana Pro に対応しています。
- Gemini を既定値のまま、Atlas Cloud の文生図にも対応しています。
- 縦横比(アスペクト比)や解像度が指定できます。
- 既存画像を元に一部を書き換えたり加工することが可能です。
- ユーザレベルのスキルとしてインストールされるため、すべてのプロジェクトから使用できます。
- 画像生成時のプロンプトやモデル、オプション等の情報をJSONに保存します。
- 生成した画像は共通のギャラリーストアに蓄積され、ccskill-gallery で振り返れます。

## 作例
[作例集](docs/gallery.ja.md) を参照してください。

## 必要環境

- **Python 3.10 以上**
- **プロバイダーの API キー** — 既定の Gemini では `GEMINI_API_KEY`、任意の
  Atlas では `ATLASCLOUD_API_KEY` を使用します。
  > どちらも有償 API のため、課金設定が必要です

## インストール

```bash
# 1. cloneで取得する
git clone https://github.com/feedtailor/ccskill-nanobanana.git
cd ccskill-nanobanana

# 2. APIキーの設定する
echo 'GEMINI_API_KEY=your-api-key-here' > .env
# Atlas Cloud を使う場合:
# echo 'ATLASCLOUD_API_KEY=your-atlascloud-api-key-here' > .env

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


## 技術情報
### ccskill-nanobanana コマンド
ターミナルからワンライナーで以下のように使用することも可能です。

```bash
# 標準（Lite）で生成
ccskill-nanobanana generate "水彩画風のピアノを弾く猫"

# Pro を使い、解像度と縦横比を指定
ccskill-nanobanana generate "夕焼けの海岸線" --model pro --resolution 4K --aspect 16:9

# 手元の画像を渡して描き変える
ccskill-nanobanana generate "背景を夕焼けに変える" --reference ./original.png

# Atlas Cloud で文生図
ccskill-nanobanana generate "切り絵風の山景色" --provider atlas --aspect 1:1
```

オプション一覧は以下の通りです。

| オプション | 内容 | 既定値 |
|---|---|---|
| `--provider` | `gemini` または `atlas` | `gemini` |
| `--model` | `lite` / `pro` またはプロバイダーのモデルID | `lite` |
| `--resolution` | `1K` / `2K` / `4K`（Lite は 1K のみ） | Lite=1K, Pro=2K |
| `--aspect` | 縦横比（例 `16:9`, `1:1`） | `16:9` |
| `--reference` | 参照する画像（最大14枚） | なし |

### 画像生成モデル比較

| | Lite（デフォルト） | Pro |
|---|---|---|
| モデルID | `gemini-3.1-flash-lite-image` | `gemini-3-pro-image` |
| コスト(目安) | 約 $0.034 / 枚 | 約 $0.134〜$0.24 / 枚 |
| 解像度 | 1K | 1K / 2K / 4K |
| 得意分野 | 日常的な画像、高速な反復 | 高密度テキスト、インフォグラフィック、2K/4K |

### Atlas Cloud プロバイダー

`--provider atlas` を指定すると Atlas Cloud 経由で生成します。Atlas の既定
モデルは `black-forest-labs/flux-schnell` で、現在 Atlas で指定できる唯一の
モデルです。1K の文生図のみで、
`1:1`、`16:9`、`9:16`、`4:3`、`3:2`、`2:3` に対応します。参照画像と
2K/4K は Gemini のみです。生成 POST は一度だけ送信し、返却された結果 URL
を完了までポーリングします。

## 生成画像の保存とギャラリー
生成した画像は `~/.ccskill-nanobanana/gallery/` にも蓄積されます。Webアプリの [ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) を使って以下のようにブラウザで生成画像を振り返ることができます。詳しくは [ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) をご覧ください。

![ccskill-gallery で複数スキル横断の生成画像を一覧表示している様子](assets/ccskill-gallery/browse.png)

## 生成情報JSONファイル
生成した画像と同一フォルダに以下のようなJSONを出力します。

```json
{
  "provider": "gemini",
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
| APIキーのエラー | Gemini は `GEMINI_API_KEY`、Atlas は `ATLASCLOUD_API_KEY` が `.env` または環境変数に設定されているか確認して下さい。 |


## ライセンス
MIT
