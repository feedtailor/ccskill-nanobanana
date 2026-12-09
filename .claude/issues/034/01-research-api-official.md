# Nano Banana 3 対応のための一次情報調査メモ

- 調査日: 2026-12-09
- 対象プロジェクト: /Users/oishi/projects/ccskill-nanobanana（generate_image.py / requirements.txt）
- 情報源: 公式ページ（ai.google.dev → aistudio.google.com へ転送、docs.cloud.google.com、cloud.google.com/blog、blog.google、deepmind.google、github.com/googleapis/python-genai）。すべて Firecrawl で本文を取得して読んだもの。取得した本文の写しは `/private/tmp/claude-501/s/311728565174/scratchpad/pages/` にある
- 表記: 各事実の末尾の [S番号] は末尾の出典一覧に対応する

## 1. 結論の要約

1. Nano Banana 3 は実在する。正式名称は「Gemini Nano Banana 3」、モデル ID は `gemini-nano-banana-3`。2026-12-08 に GA（安定版）として公開された。プレビュー版の ID は見当たらず、安定版のみ [S3][S5][S7]
2. Gemini Developer API では有料枠のみ（無料枠なし）。Interactions API と generateContent の両方で使える [S5]
3. 透過画像は `ImageConfig.background`（AUTO / TRANSPARENT / OPAQUE）で指定する。レイヤー構造は「PNG レイヤー分解（プロンプトで指示、専用パラメータなし）」と「レイヤー付き SVG（`ImageConfig.task = SVG_LAYERING`）」の2系統。PSD 出力の記述は読んだページのどこにもなかった [S2][S3][S9][S10]
4. 必要な SDK は google-genai 3.8.0 以上（2026-12-08 リリース）。ただし SDK は 2.34.0 で Python 3.10 のサポートを終了しており、現在の venv（Python 3.10.9 / google-genai 1.52.0）ではそのまま上げられない。さらに 3.0.0 で Gemini Developer API の既定 API バージョンが v1beta から v1 に変わった。Nano Banana 3 の透過・レイヤー・8K などは公式ドキュメント上「v1beta で利用可能」とされている [S11][S12][S8][S2]
5. 料金は 1K で $0.0336/枚、2K $0.0504、4K $0.113、8K $0.3402（Standard）。Batch は半額 [S3][S4]
6. gemini-3-pro-image と gemini-3.1-flash-lite-image に停止予定はない（「No shutdown date announced」）。Nano Banana 2（`gemini-3.1-flash-image`）と Nano Banana 2.1（`gemini-nano-banana-2.1`）も存在する [S6][S5]

## 2. モデルの実在・名称・提供範囲

| No | 項目 | 内容 | 出典 |
|---|---|---|---|
| 1 | 正式名称 | Gemini Nano Banana 3 | [S3][S7] |
| 2 | モデル ID | `gemini-nano-banana-3`（Versions 欄は Stable: `gemini-nano-banana-3` のみ） | [S3] |
| 3 | 発表・公開日 | 2026-12-08（blog.google、Cloud ブログ、リリースノート、非推奨化ページのリリース日すべて同日） | [S1][S5][S6][S7] |
| 4 | Gemini API | 有料枠のみ（Free tier なし）。Interactions API と `generateContent` に対応 | [S5][S3] |
| 5 | AI Studio | 有料 API キー、または Google AI Pro / Ultra 契約者が利用可能 | [S1] |
| 6 | Vertex AI（Gemini platform / Gemini for business） | GA。`global` エンドポイントのみ（地域エンドポイントは 404）。データ所在地指定と CMEK は公開時点で非対応。Express mode の API キーは非対応 | [S7][S8] |
| 7 | 地域 | blog.google は「rolling out globally」。Gemini API 側の国・地域の制限は読んだページに記載なし | [S1] |
| 8 | 入力 | テキスト・画像・動画（音声は不可） | [S3][S7] |
| 9 | トークン上限 | 入力 131,072 / 出力 65,536 | [S3][S7] |

## 3. API 仕様（generateContent）

### 3.1 ImageConfig の項目（Gemini API リファレンス）

