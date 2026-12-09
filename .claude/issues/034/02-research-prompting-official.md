# Nano Banana 3 公式プロンプト調査メモ

調査日: 2026-12-09
調査範囲: Google 公式ページのみ (blog.google / deepmind.google / cloud.google.com / docs.cloud.google.com / aistudio.google.com)
取得方法: Firecrawl の scrape で本文を実際に取得し、読んだ内容だけを記載している。取得した全文は同ディレクトリの raw/ 配下に保存してある。

## 0. 前提の確認 (ユーザ発言の一次情報による裏付け)

Nano Banana 3 は実在し、Google が公式に発表している。

| 項目 | 内容 | 出典 |
|---|---|---|
| 発表日 | 公式ページの日付は 2026-12-08 (blog.google は "Dec 08, 2026"、Cloud ブログは "December 8, 2026"、モデルカードは "Published 8 December 2026") | 下記 U1, U6, U7 |
| モデル ID | `gemini-nano-banana-3` | U4 |
| 提供経路 | Gemini アプリ、Google AI Studio、Gemini API (有料)、Gemini for business (API)、Google Flow、Antigravity など | U1 |
| 価格 (AI Studio) | 1K 画像 $0.0336 / 2K $0.0504 / 4K $0.113 / 8K $0.3402 (標準)。入力 $1.50/100万トークン | U4 |
| ベース | Gemini 3.6 Flash を適応したモデル (モデルカード) | U7 |

事実の食い違い (勝手に解決せず記録する):
- ユーザは「本日 (2026-12-09) 発表」と述べたが、公式ページの日付は 2026-12-08 である。ドキュメントの更新日は "Last updated 2026-12-09 UTC" と表示されている (U9)。日付の差の理由は確認できなかった。
- モデルカードは「テキスト入力 64K トークン、画像を含むコンテキスト最大 1M、出力は画像 4K トークン + テキスト 64K」と記載 (U7)。一方 AI Studio のモデルページは「入力 131,072 / 出力 65,536」(U4)、Vertex 系ドキュメントは「コンテキスト 131,072 / 最大出力 65,536」(U10)。どれが正しいかは確認できなかった。プロンプト作成には影響しない。
- `temperature` 等の扱い: AI Studio は「Interactions API では deprecated でテキストモデルにのみ適用」(U3)、Vertex 系は「指定すると HTTP 400」(U9, U10)。提供面ごとに記述が異なる。

## 1. 公式のプロンプトの書き方 (推奨構成・コツ・避けるべき書き方・例)

### 1.1 基本構成

公式の最新ガイド (Cloud ブログ「The ultimate Nano Banana 3 prompting guide」, 2026-12-08, U2) の基本。

- 物語として書く。式は `[Subject] + [Action] + [Location/context] + [Composition] + [Style/specs]`
  - 原文例: "A matte ceramic espresso cup with a thin gold rim, steam rising from fresh crema, resting solidly on a travertine counter in morning window light. Low angle, cup in the left third with clean space on the right for copy."
- リアルな写真は「写真家の指示書」として書く (カメラ、レンズ、フィルム、光、質感、短い avoid リスト)
  - 原文例: "Shot on a medium-format 6x7 film camera, 105mm lens, warm 400-speed color negative film, natural window light. Visible skin pores, natural fabric weave, and creases. Avoid: airbrushed skin, HDR, CGI sheen, stock-photo posing."
- 照明・表面・フィルムの手がかりだけを変えると、同じ被写体で別の雰囲気になる
- カメラ光学 (焦点距離) と画風 (媒体) は独立に制御できる。承認済みの 50mm 基準ポートレートから、24mm ローアングル広角、85mm 浅い被写界深度、リソグラフ風などへ、顔立ちと衣装を保ったまま変える
- 肯定表現を基本とし、例外を設ける: 「"no cars" ではなく "empty cobblestone street"」。否定形は「きれいな除外 ("no logos, no watermarks")」と「除去 ("remove the mug")」に限る

Google Cloud docs の「プロンプト設計の基本」(U8) も同方向。

- 具体的に書く (例: "ornate elven plate armor, etched with silver leaf patterns, with a high collar and pauldrons shaped like falcon wings")
- 文脈と意図を書く ("Create a minimalist skincare wordmark logo for frosted glass packaging" は "Create a logo." より良い)
- 短い命令形で追いかけ修正する ("Make the lighting warmer" "Shift the camera slightly lower")。プロンプト全体は書き直さない
- 奥から手前へ順に書く (背景、中景、前景)
  - 原文例: "First, create a background of a serene, misty forest at dawn. Then, in the foreground, add a moss-covered ancient stone altar. Finally, place a single, glowing sword on top of the altar."
- 肯定表現で書く ("no cars" ではなく "an empty, deserted cobblestone street at dawn")
- カメラと照明の手がかりを先頭に置く ("85mm studio portrait", "top-down flat lay", "soft window sidelight", "low-angle perspective")
- HEX コードとフォント名を指定する ("recolor the tote bag to `#1B4F9C`", "use `#C8A951` gold accents")
- TEXT と IMAGE の両方を返す設定のときは、"Generate an image of..." と明示する (テキストだけ返ることを防ぐ)

AI Studio (U3) の Best Practices も同じ (Be Hyper-Specific / Provide Context and Intent / Iterate and Refine / Use Step-by-Step Instructions / Use "Semantic Negative Prompts" / Control the Camera)。

### 1.2 NB3 の「4 つの習慣」(U2)

1. 編集は必ず「維持条項 (keep clause)」で終える
   - 原文: "Keep the architecture, lighting, rug, and camera angle unchanged. Change nothing else."
2. 対象を 1 つに絞って曖昧さをなくす。位置 ("the pendant lamp on the left")、参照番号 ("image 2")、色付きの印 ("circled in red") で指す。周囲を固定したいときはマスクを使う。マスクは 1K の下書きパスやエージェントで素早く作れる
3. ツールに専用モード (透過背景、編集可能 SVG、アップスケール) があるときはそれを有効にし、プロンプトでも補強する。文章だけに頼らない
4. 承認済みのマスターから分岐し、アップスケールは最後に行う。1K〜2K で下書きし、最も鮮明なマスターから 1〜2 回の分岐で派生させる。長い連鎖は避ける

### 1.3 公式プロンプトテンプレート (AI Studio, U3)

テンプレートは原文のまま引用する。

