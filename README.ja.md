# ccskill-nanobanana

[English README](README.md)

Google Nano Banana ファミリー (Gemini Image API) を使用した Claude Code 用
画像生成スキルです。**ccskill** シリーズの一員です
（姉妹スキル: [ccskill-gptimage](https://github.com/feedtailor/ccskill-gptimage)）。

## 特徴

- **2つのモデル対応**: Nano Banana 2 Lite（`gemini-3.1-flash-lite-image`、高速・低コスト、デフォルト）と Nano Banana Pro（`gemini-3-pro-image`、高解像度・高密度テキスト）
- **ワンコマンドインストール**: clone → `./install.sh` で完了
- **どこでも使える**: ユーザレベルの Claude Code スキルと `ccskill-nanobanana` CLI をどのプロジェクトからでも利用可能
- **生成記録**: 全画像に JSON メタデータ（プロンプト・モデル・オプション）を付与
- **ギャラリー内蔵**: 生成画像をユーザ共通で蓄積し、`ccskill-nanobanana browse` でいつでも閲覧（MidJourney 風ローカルギャラリー、静的 HTML/CSS/JS のみ）
- 参照画像による編集（最大14枚）、アスペクト比・解像度の指定

## 作例

[能力調査ギャラリー](docs/gallery.ja.md) を参照してください。Lite で26ジャンルを
生成（ccskill-gptimage ギャラリーと同一プロンプトで横比較可能）し、
Lite と Pro の比較も掲載しています。

## 必要環境

- **Python 3.10 以上**
- **Gemini API キー** — [Google AI Studio](https://aistudio.google.com/apikey) で取得
  > Nano Banana は有償APIのため、課金設定が必要です

## セットアップ

```bash
# 1. クローン
git clone https://github.com/feedtailor/ccskill-nanobanana.git
cd ccskill-nanobanana

# 2. APIキーの設定
echo 'GEMINI_API_KEY=your-api-key-here' > .env

# 3. インストール
./install.sh
```

`install.sh` は冪等で、以下を全て自動で行います:

1. Python 3.10+ を探して venv と依存関係を構築
2. `ccskill-nanobanana` コマンドを `~/.local/bin` に登録
3. ユーザレベルの Claude Code スキルを登録（`~/.claude/skills/ccskill-nanobanana`）
4. 旧バージョン **nano-banana-pro** (v1) のスキル登録を自動マイグレーション
5. APIキー設定の確認（存在確認のみ。秘密の中身は読みません）

### v1 (nano-banana-pro) からの移行

`./install.sh` を実行するだけです。旧いユーザレベルのスキル登録は自動で
置き換えられます。プロジェクト個別に symlink を作っていた場合
（`your-project/.claude/skills/nano-banana-pro`）は削除してください。
スキルはユーザレベル登録になり、全プロジェクトで使えます。
シェル設定に残っている `CCSKILL_NANOBANANA_DIR` の export は不要になりました
（残っていても無害です）。

## 使い方

Claude Code のどのプロジェクトでも、こう頼むだけです:

> 「富士山から昇る朝日のヒーロー画像を生成して」

モデル選定・プロンプト作成・コマンド実行は Claude が行います。

### CLI

```bash
ccskill-nanobanana generate "水彩画スタイルでピアノを弾く猫"
ccskill-nanobanana generate "夕焼けの海岸線" --model pro --resolution 4K --aspect 16:9
ccskill-nanobanana generate "背景を夕焼けに変更" --reference ./original.png
ccskill-nanobanana browse     # 生成してきた画像を一覧・閲覧
ccskill-nanobanana doctor     # 環境診断
```

### オプション

| オプション | 説明 | デフォルト | 選択肢 |
|--------|------|---------|---------|
| `--model` | 使用モデル | `lite` | `lite`, `pro`, 任意の Gemini 画像モデルID |
| `--resolution` | 出力解像度 | lite: `1K` / pro: `2K` | `1K`, `2K`, `4K`（lite は 1K のみ） |
| `--aspect` | アスペクト比 | `16:9` | `1:1`, `16:9`, `9:16`, `4:3` など |
| `--output` | 出力ディレクトリ | `./generated_images` | 任意のパス |
| `--reference` | 参照画像（複数指定可） | なし | 画像パス（最大14枚） |

### モデル

| | Lite（デフォルト） | Pro |
|---|---|---|
| モデルID | `gemini-3.1-flash-lite-image` | `gemini-3-pro-image` |
| コスト(目安) | 約 $0.034 / 枚 | 約 $0.134〜$0.24 / 枚 |
| 解像度 | 1K | 1K / 2K / 4K |
| 得意分野 | 日常的な画像、高速な反復 | 高密度テキスト、インフォグラフィック、2K/4K |

## ギャラリー

生成した画像は（どのプロジェクトからでも）`~/.ccskill-nanobanana/gallery/`
に蓄積されます（`CCSKILL_NANOBANANA_GALLERY_DIR` で変更可能）。

```bash
ccskill-nanobanana browse
```

`http://127.0.0.1:8765/` で MidJourney 風のローカルギャラリーを表示します:
サムネイル一覧、モデルフィルタ、プロンプト・オプション付き詳細ビュー、
キーボード移動（←/→）、画像ダウンロード、プロンプトや再実行コマンドの
コピーボタン。静的 HTML/CSS/JS のみで、DB・サーバサイドコードは使いません。

サーバはデフォルトで `127.0.0.1` にバインドされます。リモートマシンで開発
している場合は `--bind`（例: `ccskill-nanobanana browse --bind 0.0.0.0`）で
別マシンのブラウザから閲覧できます。

## 出力ファイル

```
generated_images/
├── 20260702_153045.png        # 画像（拡張子は自動判定）
└── 20260702_153045.png.json   # メタデータ
```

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

## アップデート

```bash
cd /path/to/ccskill-nanobanana && git pull
```

symlink 経由のため即座に反映されます。再インストールは不要です。

## アンインストール

```bash
ccskill-nanobanana uninstall
```

コマンドとスキルの symlink を削除します。リポジトリ・venv・ギャラリーは
そのまま残ります。

## テスト

```bash
venv/bin/python -m pytest tests/ -v
```

全テストはオフラインで実行されます（API呼び出しはモック。課金なし）。

## 仕様

- **モデル**: `gemini-3.1-flash-lite-image` (Nano Banana 2 Lite) / `gemini-3-pro-image` (Nano Banana Pro)
- **出力形式**: APIレスポンスから自動判定 (PNG/JPEG/WebP)
- **ファイル名**: タイムスタンプ形式（例: `20260702_153045.png`）
- **ウォーターマーク**: 生成画像には SynthID が含まれます

## トラブルシューティング

まず `ccskill-nanobanana doctor` を実行してください。

| 症状 | 対処 |
|---|---|
| `command not found` | `./install.sh` を再実行。`~/.local/bin` が PATH にあるか確認 |
| APIキーのエラー | `GEMINI_API_KEY` を設定（環境変数またはリポジトリ直下の `.env`） |
| lite で解像度エラー | lite は 1K のみ。`--resolution` を外すか `--model pro` を使用 |
| 旧 `nano-banana-pro` スキルが残る | `./install.sh` を再実行（自動移行されます） |

## ライセンス

MIT