| No | フィールド | 取りうる値 | 備考 | 出典 |
|---|---|---|---|---|
| 1 | `aspectRatio` | `1:1` `1:4` `4:1` `1:8` `8:1` `2:3` `3:2` `3:4` `4:3` `4:5` `5:4` `9:16` `16:9` `21:9`（14種） | 未指定時は参照画像から決まる | [S4] |
| 2 | `imageSize` | リファレンス上は `512` `1K` `2K` `4K` | 8K の記載なし（後述の矛盾 C2） | [S4] |
| 3 | `background`（新規） | `BACKGROUND_UNSPECIFIED`(=AUTO) / `AUTO` / `TRANSPARENT` / `OPAQUE` | TRANSPARENT と image/jpeg の組み合わせは INVALID_ARGUMENT | [S4] |
| 4 | `task`（新規） | `TASK_UNSPECIFIED` / `UPSCALE` / `SVG_LAYERING` | UPSCALE は入力画像1枚につき1枚を入力順に返す | [S4] |
| 5 | Part の `imageMetadata.referenceType`（新規） | `REFERENCE_TYPE_UNSPECIFIED` / `BASE_IMAGE` / `MASK` | マスク編集用。MASK は BASE_IMAGE と同じサイズ | [S4] |

### 3.2 解像度・アスペクト比・枚数

- 解像度: `1K`（既定）、`2K`、`4K`、`8K`。8K は v1beta が必要で、クライアント側タイムアウトは 300 秒以上を推奨。小文字（`1k`）は拒否される。0.5K（512px）は Nano Banana 3 では非対応 [S2][S3]
- 解像度は画素面積で定義されている。例: 16:9 の 8K は 10880x6120。1K/2K/4K/8K の出力トークンは 1,120 / 1,680 / 3,780 / 11,340 [S2]
- Vertex では `WIDTHxHEIGHT` の任意寸法（約512x512〜約2048x2048、`aspectRatio` と同時指定不可）にも対応。Gemini API 側のドキュメントにはこの記述がなかった [S7][S8]
- 参照画像: 最大14枚。内訳は物体の高忠実度用が最大10枚、人物の一貫性用が最大4枚（Pro は物体6枚・人物5枚・スタイル3枚） [S2]
- 出力 MIME: `background` 未指定（AUTO）で `mime_type` も未指定の場合、透過なら image/png、不透明なら image/jpeg [S2][S4]
- SVG 出力時は `image/svg+xml` と `image/png`（平坦化したプレビュー）の順で返る [S10]

### 3.3 思考（thinking）

- Nano Banana 3 は `minimal` / `medium`（既定）/ `high` を選べる。Gemini 3.1 Flash Lite Image は `minimal`（既定）/ `high`。Gemini 3 Pro Image は設定不可 [S2][S13]
- generateContent では `thinking_config=types.ThinkingConfig(thinking_level=...)` で指定（Vertex の例） [S8][S9]
- `includeThoughts` の既定は false（Vertex） [S7][S8]
- `max_output_tokens` は画像生成モデルでは指定しないこと（失敗の原因になる） [S2]
- temperature / top_p: Gemini API（Interactions）では「非推奨・画像の拡散サンプリングには効かない」。Vertex では temperature・topP・topK・seed を指定すると HTTP 400（矛盾 C4） [S2][S7]

### 3.4 検索連携（grounding）

- Google 検索（Web）と Google 画像検索の両方に対応。画像検索は `search_types: ["web_search", "image_search"]`（Interactions の例） [S2]
- 料金: 月 5,000 リクエストまで無料（Gemini 3 以降で共有）、以降 1,000 リクエストあたり $14、1日 1,500 リクエストの上限 [S3]
- Web 検索経由の実在人物の画像は使えない [S2]
- upscale と SVG_LAYERING ではツール（検索含む）非対応 [S2]

## 4. 新機能のリクエストとレスポンス

公式の Python 例は Gemini API ドキュメントでは Interactions API 版のみ、generateContent 版は Vertex（`enterprise=True`）のドキュメントにある。Gemini Developer API（API キー）で generateContent を使う完全な Python 例は見つからなかった。

### 4.1 透過画像（native alpha transparency）

- Gemini API では v1beta で利用可能と明記（`http_options={"api_version": "v1beta"}`） [S2]
- background と MIME の組み合わせ（Vertex ドキュメントの表） [S9]