写実的な場面:
```
A photorealistic [type of shot] of a [subject description] in a [setting
description]. [Description of the light]. Shot from a [camera angle]
with a [lens type].
```
イラスト・ステッカー:
```
A [style] of a [subject, with details about accessories or actions]
doing [activity]. The design features [visual qualities, e.g., bold outlines,
cel-shading, etc.] and [color/background preference].
```
文字入り:
```
Create a [image type] for [brand/concept] with the text "[text to render]"
in a [font style]. The design should be [style description], with a
[color scheme].
```
商品写真:
```
A high-resolution, studio-lit product photograph of a [product description]
on a [background surface/description]. The lighting is a [lighting setup,
e.g., three-point softbox setup] to [lighting purpose]. The camera angle is
a [angle type] to showcase [specific feature]. Ultra-realistic, with sharp
focus on [key detail]. [Aspect ratio].
```
余白デザイン:
```
A minimalist composition featuring a single [subject] positioned in the
[bottom-right/top-left/etc.] of the frame. The background is a vast, empty
[color] canvas, creating significant negative space. Soft, subtle lighting.
[Aspect ratio].
```
コマ漫画:
```
Make a 3 panel comic in a [style]. Put the character in a [type of scene].
```
編集 (追加・削除):
```
Using the provided image of [subject], please [add/remove/modify] [element]
to/from the scene. Ensure the change is [description of how the change should
integrate].
```
編集 (対象限定の差し替え):
```
Using the provided image, change only the [specific element] to [new
element/description]. Keep everything else in the image exactly the same,
preserving the original style, lighting, and composition.
```
画風変換:
```
Transform the provided photograph of [subject] into the artistic style of [artist/art style]. Preserve the original composition but render it with [description of stylistic elements].
```
複数画像の合成:
```
Create a new image by combining the elements from the provided images. Take
the [element from image 1] and place it with/on the [element from image 2].
The final image should be a [description of the final scene].
```
細部の保持:
```
Using the provided images, place [element from image 2] onto [element from
image 1]. Ensure that the features of [element from image 1] remain
completely unchanged. The added element should [description of how the
element should integrate].
```
ラフ画から仕上げ:
```
Turn this rough [medium] sketch of a [subject] into a [style description]
photo. Keep the [specific features] from the sketch but add [new details/materials].
```
360 度ビュー:
```
A studio portrait of [person] against [background], [looking forward/in profile looking right/etc.]
```

注意: AI Studio のこの「Prompting guide and strategies」節は NB3 向けに更新されたか不明な記述を含む。例: 「正確な文字は Gemini 3 Pro Image を使う」「コマ漫画は Gemini 3 Pro と 3.1 Flash Image で良く動く」(U3)。NB3 を名指しした推奨ではなく、節が更新されていない可能性がある。同ページの他の節 (透過・レイヤー等) は NB3 専用に書かれている。

### 1.4 公式が示す避けるべき書き方 (NB3 向けに明記されたもの)

| 避ける | 理由・代替 | 出典 |
|---|---|---|
| キーワードの羅列 | 物語として書く (U2 の最初の項目) | U2 |
| 一般的な否定形 ("no cars") | 肯定表現にする。否定は除外と除去に限る | U2, U8 |
| 透過指定時に "checkerboard" "white background" "black background" "solid background" を書く | 市松模様や縁の色残りの原因になる。Vertex 系 docs は否定形 ("no white background") でも書くなと明記 | U3, U11 |
| 編集で維持条項を書かない | 触れていない領域が変化する。維持条項、丸囲み、マスクの順で強める | U2 |
| 1 ターンに複数の変更を入れる | 1 ターン 1 変更にする (長い編集セッション) | U2 |
| 長い連鎖編集 | 品質が徐々に落ちる。マスターから 1〜2 回で分岐し、最後にアップスケール | U2 |
| 小さな文字・長い段落・ページ長のテキスト | モデルカードの既知の制限。1K 出力では小さい文字がぼやけることが多い | U7 |
| 画像内の文字を一発で生成させる | 先に文字を会話で作ってから、その文字で画像を依頼する (文字を先に作る方法) | U3, U12 |

## 2. 新機能のプロンプト指示 (公式推奨)

「プロンプト + API 設定」を併用するのが公式の推奨 (習慣 3)。API 設定は参考として併記する。

### 2.1 透過画像・切り抜き

API 設定 (AI Studio, U3): `response_format.background` に `"auto"` (既定) / `"transparent"` / `"opaque"`。`"transparent"` は PNG のみで、JPEG と組み合わせると 400 エラー。Interactions API の場合 `v1beta` が必要と記載。generateContent API では `imageConfig.background` (U4)。

プロンプトの公式推奨 (U2):
- 式: `[Subject, sticker, or extraction target] + [Isolated on a transparent background] + [Border, margin, and edges] + [Reconstruction or alignment rule]`
- 背景を連想させる語 (床、台座) は透過と競合する。ステッカーや商品カタログ用には "no cast shadow" を付け、影は後でデザインツールで足す。すぐ使える素材が欲しいときは "soft, semi-transparent contact shadow" を明示する (NB3 の部分透過を使う)
- ステッカーには縁取りを明示する: "thick even white die-cut vinyl contour" "generous margin on all sides"
- 内側の隙間と隠れた部分を明示する: "keep space inside handles transparent" "reconstruct hidden sections ghost-mannequin style"

原文プロンプト (U2):
- 既存写真からの抽出: "Extract each apparel item from this candid street-style shot onto a transparent background, reconstructing hidden sections ghost-mannequin style with crisp edges and no cast shadow."
- ダイカットステッカー: "Die-cut matte vinyl sticker for a cloud platform: circular Swiss-grid badge in electric cobalt (#1626C7) and white with a vermilion (#FF4D00) dot, reading "99.99% UPTIME" and "GLOBAL CLOUD", surrounded by a thick even white die-cut contour. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow."

原文プロンプト (AI Studio, U3): 
- 生成: "A brass steampunk compass game icon with crisp silhouette edges, zero white outline, zero outer glow, and zero drop shadow."
- 透過 PNG の編集: "Turn the brass into weathered verdigris copper. Keep the original silhouette and transparency intact." (背景透過を保つには `"background": "transparent"`、新しい背景に置くなら `"opaque"`)
- 追加編集 (previous_interaction_id 使用): "Add subtle gold rivets around the bezel while keeping the transparent background."

原文プロンプト (開発者ガイド, U5): "A die-cut sticker of a rocket launching"

AI Studio の透過プロンプトのコツ (U3):
- "checkerboard" と書かない (市松模様を画素に描くことがある)
- "white background" "black background" "solid background" を避ける。被写体だけを書くか、設定で透過を指定したうえで "isolated on a transparent background" と書く
- ガラス・煙・柔らかい影は素材と alpha の挙動の両方を書く。原文例: "a crystal goblet, semi-transparent in the alpha channel"。alpha は屈折ではなく被覆を保持するので、照明が合う背景に合成する
- 空白部分に alpha 1〜5 の微小画素が残る。外接矩形やスプライト切り出しでは `alpha < 16` を空とみなす
- RGBA モードでも alpha が全面 255 の不透明 PNG があり得る。alpha の最小値・最大値を確認する

Vertex 系 docs の追加 (U11):
- `TRANSPARENT` は "isolated subject" や "studio product cutout" のように被写体だけを書く
- 制限: 透過背景の画像は安全性・著作物判定でブロックされる率が高い。透明ガラス・煙・水しぶきは色にじみや不均一な不透明度が出るため、物理的に正確なリライトや画素単位の分割マップに使わない

物体の切り出し (AI Studio, U3) の原文:
- 単体: "Segment and extract only the red espresso machine onto a transparent background. Keep the object at its original canvas position, scale, lighting, and edge detail. Remove all other objects, shadows on the counter, and background."
- 画面中央に単体で置く場合の置換文: "Center the isolated object on the canvas with even transparent margins and preserve all fine details."
- 複数 (1 回で): "Extract 3 separate full-canvas transparent cutouts from this image, returning one image per object in order: (1) the mustard velvet armchair, (2) the ceramic floor lamp on the right, and (3) the potted monstera plant. Keep each object at its original position and scale on a transparent background."
- 似た物が並ぶ場面: 元画像 (Image 1) と赤枠を描いた複製 (Image 2) を送る。"Image 1 is the clean original photo. Image 2 has a red box around one specific bottle. Extract ONLY the bottle indicated by the red box from Image 1 onto a transparent background, keeping its original canvas position, scale, and glass highlights. Do not include the red box or any neighboring objects."

### 2.2 レイヤー分解 (ラスター)

API 設定: プロンプトだけで動作し、追加パラメータは不要 (U5, U11)。ただし次の設定が推奨される。
- `background` は未設定または `"auto"`。`"transparent"` にすると Layer 0 (背景) まで透過になる (U3, U11)
- 出力 MIME は `image/png`
- `thinking_level` は `high`、サイズは 2K (整列の精度向上)。単純な 3 層の場面は `medium` でも可 (U3)
- 複数層は数分かかる。クライアントのタイムアウトは 300 秒以上
- 出力は 3〜6 枚の全画面 PNG。Layer 0 が背景 (前景を除いて補完)、Layer 1〜N が前景 (U3)

プロンプトの公式推奨:
- 式 (U2): `[Decompose this image] + [Clean inpainted background] + [Named object or depth layers] + [Rebuild hidden parts] + [Preserve positions]`
- 分けたい物や奥行き面をすべて名指しする。名指ししない物は背景に残る。小物は 1 層にまとめてよい (U2)
- 隠れた部分の復元を明示的に頼む (U2)
- 整列には high thinking を使う。medium 以下では拡大・中央寄せされた切り抜きが返ることがある (U2)
- 元画像の `aspect_ratio` を一致させる。再中央化・拡大・切り抜きをしないと明記する (U3)
- 名指しの列挙は「"split into layers" と頼むよりきれいに分かれる」(U3)。順序は下から上 (U11)
- 背景のうち触っていない画素もずれることがある。バイト単位で保持したい場合は元画像を残し、前景の膨張マスクの内側だけ Layer 0 を合成する (U3)
- 編集可能な文字が必要なら、前景層から文字を除くよう頼み、層の間に HTML またはベクター文字を置く (U3)。ラスター分解は編集可能なベクターではない
- 影は前景層に割り当てる (U8)

原文プロンプト (U2, 広告の分解):
"Decompose this 16:9 poster into 4 aligned layers on the original canvas: Layer 1 clean inpainted warm plaster wall with the diagonal window shadow; Layer 2 transparent PNG of ONLY the giant bold "MOTION" headline with the hidden middle letters "O", "T", and "I" fully restored behind the shoe; Layer 3 transparent PNG of ONLY the floating sculptural running shoe; Layer 4 transparent PNG of the corner metadata text. Keep every layer at its exact original position and size."

原文プロンプト (U2, 視差用):
"Decompose this 16:9 adventure-game key art into 4 aligned depth layers for 2.5D parallax: Layer 1 clean inpainted golden sky, mountains, and valley with the bridge, traveler, and pine trees removed; Layer 2 transparent PNG of ONLY the ancient sandstone viaduct with the hidden stone arch behind the traveler reconstructed; Layer 3 transparent PNG of ONLY the traveler in the orange cloak and mossy cliff ledge; Layer 4 transparent PNG of ONLY the right-edge foreground pine tree and ferns. Keep exact original positions and scale."

原文プロンプト (U3, ポスター):
"Decompose this image into 4 separate full-canvas registered layers, keeping every element at its EXACT original pixel coordinates and scale (do not re-center, enlarge, or crop any layer): (1) the clean, fully inpainted background with all foreground subjects and text removed, (2) the vermilion torii gate isolated at its exact original position and size on a transparent background, (3) the calico cat and stone lantern isolated at their exact original position and size on a transparent background, and (4) the 'KYOTO' title lettering isolated at its exact original position and size on a transparent background."

原文プロンプト (U3, 商品):
"Decompose this studio photo into 3 separate full-canvas registered layers, keeping every element at its exact original pixel coordinates and scale (do not re-center, enlarge, or crop any layer): (1) the clean, fully inpainted studio tabletop and backdrop with the mug and eucalyptus removed, (2) the ceramic coffee mug with its soft contact shadow isolated on a transparent background, and (3) the foreground eucalyptus sprig prop isolated on a transparent background."

原文プロンプト (U5, 最小例): "Decompose the layers in this image."

原文プロンプト (U11, コンソール例): "Decompose this scene into separate raster layers in back-to-front order: first return one opaque inpainted background plate with the foreground subjects removed, then return each foreground subject as its own separate image with a transparent background, preserving canvas alignment."

背景だけ差し替える原文 (U3): "Replace the studio tabletop and backdrop with a warm sunlit travertine marble counter and soft morning window light. Keep the camera angle and tabletop horizon line identical."

### 2.3 編集可能なレイヤー付き SVG

API 設定: `generation_config.image_config.task = "svg_layering"` (Interactions API) または `imageConfig.task = "SVG_LAYERING"` (generateContent)。ブログも「API または Google Flow で SVG 出力を依頼する」と説明 (U1)。

制約 (U3, U9, U11):
- 単発のみ。`previous_interaction_id` による複数ターンは不可
- ツール (Google 検索、画像検索、コード実行)、バイナリマスク、`task: UPSCALE` とは併用不可
- 既定は 2K。SVG 内のラスター層は最大 2K。4K/8K を指定してもフラットなプレビュー PNG だけが拡大される (ベクター文字と図形は任意サイズ)
- 応答は `[image/svg+xml, image/png]` の順。SVG が返らない場合があるので有無を確認する
- 数分かかる。タイムアウトは 300 秒以上
- I2SVG の入力は PNG / JPEG / WebP