| No | mimeType 指定 | AUTO（既定） | TRANSPARENT | OPAQUE |
|---|---|---|---|---|
| 1 | 未指定 | 透過があれば RGBA PNG、なければ RGB JPEG | RGBA PNG | RGB JPEG |
| 2 | image/jpeg | 白で合成した RGB JPEG | HTTP 400 | RGB JPEG |
| 3 | image/png | 透過があれば RGBA PNG、なければ RGB PNG | RGBA PNG（常に4ch） | 白で合成した RGB PNG |

generateContent の公式例（Vertex） [S9]:

```python
response = client.models.generate_content(
    model="gemini-nano-banana-3",
    contents="An isometric glazed ceramic bonsai pot, studio lighting, isolated subject.",
    config=types.GenerateContentConfig(
        response_modalities=["IMAGE"],
        thinking_config=types.ThinkingConfig(thinking_level=types.ThinkingLevel.MEDIUM),
        image_config=types.ImageConfig(
            aspect_ratio="1:1",
            image_size="2K",
            background=types.Background.TRANSPARENT,
            image_output_options=types.ImageConfigImageOutputOptions(mime_type="image/png"),
        ),
    ),
)
for part in candidates[0].content.parts:
    if part.thought or part.inline_data is None:
        continue
    Path(output_path).write_bytes(part.inline_data.data)
```

Interactions の公式例（Gemini API） [S2]:

```python
client = genai.Client(http_options={"api_version": "v1beta"})
interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input="A brass steampunk compass game icon ...",
    response_format={"type": "image", "background": "transparent",
                     "mime_type": "image/png", "aspect_ratio": "1:1", "image_size": "2K"},
)
open("compass_icon.png", "wb").write(base64.b64decode(interaction.output_image.data))
```

- プロンプト上の注意: 「checkerboard」「white background」「solid background」を書かない（否定形でも書かない）。空ピクセルには alpha 1〜5 の残りが出ることがあるので alpha < 16 を空とみなす [S2][S9]
- 透過出力は IMAGE_SAFETY / IMAGE_RECITATION によるブロック率が不透明画像より高い [S9]
- 既存の RGBA PNG を入力すると alpha を保ったまま編集できる [S2]

### 4.2 レイヤー分解（raster layer decomposition）

- 専用パラメータはなく、プロンプトで「背景と各要素に分けて」と指示する。3〜6枚のキャンバス全面サイズの PNG が返る。1枚目（Layer 0）が前景を消して埋めた背景、2枚目以降が透過 RGBA の各要素 [S2][S9]
- `background` は未指定か AUTO にする（TRANSPARENT にすると背景レイヤーまで透過になる）。MIME は image/png を指定（指定しないと Layer 0 が JPEG になる）。`thinking_level` は high 推奨。数分かかることがあり、タイムアウトは 300 秒以上 [S2][S9]
- レスポンスの形: generateContent では `candidates[0].content.parts` に画像パートが複数並ぶ（Vertex 例では `part.thought` を除外して順に処理）。Interactions では `interaction.steps` の `model_output` ステップ内に `type == "image"` のブロックが複数並ぶ [S2][S9]
- 課金はレイヤー1枚ごとに1画像（例: 2K で4レイヤーなら 1,680×4 トークン） [S7]

```python
# Interactions（Gemini API 公式例の抜粋） [S2]
interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input=[{"type": "image", "mime_type": "image/png", "data": image_b64},
           {"type": "text", "text": "Decompose this image into 4 separate full-canvas registered layers, ..."}],
    generation_config={"thinking_level": "high"},
    response_format={"type": "image", "aspect_ratio": "3:4", "mime_type": "image/png", "image_size": "2K"},
)
for step in interaction.steps:
    if step.type == "model_output":
        for block in step.content:
            if block.type == "image":
                ...  # layer_0.png, layer_1.png ... の順に保存
```

### 4.3 物体の切り抜き（object segmentation）

- `background: transparent` と対象の説明で、物体を透過 PNG で切り出す。複数物体を1回で別々の画像として返すこともできる。似た物体が並ぶ場合は「元画像」と「赤枠で印を付けた画像」の2枚を渡す方法が公式に示されている [S2]

### 4.4 レイヤー付き SVG（`task = SVG_LAYERING`）