プロンプトの公式推奨:
- 式 (U2): `[Layered design + format] + [Each quoted text string + role] + [Font style and HEX colors] + [Clean imagery]`
- "layered" と "editable text" をプロンプトに書く。コピーの塊ごとに引用符で囲み、役割 (見出し、数値、CTA) を付ける (U2)
- 標準または Web で使えるフォント名を書く。独自フォントは最も近い見た目に置換される。画像から SVG への変換は「構造の再構築」であり、画素のトレースではない (U2)
- 分離しやすい層を明示的に頼む: 補完済みの背景、動かせる物体の層、ライブテキスト (U11)
- 見出し・小見出し・ラベル・日付バッジをすべて逐語で引用する (U11)
- フォントは Google Fonts にあるものを使う (U11)
- 写真的な照明・複雑な合成・複数ターンの追加編集が重要な場面では、ライブ SVG 文字よりラスターのレイヤー分解を検討する (U11)

原文プロンプト (U2): 
- 新規: "Turn this editorial portrait wearing over-ear headphones into a layered 16:9 campaign ad with editable vector text layers. Left side in warm white (#FAF5EE) Google Sans Display: "In your own world."; smaller subline beneath: "Noise-canceling headphones". Keep the subject, burgundy knit polo, armchair, lamp, vinyl shelves, and warm wood lighting untouched. No other text."
- 変換: "Rebuild this slide as a layered SVG with live editable text layers for the headline, stat, and labels, keeping the sourdough photograph on its own layer."

原文プロンプト (U5, 開発者ガイド): "Generate a winter issue cover for VIBE magazine based on the style guide. The cover should feature a sketch illustration of a person wearing a winter coat. Aside from the VIBE title, include only these two subtitles with no other text: WARMTH MEETS WILD: Winter's New Palette and BOLD & BEAUTIFUL: The Return of Statement Patterns."

原文プロンプト (U3): "A minimalist mid-century modern poster for a jazz festival in Paris, bold geometric saxophone silhouette, warm terracotta, navy, and cream palette, clean title 'PARIS JAZZ 2026'."

原文プロンプト (U11, 変換): "Convert this poster into an editable layered SVG with an inpainted background, movable foreground object layers, and live editable text."

### 2.4 部分編集 (プロンプト、スケッチ、マスク)

公式の方針 (U2): 「最も軽い制御を選ぶ」。色・素材・仕上げの変更はプロンプト、位置の指示はスケッチ、商品・顔・レイアウトを固定したい場合はマスク。Vertex 系 docs (U8) も「まずソフトマスク (プロンプトや描き込み) で大半の局所編集を行い、細かい境界が必要なときにバイナリマスク」と案内。

式と原文 (U2):
- プロンプト編集: `[Change] + [Target] + [Material/color details] + [Keep clause]`
  - "Reupholster the cobalt sofa in this Milanese design gallery in warm terracotta bouclé (#C86D49) and swap the green marble plinth for honed travertine. Keep the amber Murano glass lamp, glass vessels, terrazzo floor, daylight, and camera angle identical."
- スケッチ注釈: `[Annotated image] + [Meaning of each colored mark] + [Remove all marks] + [Keep clause]`
  - "Move the cognac leather tubular-chrome lounge chair inside the dashed blue circle across to the sunlit window where the blue arrow points, angled inward toward the coffee table. Replace the wooden cube circled in red with an arched brushed-chrome floor lamp. Remove all drawn marks and match the room's daylight and shadows."
- マスク編集: `[Base image] + [Same-size mask] + [Product reference] + [What fills the masked area] + [Keep clause]`
  - "Replace only the masked jeans with the pleated black wool midi skirt from image 2. Keep the leather trench coat, pose, and concrete steps locked."

コツ (U2, U8):
- 古い物体に加え、その影と反射も、少し余白を付けてマスクする (切れ端や影が残らない)
- マスク編集のベース画像は 2K 以下。必要なら後でアップスケール
- 手早く良いマスクを作るには、1K の minimal thinking で白黒シルエットや透過抽出を作り、反転して使う
- 境界付近は自然な馴染みのため調整されることがある。二次的に変えたい箇所もマスクに含める (U5)
- ソフトマスクの原文 (U8, Vertex docs): "Replace the object circled in red with a sculpted brass floor lamp, remove the red circle completely, and blend soft warm floor shadows naturally."
- バイナリマスクの原文 (U5): "Add vertical royal blue leather stripes with a narrower emerald green stripe centered inside each."、(U3): "Replace the cracked blue mug inside the masked area with a matte terracotta ceramic mug with a carved leaf pattern, matching the soft workshop lighting."
- バイナリマスクの条件 (U3, U5, U9): 白が編集領域、黒が保持。可逆圧縮 PNG で、ベース画像と画素寸法が同一。ベース画像は不透明。1 ターンにマスクとベース画像は各 1 枚まで。ベース画像は 512x512 〜 2K

クイックフィックス (U2):
- 触っていない領域が変わる: 維持条項を足す。まだ変わるなら丸で囲むかマスクを使う
- 影や古い物体の残り: マスクを輪郭・影・反射の外側まで少し広げる
- 切り抜きやレイヤーの位置ずれ: 元のアスペクト比を変えず、"keep exact original position and size" と書き、レイヤーは high thinking にする
- 人物がプラスチックに見える、背景に貼り付いて見える: 具体的な肌の質感 ("fine lines, pores, natural freckles, prominent film texture") を書き、ターンごとにポーズと頭の角度を変え、光が肌・髪・目にどう当たるかを書く
- 幻の光源や不要なロゴ: 光源をすべて名指しし ("lit only by the amber lamp; no ceiling lights")、"no logos, no extra text" を足し、描かせたくない物は削る
- 長い連鎖で品質が柔らかくなる: マスターから 1〜2 回で分岐し、最後にアップスケール

### 2.5 色・フォント・ブランド

- HEX コードで色を指定する。ブログ: 「HEX コードで再着色、フォント名で文字を再スタイル」(U1)
- 参照フォントの一致 (原文, U2): "Re-set only the headline words "NEXT" and "RISE" in image 1 to match the heavy slab-serif specimen in image 2, keeping height, color, milestones, and lighting identical."
- 包装への巻き付け (原文, U2):
  - Step 1: "Wrap the label from image 2 around the blank aluminum can in image 1 in satin #E2F13B ink with cobalt #1626C7 text, leaving the silver lid exposed and bending the wavy lettering under the water droplets."
  - Step 2: "Branch Tart Cherry (#E62429), Matcha Mint (#25B567), and a finished, popped-tab Wild Berry (#8C52FF) can be heavily squeezed sideways so every letter creases across the crushed metal."
- コツ (U2): 均一に照らした空の商品写真と平らなラベル図案から始め、円筒状・しわのある遠近、インクの仕上げ、金属の縁、結露の粒を書く
- 複数参照画像で画風を統一する (U1)。参照画像は役割別に番号を付け、コピーしてはいけない要素も書く (U2)

### 2.6 アップスケール・解像度