- 編集可能な `<text>` と `<g>` を含む `image/svg+xml` と、平坦化した PNG プレビューが返る。パートの順序は `[image/svg+xml, image/png]`。SVG が返らず PNG だけになる場合もあるので、存在を確認してから読むこと [S2][S10]
- 1ターンのみ（`previous_interaction_id` によるマルチターン不可）。検索などのツール不可。既定解像度は 2K。埋め込みラスターは 2K が上限（4K/8K 指定はプレビュー PNG だけが拡大される）。タイムアウト 300 秒以上 [S2][S10]
- SVG パートに `part.as_image().show()` を呼ぶと Pillow が `UnidentifiedImageError` を出す。MIME を見てバイト列をそのまま保存すること [S10]

```python
# generateContent（Vertex 公式例の抜粋） [S10]
client = genai.Client(enterprise=True, project=project_id, location="global",
                      http_options=types.HttpOptions(timeout=300_000))
response = client.models.generate_content(
    model="gemini-nano-banana-3",
    contents="Create a layered event poster ...",
    config=types.GenerateContentConfig(
        response_modalities=["TEXT", "IMAGE"],
        image_config=types.ImageConfig(task=types.ImageTask.SVG_LAYERING, aspect_ratio="3:4", image_size="2K"),
    ),
)
for part in parts:
    if part.thought: continue
    if part.inline_data and part.inline_data.mime_type == "image/svg+xml":
        Path("layered-poster.svg").write_bytes(part.inline_data.data)
    elif part.inline_data and part.inline_data.mime_type == "image/png":
        Path("layered-poster-preview.png").write_bytes(part.inline_data.data)
```

### 4.5 直接アップスケール（`task = UPSCALE`）

- 画像のみを1〜14枚渡す。テキストを含めると 400。`aspect_ratio` を指定すると 400。`image_size` 省略時は 2K。8K へは 2K 相当以上の入力が必要（1K から直接 8K は不可）。thinking は効かず、ツールも使えない [S2]
- 課金は実際の出力解像度の階層で計算（入力1枚あたり入力 1,120 トークン） [S2]

### 4.6 マスク編集（hard mask-based editing）

- 編集対象画像に `reference_type: BASE_IMAGE`、白黒 PNG のマスクに `MASK` を付ける（generateContent では `Part.image_metadata.reference_type`）。白（>127）の部分だけが編集される。マスクは PNG 必須（JPEG は 400）、ベース画像と同寸。ベース画像は 512x512〜2K 相当 [S2][S3][S4]

### 4.7 その他

- 動画を参照にした画像生成（YouTube URL や Files API） [S2]
- 深度マップ・法線マップ・インスタンス分割を RGB 画像として出す「promptable dense visual perception」 [S2]

## 5. SDK（google-genai）

| No | 項目 | 内容 | 出典 |
|---|---|---|---|
| 1 | 最低バージョン | 3.8.0（2026-12-08）。Vertex のガイドが「`ImageConfig.background`、`ImageConfig.task`、`Part.image_metadata`、Interactions の画像フィールドには 3.8.0 以上」と明記 | [S8][S11] |
| 2 | 3.8.0 の追加 | `ImageConfig.background`、`ImageConfig.task`、`Part.image_metadata` を追加。Interactions API に画像設定・メタデータ・引用フィールドを追加 | [S11][S12] |
| 3 | 公式例に出てくる型名 | `types.Background.TRANSPARENT`、`types.ImageTask.SVG_LAYERING`、`types.ImageConfigImageOutputOptions`、`types.ThinkingLevel.MEDIUM`、`types.GenerationOutputConfig`（いずれも Vertex 例） | [S9][S10][S8] |
| 4 | 3.0.0 の破壊的変更（2026-11-06） | Gemini Developer API の既定 API バージョンが `v1beta` から `v1` へ。`HttpOptions(api_version="v1beta")` または環境変数 `GOOGLE_GENAI_API_VERSION` で戻せる。既定 HTTP クライアントが httpx から httpx2 へ | [S12] |
| 5 | 2.34.0（2026-10-29） | Python 3.10 のサポート終了 | [S12] |
| 6 | 2.0.0（2026-05-07） | 破壊的変更は Interactions のみで generateContent は影響なしと明記 | [S12] |
| 7 | 1.56.0（2025-12-16） | thinking level の minimal と medium を追加 | [S12] |

現環境の確認結果（ローカルのファイルを直接読んだもの）:

- venv: Python 3.10.9（`venv/pyvenv.cfg`）、google-genai 1.52.0（`google_genai-1.52.0.dist-info`）
- 1.52.0 の `types.ImageConfig` のフィールドは `aspect_ratio` / `image_size` / `output_mime_type` / `output_compression_quality` のみ。`output_mime_type` には「Gemini API では非対応」と書かれている。`ThinkingLevel` は `LOW` / `HIGH` のみ。`Background` / `ImageTask` 型は存在しない
- 1.52.0 の `Part.as_image()` は PIL 画像ではなく `types.Image` を返し、`Image.save()` はバイト列をそのまま書き込む（PIL で再エンコードしない）。したがって現行コードでも RGBA PNG の alpha は保たれるはず。3.8.0 で同じ挙動かは未確認
- install.sh は「Python 3.10 以上」を条件にしており、既存 venv が条件を満たせばそれを再利用する（48〜93行目）

## 6. 料金とレート制限（Gemini Developer API）

### 6.1 料金 [S3][S13]

| No | モデル | 入力（100万トークン） | 画像出力 1枚あたり | 備考 |
|---|---|---|---|---|
| 1 | gemini-nano-banana-3 | $1.50 | 1K $0.0336 / 2K $0.0504 / 4K $0.113 / 8K $0.3402 | Batch は半額。テキスト・思考出力は $7.50。無料枠なし |
| 2 | gemini-nano-banana-2.1 | $1.50 | 1K $0.0336 / 2K $0.0504 / 4K $0.113 | |
| 3 | gemini-3.1-flash-image（NB2） | $0.50 | 0.5K $0.045 / 1K $0.067 / 2K $0.101 / 4K $0.151 | |
| 4 | gemini-3.1-flash-lite-image（NB2 Lite） | $0.25 | 1K $0.0336 | テキスト・思考出力 $1.50 |
| 5 | gemini-3-pro-image（Pro） | $2.00 | 1K/2K $0.134 / 4K $0.24 | |

- 1K の画像単価は Lite と Nano Banana 3 で同額（$0.0336）。差は入力単価（$0.25 対 $1.50）と思考出力単価（$1.50 対 $7.50）、および Nano Banana 3 の既定 thinking が medium である点 [S3][S2]
- Vertex（Gemini for business）も「Nano Banana 2.1 と同額、1K で $0.034/枚」と Cloud ブログに記載 [S7]

### 6.2 レート制限 [S14]

| No | 利用ティア | RPM | TPM | RPD |
|---|---|---|---|---|
| 1 | Free | 非対応 | 非対応 | 非対応 |
| 2 | Tier 1 | 100 | 500,000 | 1,000 |
| 3 | Tier 2 | 1,000 | 1,000,000 | 15,000 |
| 4 | Tier 3 | 5,000 | 10,000,000 | 無制限 |

- Batch のキュー投入上限（Tier 1）: 2,000,000 トークン [S14]
- Batch API は対応、Flex と Priority は Gemini API では非対応（モデルページ）。Vertex では Priority PayGo に対応 [S3][S7]

## 7. 既存モデルへの影響 [S5][S6]

| No | モデル | 状態 | 推奨移行先 |
|---|---|---|---|
| 1 | gemini-nano-banana-3 | 2026-12-08 公開、停止予定なし | |
| 2 | gemini-nano-banana-2.1 | 2026-10-06 公開、停止予定なし（リリースノートで「引き続き利用可能」と明記） | |
| 3 | gemini-3.1-flash-lite-image（現 lite） | 2026-06-30 公開、停止予定なし | なし |
| 4 | gemini-3.1-flash-image（NB2） | 2026-05-28 公開。2026-10-06 に非推奨（停止日未定） | 非推奨化ページでは gemini-nano-banana-3 |
| 5 | gemini-3-pro-image（現 pro） | 2026-05-28 公開、停止予定なし | なし |
| 6 | gemini-2.5-flash-image | 2027-03-15 停止予定 | gemini-3.1-flash-lite-image |