- 方針 (U2): 1K〜2K で承認してから 4K/8K へ。アップスケールは生成的な編集を行わないので細部が保たれる。プロンプトは不要
- API (U3, U9): `generation_config.image_config.task = "upscale"`、`image_size` は `2K` / `4K` / `8K`。入力は画像のみ (テキストを付けると 400)。`aspect_ratio` を指定すると 400。8K は 2K 級以上の入力が必要で、1K 画像は先に 2K にする。ツールは不可。タイムアウトは 300 秒以上
- 生成時の `image_size`: 既定 1K。密な文字や細かい質感には 2K を推奨 (U5, U8, U10)。小文字 "1k" は拒否される (U3)
- 8K は v1beta が必要 (U3)

### 2.7 グラウンディング・動画・PDF

- 検索: 式 `[Source] + [What to pull] + [Visual format]` (U2)。
  - "Search for typical fermentation, roasting, conching, and tempering times and temperatures for single-origin dark chocolate, then design a 16:9 five-stage process slide titled "BEAN TO BAR" with rounded photo cards and verified timings and temperatures beneath each stage."
  - "Summarize the three Q3 growth drivers from this PDF into a clean 16:9 executive slide in #1A73E8 and #1F1F1F."
  - 日付・数値・出典は公開前に必ず確認する (U2)
- Web 検索と画像検索の 2 種 (U5): `web_search` は時事・事実、`image_search` は特定の実在物の見た目の忠実度 (U5)
- 動画から画像 (U5): "Generate a graphic of all the search queries in this video. Use a light blue and white color theme."
- 複数参照画像の原文 (U5): "Generate an image of a woman wearing white pants, a navy blue shirt, a cropped trench coat, and black boots. She's carrying a black bag. The outline of the woman is cropped against a piece of cardstock with a giant paperclip attached at the top."
- 複数参照の役割を明示する (U8): "Place the ceramic vase from image 1 onto the wooden table from image 2" のように 1 始まりの番号で。表示名や、各画像の直前に置くラベルでも可

### 2.8 思考レベル

(U3, U8, U10)

| レベル | 用途 (公式の文言) |
|---|---|
| `minimal` | 高速な下書き、単純な編集、背景を固く保つ編集 |
| `medium` (既定) | 通常の生成、日常的な編集、複数ターンの編集 |
| `high` | 密な多言語の文字組み、複数物体のレイアウト、整列したレイヤー分解、複数物体のセグメンテーション |

高い思考レベルは待ち時間と思考トークンを増やす。"thinking process" は Gemini 3 世代の画像モデルでは無効化できない (U3)。`max_output_tokens` は画像モデルでは使わない (U3)。

### 2.9 その他の新機能 (簡記)