- 「Nano Banana 2（lite でない版）」は `gemini-3.1-flash-image` として存在する。ただし非推奨。後継として `gemini-nano-banana-2.1` がある [S2][S5]
- 現行コードが使う2モデル（lite / pro）は、どちらも非推奨化されていない

## 8. 来歴情報（SynthID / C2PA）

- Nano Banana 3 で生成・編集したすべての画像に SynthID（不可視の透かし）と C2PA Content Credentials が付く（blog.google、Cloud ブログ） [S1][S7]
- Vertex のモデルページの機能一覧に「Content Credentials (C2PA): Supported」 [S7]
- Gemini API の画像生成ページは「生成画像はすべて SynthID 透かしを含む」とだけ記載し、C2PA への言及はない [S2]
- 既存モデルとの差（以前は C2PA が付かなかったのか）は確認できなかった

## 9. 公式情報どうしの矛盾・不一致

| No | 内容 | 出典 |
|---|---|---|
| C1 | 解像度: AI Studio のモデル紹介ページの比較表では Nano Banana 3 の出力解像度が「1K, 2K, 4K」（8K なし）。モデルページ・リリースノート・画像生成ガイドは 1K/2K/4K/8K。blog.google と Cloud ブログは「ネイティブは 1K と 2K、4K と 8K へはアップスケール」と書いており、`image_size="4K"/"8K"` 指定が内部で拡大処理なのかは読み取れない | [S15][S3][S5][S2][S1][S7] |
| C2 | Gemini API の generateContent リファレンスの `imageSize` は `512, 1K, 2K, 4K` のみで 8K がない。一方モデルページは「generateContent API でも 8K 対応」と書く。画像生成ガイドは 8K に v1beta が必要と書く（リファレンスが v1 版の可能性があるが未確認） | [S4][S3][S2] |
| C3 | 出力 MIME の指定方法: Vertex の例は `ImageConfig.image_output_options.mime_type`。Gemini API リファレンスの ImageConfig にはこの項目がなく、代わりに `GenerationConfig.responseFormat.image.mimeType` がある。SDK 1.52.0 の `output_mime_type` は「Gemini API では非対応」。Gemini Developer API の generateContent で PNG を強制する正しい書き方は確認できなかった | [S9][S4] |
| C4 | temperature 等: Gemini API は「非推奨（画像には効かない）」、Vertex は「指定すると HTTP 400」 | [S2][S7] |
| C5 | gemini-3.1-flash-image の移行先: 2026-10-06 のリリースノートは nano-banana-2.1、非推奨化ページの表は nano-banana-3 | [S5][S6] |
| C6 | AI Studio のモデル紹介ページの比較表は「Gemini 3.1 Flash Image（Nano Banana 2）」と比較しており、Nano Banana 2.1 が載っていない | [S15] |

## 10. 現行実装との差分（対応に必要な変更点）

対象: generate_image.py（384行）、requirements.txt。コードは書かず、箇所と理由のみ。

### 10.1 前提（環境）

| No | 箇所 | 変更内容 | 理由 |
|---|---|---|---|
| E1 | requirements.txt 1行目 `google-genai>=1.52.0` | `>=3.8.0` に上げる | `background` / `task` / `image_metadata` が 3.8.0 で追加されたため。1.52.0 には存在しない [S11][S8] |
| E2 | venv と install.sh（48〜93行目の Python 3.10 以上の判定、候補に python3.10 を含む） | Python 3.11 以上を条件にし、既存の 3.10.9 の venv を作り直す手順が必要 | SDK 2.34.0 で Python 3.10 のサポートが終了したため [S12]。install.sh は条件を満たす既存 venv を再利用するので、判定を変えないと古い venv のまま残る |
| E3 | generate_image.py 294行目 `genai.Client()` | `http_options` で `api_version="v1beta"` を明示し、タイムアウト（300 秒以上）を設定 | SDK 3.0.0 で既定が v1 になった。透過・レイヤー分解・切り抜き・アップスケール・SVG・マスク・8K はドキュメント上 v1beta で提供 [S12][S2]。4K/8K・レイヤー分解・SVG は数分かかる [S2][S10] |
| E4 | 既存の lite / pro 呼び出し | 3.x へ上げた後に既存テスト（tests/test_generate_image.py）を通すこと | 1.52.0 から 3.8.0 への間に 3.0.0 の破壊的変更（v1 既定化、httpx2 化）があり、v1 で lite / pro が使えるかは確認できていない |

### 10.2 モデル定義

| No | 箇所 | 変更内容 | 理由 |
|---|---|---|---|
| M1 | 41〜44行目 `MODEL_ALIASES` | `gemini-nano-banana-3` のエイリアスを追加 | 新モデル ID [S3] |
| M2 | 47〜50行目 `MODEL_RESOLUTIONS` | Nano Banana 3 に `1K` `2K` `4K` `8K` を登録 | 対応解像度 [S3]。ただし矛盾 C1・C2 あり |
| M3 | 53〜56行目 `MODEL_DEFAULT_RESOLUTION` | Nano Banana 3 の既定値を決めて登録 | API の既定は 1K [S3][S8] |
| M4 | 36行目 `DEFAULT_MODEL` とモデル説明文（5〜7行目、211〜212行目） | 既定モデルを変えるかの判断が必要 | 1K 画像単価は lite と同額だが、無料枠なし・入力と思考出力の単価が高い・既定 thinking が medium [S3]。決めるのはユーザ |
| M5 | 216〜220行目 `--resolution` の `choices` | `8K` を追加 | 現状は 1K/2K/4K しか受け付けない |
| M6 | 76〜87行目 `validate_resolution` | Nano Banana 3 以外で `8K` を指定した場合の拒否は、M2 の登録で既存の仕組みのまま働く | 変更不要の見込み（M2 次第） |

### 10.3 新機能の取り込み（必要な範囲はユーザ判断）

| No | 箇所 | 変更内容 | 理由 |
|---|---|---|---|
| F1 | 引数定義（196〜241行目）と 311〜317行目の `ImageConfig` | 背景指定（auto / transparent / opaque）を追加し `ImageConfig.background` に渡す。Nano Banana 3 以外では拒否する | 透過画像は Nano Banana 3 のみ [S2][S15] |
| F2 | 同上 | 透過指定時に JPEG を求めないようにする。PNG を強制する方法は矛盾 C3 のため要確認 | TRANSPARENT と image/jpeg の組み合わせは 400 [S4][S9] |
| F3 | 同上 | thinking level の指定（minimal / medium / high）を追加し `ThinkingConfig(thinking_level=...)` に渡す | Nano Banana 3 は設定可能、Pro は不可、Lite は minimal / high のみ [S2] |
| F4 | 320〜352行目の応答処理 | 最初の画像で `return` する作りをやめ、全画像パートを順番付きで保存する | レイヤー分解・複数物体の切り抜き・アップスケール（複数入力）・SVG は複数画像を返す [S2][S9][S10] |
| F5 | 同上 | `part.thought` が真のパートを除外する | 公式例はすべて除外している [S9][S10]。現行コードは除外していない |
| F6 | 59〜64行目 `MIME_TO_EXT` と 326〜329行目 | `image/svg+xml` → `.svg` を追加し、SVG は PIL を通さずバイト列のまま保存 | `as_image().show()` で Pillow がエラーになる [S10]。1.52.0 の `Image.save()` はバイト列書き込みだが、3.8.0 での挙動は未確認 |
| F7 | 297〜306行目の contents 構築 | マスク編集を入れる場合、PIL 画像を直接渡す方式から `types.Part` に `image_metadata`（BASE_IMAGE / MASK）を付ける方式に変える | マスク指定は Part 単位のメタデータ [S4][S3] |
| F8 | 同上と 311〜317行目 | アップスケールを入れる場合、プロンプトを contents に入れず、`aspect_ratio` も送らない分岐が必要 | テキスト入力や aspect_ratio 指定は 400 [S2]。現行は常にプロンプトを付け、`--aspect` の既定 16:9 を常に送る |
| F9 | SVG を入れる場合 | `ImageConfig.task = SVG_LAYERING`、既定解像度 2K、1ターン限定 | [S10] |
| F10 | 164〜183行目 `build_metadata` と 126〜161行目 `store_in_gallery` | 背景指定・thinking level・task を記録項目に加える。1回の生成で複数ファイル（レイヤー・SVG とプレビュー）が出る場合の記録方法を決める | ギャラリーは ccskill-gallery の共通仕様に従っているため（docs/gallery.md）、SVG や複数レイヤーの扱いはギャラリー側との調整が必要になる可能性がある（推測。仕様書は今回読んでいない） |
| F11 | 363〜365行目 参照画像14枚上限 | 変更不要 | Nano Banana 3 も最大14枚 [S2][S7] |