- プロンプトで制御する密な視覚認識 (U3): インスタンス分割、単眼メトリック深度、カメラ空間の 3D 法線を、RGB マップとして出力。原文例: "Segment each corn kernel in a distinct solid color, the other pixels will be solid black. No gradients, no borders, just solid colors." (high thinking、PNG 出力)。詳細テンプレートは別ページ (https://aistudio.google.com/learn/visual-perception-with-nano-banana-3) と案内されているが、このページは取得していない
- 公式サンプルの一部 (DeepMind の NB3 ページ, U6) は、"Follow this exact spatial layout: ..." と書き、x=18-50%, y=10-86% のように画面の百分率座標で配置を指定する長いプロンプトを使っている。公式の推奨として明記された文章ではなく、作例のプロンプトである

## 3. 文字描画・参照画像・一貫性・複数ターン

### 3.1 文字の描画 (多言語、日本語)

公式に確認できた内容 (日本語に特化した公式ガイドは確認できなかった):

- 対応言語: 「Gemini 3 Pro Image 以降 (NB3 を含む) で最良の性能が出る言語」に ja-JP が含まれる。一覧は ar-EG, de-DE, EN, es-MX, fr-FR, hi-IN, id-ID, it-IT, ja-JP, ko-KR, pt-BR, ru-RU, uk-UA, vi-VN, zh-CN (U12。AI Studio 側 U3 は "ua-UA" と表記しており綴りが異なる)
- 引用符で囲む。フォントは種類を言葉で、または名前で指定する (U2 の前版 U13、U3 のテンプレート)。DeepMind の旧ガイド (U14): 'Enclose your desired words in quotes (e.g., "Happy Birthday"). And describe the typography style, like a "bold sans-serif font" or "neon cursive signage".'
- ローカライズ: "Write in one language, then specify the target language and regional cultural cues in your prompt. If you need specific foreign phrasing, provide the exact translated text in quote marks to guide the rendering." (U14)
- NB3 のローカライズ原文 (U2): "Localize all English text on this Swiss-grid cloud platform slide into Spanish ("PLATAFORMA CLOUD · 2026", "LANZA MÁS RÁPIDO. CERO CAÍDAS.", "12 ms red global · SLA 99.99%", and the tiny printed "RED GLOBAL" label on the white anodized aluminum telemetry dial). Keep the drafting grid, vermilion rotary knob, and studio shadow identical."
  - 商品用語の翻訳は引用符で与える。曲面の包装のコピーをローカライズするときは high thinking を使う (U2)
- 既存画像内の文字の翻訳 (U3): "Update this infographic to be in Spanish. Do not change any other elements of the image."
- 文字を先に作る: "When generating text for an image, Gemini works best if you first generate the text and then ask for an image with the text." (U3, U12)
- 高密度の文字: 2K を使う (U5, U8, U10)。`high` thinking は「密な多言語の文字組み」に推奨 (U8)
- 平らな展開図 (dieline) は短い文字列を 1 面ずつ引用符で指定する。指定しないとダミー文が入る (U2)
- 既知の制限 (モデルカード, U7): 小さい文字 (1K 出力でぼやけることが多い)、長い段落・ページ長の文章で品質が低い。左右など空間位置の取り違えが時々ある
- パートナーコメント (U15, invideo): 「長く密なコピーでも綴りが正しい」。これは顧客の声であり、公式の保証ではない
- 旧ガイドの記述: 「多言語テキストは文法の誤りや文化的ニュアンスの不足が起こりうる」(U16, Pro 向けブログ)。NB3 のモデルカードには同じ文言はなく、用途として "localized text rendering across several languages" が挙げられている (U7)

### 3.2 参照画像を使った編集

- NB3 は最大 14 枚の参照画像。内訳は「高忠実度の物体 最大 10 + キャラクター最大 4」(U3 の表)。Pro は「物体 6 + キャラクター 5 + 画風参照 3」(同表)
- 参照画像ごとに役割を 1 始まりの番号で束縛する (U8)。役割ごとに分け (人物、配色、小物、場所)、不要な背景や照明の混入を避けるため「何をコピーしないか」も書く (U2)
- Pro 向けブログ (U16): "Use Image A for the character's pose, Image B for the art style, and Image C for the background environment."
- 細部 (顔・ロゴ) を守る原文テンプレート (U3): "Using the provided images, place [element from image 2] onto [element from image 1]. Ensure that the features of [element from image 1] remain completely unchanged. The added element should [description of how the element should integrate]."
- 入力: テキスト、複数画像 (PNG, JPEG, WEBP, HEIC, HEIF)、動画 (MP4 / YouTube)、PDF (U2)。Pro は動画入力なし (U10 の表)

### 3.3 キャラクター・商品の一貫性

- DeepMind の旧ガイド (U14): "Upload clear reference images, and assign a distinct name to each character or object in your prompt. That way, the model can follow along and maintain their look as you build out your scenes."
- AI Studio (U3): 360 度ビューは「角度を変えて繰り返し依頼し、後続のプロンプトに前に生成した画像を含める。複雑なポーズはポーズの参照画像を含める」
- NB3 の説明 (U1, U2): 顔、商品、部屋の幾何を長い編集セッションでも保つ。モデルカードの制限 (U7): 入力画像と生成画像の間で人物の一貫性が常に完全とは限らない
- 注意: AI Studio は「NB3 のキャラクター参照は最大 4 人、物体 10 個」と書く一方、Pro 向けの旧ガイドは「14 枚 (高忠実度 6 枚)」と書く。上の表の通り世代で異なる

### 3.4 複数ターンの編集

公式の推奨 (U2, U3, U8, U10):
- 1 ターン 1 変更。各ターンを維持条項で終える
  - 原文 (U2): "Keep the exact camera angle, window frames, walls, and all previously placed fixtures identical. Change nothing else."
  - 原文 (U5): 1 ターン目はロゴの生成、2 ターン目は "Change the tree to an umbrella." (`previous_interaction_id` を指定)
- 状態の持ち方:
  - AI Studio / Interactions API: `previous_interaction_id` を渡す (U3)。サーバ側で会話が保持される (U17)
  - Vertex 系 (generateContent): 前ターンの応答パーツと暗号化された `thoughtSignature` を毎ターン返す。デコード済み画像を再アップロードするより、署名を返すほうが推論コンテキストと視覚的な一貫性が保たれ、直前の画像を直接アップスケールできる (U8, U9)
- モデルを変えない: `gemini-nano-banana-3` の履歴は旧モデルと互換性がない。モデルを替えるときは、描画済みの画像を渡して新しいターンを始める (U9, U10)
- 小さなその場の編集では `aspectRatio` と `imageSize` を未設定にして元の枠と解像度を保つ。大きな場面変更では `aspectRatio` を明示する (U8, U9, U10)
- 長い連鎖: 1K の下書きで反復し、最終ターンでアップスケール。または Cloud Storage へ出力。または Interactions API を使う (U8)。全画像履歴をインラインで 2K 以上のまま 4〜5 ターン送ると、リクエストの上限に近づく (U17 の edit docs)
- 長い編集セッションでも品質が落ちにくいと NB3 は説明されている (U2)。ただし複数ターンの連鎖は、公式ガイド自身が「マスターから 1〜2 回で分岐」を推奨している
- 公式の注意: 個数の指定は守られないことがある ("The model won't always follow the exact number of image outputs that the user explicitly asks for.", U3)

## 4. 旧モデル (Pro / 2 Lite) 向け公式ガイドとの比較

比較に使った旧ガイド:
- Pro: blog.google「7 tips to get the most out of Nano Banana Pro」(2025-11-20, U16)。取得して確認した。既存の prompting-pro.md の Quick Reference と内容が一致する (Subject / Composition / Action / Location / Style / Editing Instructions と、構図・カメラ・文字統合)
- NB2 と Pro: Cloud ブログ「The ultimate Nano Banana prompting guide」旧版 (2026-03-05, U13)。NB3 版の冒頭が「Our earlier guide ... for Nano Banana 2 and Nano Banana Pro」と案内している。旧版は URL に -2026 を付けて残っている
- Lite: DeepMind「How to create effective image prompts with Gemini Image」(U14)。取得して確認した。既存の prompting-lite.md の 5 要素・5 つの編集戦略・文字/ローカライズ/縦横比/一貫性と一致する

### 4.1 変わった点の一覧

| 観点 | 旧 (Pro / NB2 向け) | NB3 | 出典 |
|---|---|---|---|
| 基本の式 | [Subject] + [Action] + [Location/context] + [Composition] + [Style] | 末尾が [Style/specs] に変わっただけ。ほかに「写真家の指示書」「avoid リスト」を追加 | U13, U2 |
| 否定形 | 肯定表現で書く (例: "empty street" instead of "no cars") | 肯定表現を基本としつつ、除外 ("no logos, no watermarks") と除去 ("remove the mug") は否定形を許容 | U13, U2 |
| 編集の書き方 | 「何を保つかを明示する」「強い動詞で始める」 | 維持条項を毎回の末尾に置く、対象を 1 つに絞る、マスターから分岐する、アップスケールは最後 (4 つの習慣) | U13, U2 |
| 動詞で始める | 「プロンプトは主要な操作を示す強い動詞で始める」と明記 | NB3 ガイドには同趣旨の文言は確認できなかった (廃止されたかは不明) | U13, U2 |
| 文字 | 引用符、フォント指定、先に文字を作る | 同じ。加えて HEX、フォント名、参照フォント、曲面包装、SVG の編集可能テキスト | U13, U2 |
| 日本語など多言語 | Pro: 文法の誤りや文化的ニュアンス不足がありうる (注意書き) | NB3 のモデルカードは「複数言語のローカライズ」を用途に記載。小さな文字と長文の弱点は明記。日本語固有の記述は確認できなかった | U16, U7 |
| 透過背景 | 公式ガイドに記述なし (AI Studio は「NB3 のみ」) | プロンプトと設定の併用で RGBA PNG | U3, U2 |
| レイヤー | なし | プロンプトでラスター層に分解 (3〜6 枚)、SVG は `task` 指定 | U3, U9 |
| 部分編集 | セマンティックマスク (文章で対象を指す) | 文章、描き込み (丸・矢印・ボックス)、バイナリマスク (API) の 3 段階 | U13, U2, U10 |
| 解像度 | Pro は 1K/2K/4K、2 Lite は 1K のみ | 生成は 1K/2K (密な文字は 2K 推奨)、4K/8K は生成指定またはアップスケール (専用タスク) | U13, U1, U3, U4 |
| 思考 | Pro は高思考が既定で変更不可 (Vertex 系 docs の表: HIGH のみ) | `minimal` / `medium` (既定) / `high` を指定可能 | U10 |
| 参照画像 | Pro: 14 枚 (物体 6 + キャラクター 5 + 画風 3) | 14 枚 (物体 10 + キャラクター 4)。画風参照枠の記載はない | U3 |
| 2 Lite の位置付け | 速度・低コスト。AI Studio は「複数参照入力と連続した複数ターン編集には最適化されていない」と記載 | NB3 の 1K 価格は $0.0336 で、2 Lite の 1K 価格 $0.0336 と同額 | U3, U18, U4 |
| 入力 | Pro: テキスト、画像 | テキスト、画像、動画、PDF | U10, U12 |
| 出所の証明 | SynthID | SynthID に加え C2PA Content Credentials | U1, U3 |

### 4.2 公式文書どうしの食い違い (確認できなかった点)

- 2 Lite の複数ターン編集: AI Studio の画像生成ページは「複数参照入力と連続した複数ターン編集には最適化されていない」(U3)。2 Lite のモデルページは「高速な複数ターンのローカル編集」を主要機能に挙げている (U18)。どちらが実態に近いかは確認できなかった。
- 高解像度の「ネイティブ」: ブログは「ネイティブ 1K/2K、4K/8K へアップスケール」(U1, U5)。AI Studio の画像生成ページは 8K 出力を生成パラメータとして説明し、1K〜8K のトークン表を載せている (U3)。生成時に 4K/8K を直接指定した場合の品質上の位置付けは確認できなかった。
- AI Studio の「Prompting guide and strategies」節の推奨モデル (Pro を勧める記述) が NB3 登場後に更新されたかは確認できなかった (U3)。

## 5. 既存ガイドとの差分 (項目と根拠のみ)

記号: S = SKILL.md、P = guides/prompting-pro.md、L = guides/prompting-lite.md、N = 新規 (NB3 用ガイド)。根拠は上の U 番号と、既存ファイルの該当箇所。

### 5.1 SKILL.md への追記・修正候補

| ID | 項目 | 根拠 |
|---|---|---|
| S-1 | description と Overview に NB3 を追加する (現状は「2 モデル: lite と pro」のみ) | U3 のモデル一覧 (NB3 / 2.1 / 2 Lite / 2 / Pro / 初代)。SKILL.md 6 行目 |
| S-2 | Model Selection 表に NB3 の列を追加: ID `gemini-nano-banana-3`、1K $0.0336 / 2K $0.0504 / 4K $0.113 / 8K $0.3402、1K・2K ネイティブ、思考レベル、用途 | U4。SKILL.md 51〜57 行目 |
| S-3 | 表中の Pro 価格 (約 $0.134 / $0.24) と 2 Lite 価格は、今回の調査で Pro を取得していないため未検証。2 Lite の 1K 価格 $0.0336 は一致を確認 | U18。SKILL.md 54 行目 |
| S-4 | 「既定は lite、次の場合に pro」の判断基準を再検討する。NB3 は 1K が 2 Lite と同額で、透過・レイヤー・マスク・8K・密な文字 (2K) を持つ。AI Studio は NB2 について「新規は NB3 を使う」と明記。既定の変更はユーザの判断事項 | U3, U4 |
| S-5 | Sister skill 比較表の「透過背景 = nanobanana」を限定する。AI Studio は透過を「NB3 のみ」と明記しており、lite/pro には当てはまらない | U3。SKILL.md 134 行目 |
| S-6 | 同表の「マスクによる参照画像忠実度 = gptimage」: NB3 はバイナリマスク編集に対応 (API)。CLI が対応するかは別途確認が要る | U3, U9。SKILL.md 135 行目 |
| S-7 | 共通原則 (Universal principles) に NB3 向けの 4 項目を追記: 維持条項、肯定表現の例外、1 ターン 1 変更、マスターから分岐しアップスケールは最後 | U2。SKILL.md 96〜100 行目 |
| S-8 | `--resolution` に 8K を追記 (NB3 のみ)。8K は v1beta、タイムアウト 300 秒以上、大きい出力は Cloud Storage か stream が推奨 | U3, U9。SKILL.md 44 行目。現行 CLI は `choices=["1K","2K","4K"]` (generate_image.py 219 行目、読んで確認) |
| S-9 | `--aspect` に NB3 の追加比率 1:4 / 4:1 / 1:8 / 8:1 を追記 | U3。SKILL.md 45 行目 |
| S-10 | `--reference` の「最大 14 枚」に、NB3 は物体 10 + キャラクター 4 の内訳があることを追記。2 Lite は複数参照に最適化されていない旨 (U3) も注記 | U3。SKILL.md 47 行目 |
| S-11 | Notes に C2PA Content Credentials を追記 (現状 SynthID のみ) | U1, U3。SKILL.md 140 行目 |
| S-12 | Prompting Guides 節に NB3 用ガイドへのリンクを追加 | N-1 | 
| S-13 | CLI が公開していない NB3 機能 (背景指定、`task`、思考レベル、マスク、複数ターンの状態保持) をガイド側でどう扱うか決める (CLI 側の変更は本調査の範囲外) | generate_image.py 201〜240 行目の引数は prompt / --model / --resolution / --aspect / --output / --reference のみ。308〜317 行目は generate_content と ImageConfig(aspect_ratio, image_size) のみ |

### 5.2 prompting-pro.md への追記・修正候補

| ID | 項目 | 根拠 |
|---|---|---|
| P-1 | Quick Reference の出典 URL を更新する。現行ファイルの URL は https://blog.google/products/gemini/prompting-tips-nano-banana-pro/。取得できた現在の URL は https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/ (旧 URL が転送されるかは確認していない) | U16。prompting-pro.md 5 行目 |
| P-2 | Quick Reference に不足している 2 項目を追加できる: 「図の事実性制約 ("A scientifically accurate cross-section diagram")」と「参照入力の役割指定 ("Use Image A for the character's pose, Image B for the art style, and Image C for the background environment.")」 | U16 |
| P-3 | Comprehensive Guide の出典 (X のスレッド) は今回取得していないため、現行の引用の正確性は再検証していない | 取得不可 (X は未取得) |
| P-4 | 「Pro は Thinking モデル」の記述: Vertex 系 docs では Pro の思考レベルは HIGH のみ (既定 HIGH、思考要約を返す)。NB3 は 3 段階 (既定 MEDIUM) | U10 |
| P-5 | 参照画像の数: 現行「最大 14 枚 (高忠実度 6 枚)」は AI Studio の表 (物体 6、キャラクター 5、画風 3) と矛盾しないが、内訳の追記候補 | U3。prompting-pro.md 91 行目 |
| P-6 | Pro のガイドに NB3 との使い分けを 1 節追加する (透過・レイヤー・SVG・マスクは NB3 のみ、Pro は思考 HIGH 固定、動画入力なし) | U3, U10 |
| P-7 | Current Limitations に、Pro 向けブログの 5 項目と NB3 モデルカードの制限 (小さい文字、長文、左右の取り違え) の違いを反映するか検討 | U16, U7。prompting-pro.md 208〜213 行目 |
| P-8 | 例文の "Please generate images one at a time" 系と、公式の「個数指定は守られないことがある」(U3) の関係を確認 | U3。prompting-pro.md 114, 172 行目 |

### 5.3 prompting-lite.md への追記・修正候補

| ID | 項目 | 根拠 |
|---|---|---|
| L-1 | 出典の DeepMind ガイドの内容 (5 要素、5 つの編集戦略、文字、ローカライズ、縦横比、一貫性) は現行ファイルと一致を確認した。URL は現在 https://deepmind.google/models/nano-banana/prompt-guide/ に転送される (取得時の最終 URL) | U14 |
| L-2 | 冒頭の「Lite excels at iterative editing」は、AI Studio の「複数参照入力と連続した複数ターン編集には最適化されていない」と食い違う。2 Lite のモデルページは「高速な複数ターンのローカル編集」と書く。公式どうしが食い違うので、どちらを採るかは判断事項 | U3, U18。prompting-lite.md 6〜9 行目 |
| L-3 | Lite-Specific Notes の「1K 固定」は公式 (「2K と 4K は非対応」) と一致 | U18 |
| L-4 | Lite のガイドに、より精密な編集 (透過・レイヤー・マスク・維持条項) が必要なら NB3 を使う旨の誘導を追加できる | U3 |
| L-5 | 2 Lite は Google 検索グラウンディング非対応 (AI Studio に明記)。ガイドに記載があるか現行ファイルを確認した限り記載なし。注意書きの候補 | U3, U18。prompting-lite.md |

### 5.4 NB3 用に新しく書く内容 (N-1 の構成案)

| ID | 節 | 中身 (根拠) |
|---|---|---|
| N-1 | 位置付けと選択基準 | 価格表 (U4)、思考レベル (U3)、2K 推奨の場面 (U5, U8)、NB2.1 など非対応モデルへの言及要否 |
| N-2 | 基本式と写真家の指示書 | 1.1 (U2) |
| N-3 | 4 つの習慣 (維持条項、対象 1 つ、専用モードの併用、マスターから分岐) | 1.2 (U2) |
| N-4 | 部分編集 3 段階 (プロンプト / スケッチ / マスク) の式と原文 | 2.4 (U2, U8) |
| N-5 | 透過画像と切り抜き | 2.1 (U2, U3, U11)。禁止語 (checkerboard / white background など) |
| N-6 | レイヤー分解 | 2.2 (U2, U3, U11)。名指し、復元、位置維持、high thinking |
| N-7 | 編集可能 SVG | 2.3 (U2, U9, U11)。単発のみ、2K 上限、引用符つきコピー、Google Fonts |
| N-8 | 色・フォント・ブランド、包装への巻き付け、ローカライズ | 2.5, 3.1 (U2) |
| N-9 | 複数ターン編集 | 3.4 (U2, U8, U10) |
| N-10 | 参照画像の役割の書き方 | 3.2 (U8, U2) |
| N-11 | アップスケール、検索グラウンディング、動画・PDF | 2.6, 2.7 (U2, U3, U5) |
| N-12 | 制限とよくある失敗の直し方 (クイックフィックス) | 2.4 のクイックフィックス、モデルカードの制限 (U7, U2) |
| N-13 | 日本語の扱い | 公式には日本語専用の記述なし。ja-JP が推奨言語に含まれること (U12)、引用符・先に文字を作る・2K・high の一般則 (U2, U3, U8) のみ。日本語の描画品質はこのプロジェクトで実測してから書くのが妥当 (推測で書かない) |

## 6. 取得できなかった・確認できなかったもの

- X (Twitter) の Guillaume Vernade のスレッド (既存 prompting-pro.md の出典): 未取得
- Pro のモデルページ・価格: 未取得 (SKILL.md の Pro 価格は未検証)
- Google 公式の日本語ガイド (NB3 向け): 検索結果に日本語ブログ (https://blog.google/intl/ja-jp/company-news/technology/nano-banana-3/) の存在は確認したが、本文は取得していない。Cloud ブログの日本語版 (/blog/ja/.../ultimate-prompting-guide-for-nano-banana) の検索結果の抜粋は旧版 (NB2/Pro 向けの式) の内容であり、NB3 版の日本語訳ではないように見える (抜粋のみで判断、全文は未取得)
- 次のページは本文を取得していない: mask-edit-images、upscale-images、thought-signatures、interactions の docs、visual-perception の learn ページ、GoogleCloudPlatform/generative-ai の NB3 ノートブック、google-gemini/cookbook の NB3 関連ノートブック (検索結果に Get_Started_Nano_Banana.ipynb は出たが内容は未取得)
- AI Studio の「Prompting guide」節のうち、各例の Prompt タブ (具体的な文面) は取得結果にテンプレートしか含まれておらず、具体的なプロンプトは取得できなかった
- 日本語の描画品質を示す公式の評価値: モデルカードの "i18n Text Rendering" は評価対象として挙がるが、言語別の数値は確認できなかった (総合の Text Rendering は NB3 0.716、NB2.1 0.592、GPT-Image-2.5 Sunburst 0.652 と記載)

## 出典一覧

| ID | URL | 取得状況 |
|---|---|---|
| U1 | https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/ | 全文取得 |
| U2 | https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana (NB3 版、2026-12-08) | 全文取得 |
| U3 | https://aistudio.google.com/docs/image-generation (ai.google.dev/gemini-api/docs/image-generation から転送) | 全文取得 (プロンプト例のタブは未取得) |
| U4 | https://aistudio.google.com/docs/models/gemini-nano-banana-3 | 全文取得 |
| U5 | https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3 | 全文取得 |
| U6 | https://deepmind.google/models/nano-banana/nano-banana-3/ | 全文取得 |
| U7 | https://deepmind.google/models/model-cards/nano-banana-3/ | 全文取得 |
| U8 | https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-best-practices | 全文取得 |
| U9 | https://docs.cloud.google.com/gemini/platform/models/capabilities/svg-layering ほか、https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-limitations | 全文取得 |
| U10 | https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3 | 全文取得 |
| U11 | https://docs.cloud.google.com/gemini/platform/models/capabilities/transparent-images | 全文取得 |
| U12 | https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-limitations | 全文取得 |
| U13 | https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana-2026 (旧版、NB2 / Pro 向け、2026-03-05) | 全文取得 |
| U14 | https://deepmind.google/models/gemini-image/prompt-guide/ (https://deepmind.google/models/nano-banana/prompt-guide/ に転送) | 全文取得 |
| U15 | https://cloud.google.com/blog/products/ai-machine-learning/announcing-nano-banana-3 | 全文取得 |
| U16 | https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/ | 全文取得 |
| U17 | https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-edit-images | 全文取得 |
| U18 | https://aistudio.google.com/docs/models/gemini-3.1-flash-lite-image | 全文取得 |
| (参考) | https://blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app/ (Gemini アプリ向け。@スタイル名、カスタムスタイル等。API/CLI には直接関係しない) | 全文取得 |
| (参考) | https://docs.cloud.google.com/gemini/platform/models/gemini/nano-banana-3 | 検索結果の抜粋のみ |

取得済み原文の保存先: /private/tmp/claude-501/s/311728565174/scratchpad/raw/ (blog.md, devsguide.md, aidev.md, deepmind.md, cloudguide.md, vertex-transparent.md, vertex-svg.md, vertex-guide-nb3.md, vertex-edit.md)