### 10.4 プロジェクト内でモデル ID を記載しているファイル（参考）

`grep` で `gemini-3-pro-image` または `flash-lite-image` を含むと確認できたファイル: README.md、README.ja.md、.claude/skills/ccskill-nanobanana/SKILL.md、SKILL.ja.md、guides/prompting-pro.md、guides/prompting-lite.md、tests/test_generate_image.py、.claude/issues/007・008・016・024.md。モデル追加時はこれらの更新も対象になる。

## 11. 調査中に起きたこと（記録）

- サンドボックス内で venv の Python から `import google.genai` すると `google.auth.credentials` が見つからず失敗し、`pip show` も `pip._vendor.pygments.token` で失敗した。サンドボックスの読み取り禁止パターン（`**/*credentials*`、`**/*token*`）に該当するファイル名のため読み込めないと判断し、venv が壊れているわけではないと考える（推定。サンドボックス外では試していない）。バージョンは dist-info のディレクトリ名と types.py を直接読んで確認した
- Gemini API 画像生成ガイドは「Interactions API」表示のページを取得した。同じページの generateContent 表示版は取得できなかった

## 12. 出典一覧

| No | URL | 内容 | 取得 |
|---|---|---|---|
| S1 | https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/ | 発表記事（2026-12-08） | 取得済み |
| S2 | https://ai.google.dev/gemini-api/docs/image-generation（→ aistudio.google.com/docs/image-generation） | 画像生成ガイド（Interactions 表示） | 取得済み |
| S3 | https://ai.google.dev/gemini-api/docs/models/gemini-nano-banana-3 | モデルページ（ID、機能、料金） | 取得済み |
| S4 | https://ai.google.dev/api/generate-content（→ aistudio.google.com/api-reference/generate-content） | generateContent リファレンス（ImageConfig、ImageMetadata） | 取得済み |
| S5 | https://ai.google.dev/gemini-api/docs/changelog | リリースノート | 取得済み |
| S6 | https://ai.google.dev/gemini-api/docs/deprecations | 非推奨化・停止予定 | 取得済み |
| S7 | https://cloud.google.com/blog/products/ai-machine-learning/announcing-nano-banana-3 と https://docs.cloud.google.com/gemini/platform/models/gemini/nano-banana-3 | Cloud の発表とモデル仕様 | 取得済み |
| S8 | https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3 | Vertex 開発ガイド（SDK 3.8.0 の記載、移行時の注意） | 取得済み |
| S9 | https://docs.cloud.google.com/gemini/platform/models/capabilities/transparent-images | 透過・レイヤー分解（generateContent 例） | 取得済み |
| S10 | https://docs.cloud.google.com/gemini/platform/models/capabilities/svg-layering | レイヤー付き SVG（generateContent 例） | 取得済み |
| S11 | https://github.com/googleapis/python-genai/releases | SDK リリース（v3.8.0） | 取得済み |
| S12 | https://raw.githubusercontent.com/googleapis/python-genai/main/CHANGELOG.md | SDK 変更履歴（3.0.0、2.34.0 ほか） | 取得済み |
| S13 | https://ai.google.dev/gemini-api/docs/pricing | 料金 | 取得済み |
| S14 | https://ai.google.dev/gemini-api/docs/rate-limits | レート制限 | 取得済み |
| S15 | https://aistudio.google.com/models/nano-banana | AI Studio のモデル紹介と比較表 | 取得済み |
| S16 | https://deepmind.google/models/nano-banana/nano-banana-3/ | DeepMind のモデルページ（SynthID の記載のみ確認） | 取得済み |
| S17 | https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3 | Cloud 開発者向けガイド（Interactions 中心、Vertex 用） | 取得済み |

取得できなかったページ: なし。ただし S2 の generateContent 表示版、Gemini Developer API（API キー）で generateContent を使う Nano Banana 3 専用の Python 例は見つからなかった。
