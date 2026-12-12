# 作例

[English](gallery.md)

## Nano Banana 3

Nano Banana 3（既定のモデル）の作例集です。どの作例も、Claude Code に話しかける短い依頼から始まっています。依頼の先にある設計と段取りは Claude が受け持ち、その結果を各作例に並べました。依頼文は、この作例集のために用意した例です。

各作例には次の6項目を載せています。

- 完成した画像
- Claude への依頼文
- Claude が取った手順
- 使ったオプション（手順ごとに併記。すべての呼び出しに `--model nb3` を付けており、表記は省いています。`--output` も省いています）
- 費用と API の呼び出し回数
- プロンプト全文（折りたたみ）

指定どおりにならなかった点も、各作例に書いています。

| 番号 | 作例 | 見せている機能 |
|---|---|---|
| 01 | 同じ依頼、ふたつの結果 — 和菓子の広告写真 | 写実的な商品写真、構図と余白の指定 |
| 02 | 8K の探し絵 — 港町の朝市 | 多数の物の配置、マスク編集、8K への拡大 |
| 03 | 四季の絵巻 — 8:1 の超横長 | 8:1 の縦横比、画面内の位置の指定、4K への拡大 |
| 04 | 縦書きの日本語ポスター — 花火大会 | 日本語の縦書きと横書き |
| 05 | 図解 — ひとことが画像になるまで | 日本語と数字を入れた図解 |
| 06 | 設定画から4つの場面へ — 灯台守のラッコ | 参照画像によるキャラクターの一貫性 |
| 07 | 架空のクラフトソーダ「HAMANONE」の発売告知一式 | 曲面へのラベルの巻き付け、色替え、部分編集、多言語化、4K への拡大 |
| 08 | 一枚の広告を、直せる素材に戻す — 花屋のポスター | レイヤー分解、マスク編集、8K への拡大 |
| 09 | レイヤーで作る視差アニメーション — 夜明けの熱気球 | 奥行きごとのレイヤー分解 |
| 10 | 描き込んで指示する模様替え | 印を描き込んだ画像での編集 |
| 11 | 間取り図から立体の部屋へ | 下絵に沿った生成 |
| 12 | 透過ステッカー6種と販売ページ | 透過 PNG、画風をそろえた連作 |
| 13 | 文字を直せる SVG のチラシ | 編集できる文字を持つ SVG |
| 14 | 半透明の素材 — シャボン玉 | アルファチャンネルの半透明 |

## ひとことから一枚へ

### 01 同じ依頼、ふたつの結果 — 和菓子の広告写真

左は依頼文をそのまま渡した結果、右は Claude が指示書に展開した結果です。どちらも1回目の出力で、選び直していません。

![01 依頼文そのままの結果（左）と、Claude が展開したプロンプトの結果（右）](../assets/nb3-showcase/01_compare.jpg)

右の画像の余白に、見出しを重ねた例です。文字は生成ではなく、手元で重ねています（ヒラギノ明朝）。

![01 右側の余白に見出しを重ねた例](../assets/nb3-showcase/01_expanded_with_copy.jpg)

**Claude への依頼文**

> 和菓子屋の春の新作を告知したい。サイトのトップに置く横長の写真を作って。右側に文字を入れる余白がほしい。

**Claude が取った手順**

1. 依頼文をそのまま渡して生成した。オプション: `--resolution 2K --aspect 16:9`
2. 依頼を、被写体・配置・光・質感・余白・避けるものまで決めた撮影の指示書（英文）に展開して生成した。オプション: 手順1と同じ
3. 2枚を並べた比較画像を作り、手順2の画像の余白に、見出し「春の新作、そろいました。」と、その下の小さな一行「季節の練り切り 三種」を重ねた（API は使わない処理）

**結果と注記**

- 依頼文そのままの画像も十分にきれいで、右側の余白もあります。差は画質ではなく、指定がそのまま反映されるかどうかに出ました
- 展開したプロンプトの画像は、黒い漆の盆、練り切り3種、青磁の茶碗、桜の枝、漆喰の壁の余白が指定どおりです

**費用**: $0.123（API 呼び出し 2回）

<details>
<summary>プロンプト全文</summary>

手順1（依頼文そのまま）

```text
和菓子屋の春の新作を告知したい。サイトのトップに置く横長の写真を作って。右側に文字を入れる余白がほしい。
```

手順2（Claude が展開したプロンプト）

```text
A photorealistic editorial food photograph for a Japanese confectionery's spring campaign, composed as a wide website hero image. Three nerikiri wagashi sit on a matte black lacquer tray in the left third of the frame: one shaped like a pale pink cherry blossom with a tiny yellow center, one like a fresh green leaf bud, and one white-and-pink gradient dome. Beside the tray stand a small hand-thrown celadon cup of matcha with fine foam and a single cherry blossom twig that casts a soft shadow. The surface is warm unvarnished hinoki wood with visible grain. The right half of the frame is an empty, softly lit sand-beige plaster wall (#E9DFD0), kept completely clean as copy space. Soft morning window light from the upper left, long gentle shadows, natural color. Shot on a medium-format camera with an 80mm lens from slightly above the tray, everything in focus, fine film grain. Visible texture: the matte, slightly grainy surface of the bean paste, tiny tool marks on the petals, the moist sheen of the matcha foam. Avoid: glossy plastic look, HDR, oversaturated pink, text, logos, watermarks.
```

</details>

### 02 8K の探し絵 — 港町の朝市

12の小さな場面と5つの看板を位置まで指定して描いた絵です。下の画像は、場面の位置に番号を付けた全体図と、同じ絵の番号なしの版です。

![02 12場面に番号を付けた全体図](../assets/nb3-showcase/02_overview.jpg)

<details>
<summary>番号なしの全体図</summary>

![02 番号なしの全体図](../assets/nb3-showcase/02_plain.jpg)

</details>

8K（10880×6120）に拡大した画像から切り出した6か所です（縮小して並べています）。

![02 8K 画像から切り出した6か所](../assets/nb3-showcase/02_crops_8k.jpg)

8K 画像の等倍の切り出し（1200×900）です。縮小していません。

![02 8K の等倍の切り出し](../assets/nb3-showcase/02_8k_native_fish.jpg)

**Claude への依頼文**

> 港町の朝市を、細かいところまで眺めて楽しめる一枚絵にして。最後は 8K で。

**Claude が取った手順**

1. 12の場面（1番から12番まで）と5つの看板の文言・位置を決め、候補を2枚生成した。オプション: `--resolution 2K --aspect 16:9 --thinking high`
2. 2枚それぞれから12場面と5つの看板を切り出して確かめた。2枚とも全部そろっていたため、場面と看板が大きく読み取りやすい1枚目を選んだ（API は使わない処理）
3. 指定していない落書き状の文字の札が、たこ焼きの屋台の前面に4枚あった。その範囲（約 116×78 画素）を白くしたマスクを作り、文字のない板に替えた。オプション: `--reference <選んだ画像> --mask <マスク> --resolution 2K`
4. 8K に拡大した。オプション: `--task upscale --reference <手順3の画像> --resolution 8K`
5. 全体図に場面の番号を付け、8K 画像から切り出しを作った（API は使わない処理）

**結果と注記**

- 手順3のマスクの外側は、修正の前後で平均 1.15/255 の差にとどまりました。2K（2720×1530）の画像をマスク編集の入力にできました
- 8K への拡大は 73 秒でした。この線画の絵では、等倍でも線と文字がくっきりしています
- 場面12は「風船が手から離れそう」という指定でしたが、すでに離れて飛んでいる絵になりました。漁船は「3そう」の指定に対して4そう描かれました。どちらも作り直していません
- 8K の画像（31.6MB）は、このリポジトリには入れていません

**費用**: $0.622（API 呼び出し 4回。8K への拡大は $0.342）

<details>
<summary>プロンプト全文</summary>

手順1（絵の生成）

```text
A highly detailed bird's-eye illustration of a morning market in a small Japanese harbor town, drawn in a clean flat-color style with fine dark-brown ink outlines and a warm limited palette (cream #F6EBD9, vermilion #D9482B, teal #2E7F86, mustard #E0A526, navy #243B55). Three-quarter overhead view, everything in sharp focus from front to back, no depth blur.

Layout, back to front: at the top, a calm sea with a white lighthouse on a breakwater at the top right and three small fishing boats; in the middle band, a stone quay lined with about twenty market stalls under striped awnings; at the bottom, a row of old wooden shop houses with tiled roofs along a narrow street.

Place these twelve small scenes clearly, each one only once:
1. top left: a fisherman unloading a crate of silver fish from a boat while a gray heron watches from a mooring post.
2. top center: two children fishing from the quay with a red bucket.
3. top right: the lighthouse keeper hanging laundry beside the lighthouse.
4. middle left: a fish stall with a huge tuna on ice and a calico cat reaching up with one paw.
5. middle, left of center: a vegetable stall with pyramids of daikon, tomatoes and yellow yuzu, and an old woman weighing them on a hanging scale.
6. exact center: a street musician playing an accordion with an open case, and a small crowd of five people.
7. middle, right of center: a flower stall with buckets of sunflowers and a florist wrapping a bouquet.
8. middle right: a takoyaki stall with steam rising and a queue of three customers.
9. bottom left: a postman on a red bicycle ringing his bell at a shiba dog lying in the street.
10. bottom center: a cafe terrace with two people playing shogi and a waiter carrying a tray.
11. bottom, right of center: a painter at an easel painting the harbor, with paint tubes on a stool.
12. bottom right: a child holding a red balloon that is about to slip away, pointing at the sky.

Five stall signs carry exactly this hand-painted Japanese lettering, each used once: "鮮魚", "やさい", "花", "たこ焼き", "喫茶". No other text anywhere. Dozens of townspeople in total, each with a distinct pose and clothing. Crisp edges and rich small details on goods, roof tiles, ropes and crates.
```

手順3（マスクの範囲の修正）

```text
Inside the masked area, on the front of the red takoyaki stall counter, replace the small paper strips that carry scribbled writing with a plain red wooden panel decorated with two simple cream horizontal stripes and no text, drawn in the same flat-color style with fine dark-brown ink outlines. Keep everything outside the masked area unchanged.
```

</details>

### 03 四季の絵巻 — 8:1 の超横長

1本の谷が、左から右へ春・夏・秋・冬に移り変わる絵巻です。縦横比は 8:1 で、季節の位置を画面の横位置（百分率）で指定しました。

![03 4K に拡大した絵巻の全体（縮小）](../assets/nb3-showcase/03_strip.jpg)

季節ごとに切り分けた4枚です（左上から春・夏・秋・冬。縮小しています）。

![03 季節ごとの4枚](../assets/nb3-showcase/03_panels.jpg)

4K（11264×1408）の画像から、春の部分を等倍で切り出したものです（1200×600）。

![03 4K の等倍の切り出し](../assets/nb3-showcase/03_4k_native_crop.jpg)

**Claude への依頼文**

> 同じ谷の春夏秋冬を、左から右へ移り変わる一本の絵巻にして。

**Claude が取った手順**

1. 春は 0〜25%、夏は 25〜50% のように季節の横位置を決め、候補を2枚生成した（5632×704）。オプション: `--resolution 2K --aspect 8:1 --thinking high`
2. 季節の並びと境目を確かめた。2枚とも左から春夏秋冬の順だった。1枚目は季節の境目がはっきりした縦線になり、2枚目は色がなだらかに移っていたため、2枚目を選んだ（API は使わない処理）
3. 4K に拡大した（11264×1408）。オプション: `--task upscale --reference <選んだ画像> --resolution 4K`
4. 全体の帯と、季節ごとの4枚を切り出した（API は使わない処理）

**結果と注記**

- 4K への拡大は 29 秒でした。等倍でも大きな崩れはありません
- 「同じ川が4つの季節を通して途切れずに流れる」という指定に対し、秋の区間では川が見えません
- 「輪郭線なし・平塗り」の指定に対し、輪郭線のある柔らかい塗りになりました

**費用**: $0.336（API 呼び出し 3回。4K への拡大は $0.115）

<details>
<summary>プロンプト全文</summary>

```text
An ultra-wide panoramic illustration of one continuous river valley in the Japanese countryside, in which the seasons change smoothly from left to right like a picture scroll. Clean flat color shapes with soft gradients and fine detail, no outlines, calm muted palette, everything in focus.

Follow this exact spatial layout along the width:
- x = 0-25% (far left): spring. Cherry trees in full bloom on the riverbank, pale pink petals drifting, light-green rice seedlings in flooded paddies, morning haze.
- x = 25-50%: summer. Deep green rice fields and forest, towering white cumulus clouds, a wooden bridge crossing the river, a child with a straw hat and an insect net.
- x = 50-75%: autumn. Golden rice ready for harvest, rice sheaves drying on racks, red and orange maples on the hillside, persimmons on a bare tree, low warm sunlight.
- x = 75-100% (far right): winter. Deep snow on thatched farmhouses, smoke from a chimney, bare trees, the river edged with ice, a blue dusk sky with the first stars.

The same river flows unbroken through all four parts from left to right, and the same mountain ridge runs along the horizon. Between neighboring seasons the colors blend gradually over a short distance, with no hard border, no panels and no frames. No text.
```

</details>

## 文字を組む

### 04 縦書きの日本語ポスター — 花火大会

縦書きの大きな見出しと、横書きの小さな案内文を1枚に入れたポスターです。

<img src="../assets/nb3-showcase/04_poster.jpg" width="400" alt="04 花火大会のポスター">

案内文の部分の切り出しです（縮小しています）。

![04 案内文の部分](../assets/nb3-showcase/04_text_crop.jpg)

**Claude への依頼文**

> 町内の花火大会のポスターを作って。見出しは縦書きで、日時と場所も入れて。

**Claude が取った手順**

1. 見出し「納涼 花火の夕べ」、添え書き「川風と、二千発。」、案内3行の文言を先に書いた。2027年8月14日が土曜日であることは、Python の `datetime` で確かめた
2. 候補を2枚生成した。オプション: `--resolution 2K --aspect 3:4`
3. 文言を1文字ずつ見比べた。2枚とも誤字はなく、縦書きの読点と句点の位置も自然だった。1枚目は周囲に白い縁が付いたため、縁のない2枚目を選んだ（API は使わない処理）

**結果と注記**

- 見出しの書体は「太い明朝体」の指定に対し、線の太さに少し差のある太いゴシック体に近い字形になりました。明朝体の指定が守られない傾向は、以前の試行と同じです

**費用**: $0.130（API 呼び出し 2回）

<details>
<summary>プロンプト全文</summary>

```text
A flat, print-ready Japanese summer fireworks festival poster in a vertical 3:4 format, not a photo of a poster. Style: bold modern graphic illustration with flat shapes and subtle paper grain. A deep indigo night sky (#14213D) with large fireworks in vermilion (#E4572E), gold (#F2B544) and pale cyan (#9BD8E0) bursting in the upper left and center, their reflections on a calm river, small black silhouettes of people in yukata on the riverbank at the bottom, and a low bridge at the left.

Typography, all text in Japanese exactly as quoted, with no other text:
- Main headline set vertically (tategaki, characters stacked from top to bottom) along the right edge, in a very large heavy Mincho typeface in white: "納涼 花火の夕べ"
- To the left of the headline, a shorter vertical line in gold, in a thin Gothic typeface: "川風と、二千発。"
- At the bottom, on a solid indigo band, three horizontal lines in white Gothic type, centered:
"2027年8月14日（土）19:30〜20:30"
"会場　河川敷 特設会場　入場無料"
"雨天の場合は翌日に順延します"

Keep generous margins. The fireworks must not cross the headline.
```

</details>

### 05 図解 — ひとことが画像になるまで

このスキルの流れを4段階で説明する、README 向けの図解です。図に入れた数字（1K なら約8.5秒・約$0.039）は、リポジトリの文書から拾っています。

![05 4段階の図解](../assets/nb3-showcase/05_infographic.jpg)

**Claude への依頼文**

> このスキルの仕組みを、README に載せられる図解にして。数字はリポジトリの文書から拾って。

**Claude が取った手順**

1. スキルの説明書（`SKILL.ja.md`）から、4段階の内容、速度と費用の数字、機能の一覧を拾い、図に入れる文言にした
2. 候補を2枚生成した。オプション: `--resolution 2K --aspect 16:9 --thinking high`
3. 文言と数字を出典と見比べた。2枚とも題・4枚のカード・数字・5つのタグが指定どおりで、誤字も余分な文字もなかった。配色と余白が落ち着いている1枚目を選んだ（API は使わない処理）

**費用**: $0.202（API 呼び出し 2回）

<details>
<summary>プロンプト全文</summary>

```text
A clean flat infographic in a 16:9 format for a software README, explaining a four-step workflow from left to right. Off-white background (#FAF8F3), banana yellow (#F7C948), charcoal (#22252A) and teal (#1F8A8A). Four rounded cards of equal size in a row, connected by three short arrows. Each card has a simple friendly flat icon above its text: card 1 a speech bubble, card 2 a pencil writing on a sheet of paper, card 3 a paintbrush painting a small landscape picture, card 4 a folder holding a picture file. Under the row of cards, a single row of five small rounded tags.

All text is Japanese exactly as quoted, set in a bold rounded Gothic typeface in charcoal, with no other text:
- Title at the top left, large: "ひとことが、画像になるまで"
- Card 1 heading: "1 依頼する" and inside the speech bubble: "ヒーロー画像がほしい"
- Card 2 heading: "2 Claude がプロンプトを書く" and below it, smaller: "モデルと解像度も選ぶ"
- Card 3 heading: "3 Nano Banana 3 が描く" and below it, smaller: "1K なら約8.5秒・約$0.039"
- Card 4 heading: "4 保存する" and below it, smaller: "画像とメタデータ（JSON）"
- The five tags, left to right: "透過 PNG", "レイヤー分解", "編集できる SVG", "マスク編集", "最大 8K"

Even spacing, generous margins, crisp edges.
```

</details>

## 同じキャラクター、同じ商品で描き続ける

### 06 設定画から4つの場面へ — 灯台守のラッコ

先に設定画を作り、その画像を参照にして4つの絵本の場面を描いています。

設定画です（左に正面・横・後ろの3面、右に4つの表情、下に配色）。

![06 設定画](../assets/nb3-showcase/06_sheet.jpg)

4つの場面です（左上から A 灯台の中、B 岬の朝、C 嵐の夜、D 雪の午後）。

![06 4つの場面](../assets/nb3-showcase/06_scenes.jpg)

**Claude への依頼文**

> 灯台守のラッコのキャラクターを作って。同じ子で、絵本の場面を4枚描いて。

**Claude が取った手順**

1. 毛色・帽子・ぼんぼん・マフラー・鞄の星・ランタンまで色（HEX）と持ち物を決めた設定文を書き、設定画を2枚生成した。3面のすべてで鞄の星が見える1枚目を採用した。オプション: `--resolution 2K --aspect 16:9 --thinking high`
2. 4つの場面を生成した。場面ごとの文の前に、全場面で共通の前文を置いた。いずれも設定画を参照に渡した。オプション: `--reference <設定画> --resolution 2K --aspect 16:9`
3. 場面 D は、周囲に紙の余白が付いた挿絵の体裁になり、ほかの3枚と合わなかった。「画面の端まで描く。余白や縁を付けない」の一文を足して作り直した
4. 場面ごとに、帽子・ぼんぼん・マフラー・鞄の星・ランタン・毛色を設定画と1つずつ見比べた（API は使わない処理）

**結果と注記**

- 4つの場面とも、確認した項目はすべて設定画と一致しました
- 場面 A は「吹き抜けを真上から見下ろす」の指定に対し、斜め上からの構図になりました
- 色見本はプロンプトで5つと指定したため、設計した6色のうち鞄の青緑が入りませんでした
- 作り直す前の場面 D には、指定していない猫が描かれていました

**費用**: $0.489（API 呼び出し 7回。作り直す前の場面 D の分 $0.059 を含む）

<details>
<summary>プロンプト全文</summary>

設定画

```text
A character design sheet for an original picture-book character: a young sea otter who works as a lighthouse keeper. Soft-shaded 2D illustration with clean dark-brown outlines and gentle flat fills, on a plain warm off-white sheet.

Design, kept identical in every view: a round body with chestnut-brown fur (#7A4E2D) and a cream face and chest (#F3E3C8); small black eyes and a dark nose; a navy knit cap (#1F3A5F) with a mustard pom-pom (#E0A526); a vermilion scarf (#D9482B) with one end hanging down the back; a teal canvas satchel (#2E7F86) worn across the body with one white star patch on its flap; a small brass lantern with a warm light carried in one paw.

Layout: on the left, three full-body views in a row at the same scale, standing on a faint ground line: front, side, back. On the right, four head-and-shoulder expressions in a 2x2 grid: happy, surprised, sleepy, determined. Along the bottom, five round color chips showing the palette. No text, no labels, no logos.
```

場面の共通の前文

```text
Image 1 is the character design sheet. Draw the same sea otter character from image 1 in a new picture-book scene, keeping its design exactly: chestnut-brown fur, cream face and chest, navy knit cap with a mustard pom-pom, vermilion scarf, teal satchel with one white star patch, small brass lantern. Use the same illustration style as image 1. Do not copy the sheet layout, the color chips or the plain background. No text.
```

場面 A

```text
Scene: inside the lighthouse at dusk. The otter climbs a spiral iron staircase holding up the lit lantern, seen from above looking down the stairwell. Warm lantern light on the curved white wall, blue evening light from a round window.
```

場面 B

```text
Scene: a bright windy morning on a rocky cape. The otter sits on a wooden crate outside the red-and-white lighthouse eating a rice ball, the satchel still across its body and the unlit lantern at its feet. Seagulls overhead, a sparkling sea, a wide shot with the lighthouse standing tall on one side.
```

場面 C

```text
Scene: a stormy night on the gallery at the top of the lighthouse. The otter, scarf blowing sideways, braces against the wind at the rail and holds the lantern high toward a small fishing boat on huge dark waves, while the great lamp behind sweeps a beam through the rain. Low angle, dramatic.
```

場面 D（作り直した後）

```text
Scene: a quiet snowy afternoon in the keeper's small round room. The otter, cap and scarf still on, is curled in an armchair by an iron stove reading a big book, with the satchel hanging on a hook and the lantern glowing on a side table. Snow falls outside the window. A close, cozy view. Full-bleed illustration that fills the entire frame from edge to edge, with no vignette and no paper border.
```

</details>

### 07 架空のクラフトソーダ「HAMANONE」の発売告知一式

1つの依頼を9つの手順に分けて実行しました。ラベルの図案、缶への巻き付け、3つの味、広告写真、4言語への差し替え、4K への拡大までを、同じ商品のまま進めています。「HAMANONE」は架空の商品名です。

ラベルの図案、ラベルのない缶、ラベルを巻いた缶、3つの味の並びです。

![07 ラベルから3缶まで](../assets/nb3-showcase/07_steps.jpg)

日本語の広告写真です。

![07 日本語の広告写真](../assets/nb3-showcase/07_hero_ja.jpg)

文言を差し替えた4言語です（左上が日本語、右上が英語、左下が韓国語、右下が中国語）。韓国語版と中国語版の訳文は Claude による翻訳で、母語話者の確認は受けていません。

![07 4言語の広告写真](../assets/nb3-showcase/07_languages.jpg)

**部分編集の例。** 最初の広告写真では、指定のゆずではなく、レモンの輪切りに見える果物が3か所に描かれました。マスクで範囲を指定して、ゆずに直しています。上が直す前、中がマスクの範囲、下が直した後です。

![07 果物をゆずに直した前後](../assets/nb3-showcase/07_fruit_fix_before_mask_after.jpg)

4K（5440×3060）の画像の等倍の切り出しです（1200×900）。

![07 4K の等倍の切り出し（缶のラベル）](../assets/nb3-showcase/07_4k_crop_label.jpg)

4K の画像から、日本語の文言の部分を切り出したものです（縮小しています）。

![07 4K の文言の部分](../assets/nb3-showcase/07_4k_crop_text.jpg)

**Claude への依頼文**

> 架空のクラフトソーダ「HAMANONE」の発売告知を一式作って。ラベル、3つの味、広告写真、海外向けの英語・韓国語・中国語版まで。

**Claude が取った手順**

1. 平らなラベルの図案を生成した。オプション: `--aspect 16:9`（1K）
2. ラベルのない缶の写真を生成した。オプション: `--resolution 2K --aspect 3:4`
3. ラベルを缶に巻いた。オプション: `--reference <缶> --reference <ラベル> --resolution 2K --aspect 3:4`
4. 手順3の缶を基準に、色を HEX で指定して3つの味（ゆず・しそ・塩レモン）の並びを生成した。オプション: `--reference <手順3の缶> --resolution 2K --aspect 16:9`
5. 広告の文言「海辺の、ひとやすみ。」「クラフトソーダ 3つの味、新発売」を書き、広告写真を生成した。オプション: `--reference <3缶の並び> --resolution 2K --aspect 16:9 --thinking high`
6. 広告写真の果物を、マスク編集でゆずに直した。マスクは Pillow で作った。1回目は果物の形にぴったり合わせたマスクで編集したが、レモンの輪切りの形のままだったため不採用にした。2回目はマスクを広げ、「ゆずはレモンではない」と特徴を書き直して採用した。オプション: `--reference <広告写真> --mask <マスク> --resolution 2K`
7. 直した広告写真を参照に、画像内の文言を英語・韓国語・中国語に差し替えた。訳文は Claude が作り、引用符で渡した。オプション: `--reference <直した広告写真> --resolution 2K`（`--aspect` は付けない）
8. 直した広告写真を 4K に拡大した。オプション: `--task upscale --reference <直した広告写真> --resolution 4K`
9. ラベルの綴り、3缶の色、日本語と3言語の文字を、画像で1つずつ読み直した。比較用の画像と等倍の切り出しを作った（API は使わない処理）

**結果と注記**

- ラベルの綴り（HAMANONE、YUZU SODA / SHISO SODA / SALT LEMON、350ml）、缶への巻き付け、3缶の色替え、広告写真での缶の維持、日本語の文言は、いずれも1回目で誤りがありませんでした。3言語への差し替えも、渡した文言どおりに入りました
- 巻き付けた缶では、「350ml」の文字が缶の側面に回り込み、一部が見切れています
- 直した果物のうち、丸ごとの実はゆずの形になりました。半割りの断面は、レモンに近い見え方が残っています
- 形にぴったり合わせたマスクでは、別の種類の果物への差し替えができませんでした。替える先の物が入る広さのマスクと、「何ではないか」を含めた説明が必要でした
- 手順の誤り: 直した画像を所定の名前に複製するコマンドが、上書きの確認で止まっていることに気づかず、直す前の画像から3言語版を作りました。複製をやり直して内容を確かめ、3言語版を作り直しました。この無駄が $0.184 です
- 韓国語版・中国語版の訳文は、Claude による翻訳です。画像を表示して、文字が訳文と一致することを確かめましたが、母語話者の確認はありません

**費用**: $1.227（API 呼び出し 18回）。うち、採用した画像に使った分は約 $0.687 で、残りは直す前の広告写真から作った3言語版と4K 版、果物の1回目の編集、手順の誤りによる3言語版です。

<details>
<summary>プロンプト全文</summary>

手順1（ラベルの図案）

```text
Flat print-ready label artwork for a fictional craft soda, as a wide rectangle meant to wrap around a can. It is not a photo and not a mockup. Solid pale yuzu-yellow background (#F4E04D). A band of three hand-drawn navy (#1B2A49) wave lines runs across the lower third. Centered, the brand name in bold rounded navy capital letters: "HAMANONE". Beneath it, in smaller navy letters: "YUZU SODA". At the left end, a small simple line icon of a seashell. At the right end, small navy text: "350ml". Flat colors only, no gradients, no shadows, no other text.
```

手順2（ラベルのない缶）

```text
A photorealistic studio product photograph of one blank matte silver aluminum 350ml beverage can with no label, standing upright in the center on a pale gray seamless backdrop. Even soft light from both sides, a soft contact shadow, the silver lid and pull tab visible. Vertical framing with space around the can. No text, no logos.
```

手順3（缶へ巻き付け。参照画像1が缶、2がラベル）

```text
Wrap the label artwork from image 2 around the blank aluminum can in image 1 as a matte printed label covering the can body, leaving the silver lid and the bottom rim exposed. The brand name "HAMANONE" faces the camera and bends naturally with the cylinder, with "YUZU SODA" below it. Add fine cold condensation droplets over the print. Keep the can's position, the backdrop, the lighting and the camera angle of image 1 unchanged. No other text.
```

手順4（3つの味の並び）

```text
Using the can in image 1 as the master, create a product lineup photo of three cans standing side by side on the same pale gray backdrop, evenly spaced, with the same lighting. Left: the original yellow can exactly as in image 1, reading "HAMANONE" and "YUZU SODA". Center: the same design recolored to shiso red-purple (#8E2A5B) with cream lettering, reading "HAMANONE" and "SHISO SODA". Right: the same design recolored to deep teal (#1F7A7A) with cream lettering, reading "HAMANONE" and "SALT LEMON". Keep the wave lines, the seashell icon, "350ml", the typeface and the condensation identical on all three cans. No other text.
```

手順5（広告写真）

```text
Create a summer advertising key visual using the three cans from image 1, keeping every label, color and letter exactly as they are. The three cans stand half-buried in crushed ice inside a weathered wooden fish crate on a sunlit harbor quay, in the left 60% of the frame, with a few yuzu slices and shiso leaves on the ice. Behind them, a calm blue sea and a clear pale sky. Bright midday sun from above, sharp sparkling highlights on the ice and droplets. The right 40% of the frame is open sky and sea, kept clean as copy space, carrying this Japanese text in bold navy (#1B2A49) rounded Gothic type: the headline "海辺の、ひとやすみ。" and below it, smaller, "クラフトソーダ 3つの味、新発売". No other text, no logos.
```

手順6の1回目（不採用）

```text
Replace each lemon slice inside the three masked areas with Japanese yuzu, a small yellow citrus with a thick, bumpy, dimpled rind. Show a halved yuzu in each place, with a thick uneven rind, pale yellow flesh in wide segments and several large seeds on the cut face, and with the dimpled outer skin visible at the edge. Match the bright midday sunlight and the wet, chilled look of the scene. Keep the three cans, their labels, the ice, the green shiso leaves, the wooden crate, the sea, the sky and the Japanese text unchanged, and keep everything outside the masked areas unchanged.
```

手順6の2回目（採用）

```text
Remove the lemon slices inside the three masked areas and put Japanese yuzu fruit there instead. A yuzu is not a lemon: it is a small, slightly flattened round citrus about the size of a mandarin, with a thick, rough, bumpy and deeply dimpled yellow rind and a small green calyx at the top. In the left masked area: one whole yuzu partly hidden behind the yellow can. In the large front masked area: one whole yuzu showing its bumpy rind and green calyx, and one halved yuzu leaning against it, whose cut face shows a very thick pale rind, a small amount of pale yellow flesh and many large seeds. In the right masked area: one whole yuzu resting on the ice. No lemons, no smooth-skinned fruit, no thin wedges. Fill the rest of each masked area with the same crushed ice and green shiso leaves as the surroundings. Match the bright midday sunlight and the wet, chilled look of the scene. Keep the three cans, their labels, the wooden crate, the sea, the sky and the Japanese text unchanged, and keep everything outside the masked areas unchanged.
```

手順7（英語）

```text
Localize the Japanese text in this advertisement into English. Replace the headline with "A little break by the sea." and the smaller line below it with "Craft soda. Three new flavors." Use the same weight, color, position and size of type. Keep the cans, their labels, the ice, the crate, the sea, the sky and the lighting identical. Change nothing else.
```

手順7（韓国語）

```text
Localize the Japanese text in this advertisement into Korean. Replace the headline with "바닷가에서, 잠깐 쉬어가요." and the smaller line below it with "크래프트 소다 3가지 맛 새로 출시". Use the same weight, color, position and size of type. Keep the cans, their labels, the ice, the crate, the sea, the sky and the lighting identical. Change nothing else.
```

手順7（中国語）

```text
Localize the Japanese text in this advertisement into Simplified Chinese. Replace the headline with "海边，小憩片刻。" and the smaller line below it with "手工苏打 三种口味 全新上市". Use the same weight, color, position and size of type. Keep the cans, their labels, the ice, the crate, the sea, the sky and the lighting identical. Change nothing else.
```

</details>

## 分ける、直す、動かす

### 08 一枚の広告を、直せる素材に戻す — 花屋のポスター

生成したポスターを4層に分解し、花だけを夏の花に差し替え、文言も替えて、8K に拡大しました。

春と夏のポスターの比較です（左が春、右が夏。右は、花と下の文言を夏に替えたものです）。

![08 春と夏の比較](../assets/nb3-showcase/08_spring_summer.jpg)

春のポスターを4層に分解した結果です（左上から、壁と棚、見出し、花束と花瓶、小さな文言）。右上の見出しの層では、「BLOOM」が、花に隠れていた O の部分まで復元されています。

![08 4層の分解](../assets/nb3-showcase/08_layers.jpg)

レイヤーを動かした別の配置です（花束を左へ移す、見出しを朱色に替える、1:1 に組み直す）。

![08 レイヤーを動かした3種の配置](../assets/nb3-showcase/08_variants.jpg)

8K（10880×6120）の画像の等倍の切り出しです（1200×900）。

![08 8K の等倍の切り出し（花）](../assets/nb3-showcase/08_8k_crop_flowers.jpg)

8K の画像から、文言の部分を切り出したものです（縮小しています）。

![08 8K の文言の部分](../assets/nb3-showcase/08_8k_crop_text.jpg)

**Claude への依頼文**

> 花屋の春のポスターを作って。あとで花を差し替えたいから、レイヤーに分けておいて。夏の花に替えたものも作って、最後は 8K で。

**Claude が取った手順**

1. ポスターの候補を2枚生成し、2枚目を選んだ。オプション: `--resolution 2K --aspect 16:9`
2. 4層に分解した。画素数（2720×1530）をプロンプトに明記した。オプション: `--reference <ポスター> --resolution 2K --thinking high`（`--background` と `--aspect` は付けない）
3. 4層を重ね直して元の画像との差を測った（平均 5.33/255）。レイヤーを動かした別の配置3種も作った（API は使わない処理）
4. 花束の層のアルファ（16 以上）から花瓶より上の部分を取り出し、22画素広げてマスクにした（API は使わない処理）
5. マスクの範囲を、夏の花（ひまわり・デルフィニウム・コスモス）に差し替えた。オプション: `--reference <ポスター> --mask <マスク> --resolution 2K`
6. 花を替えても下の文言は「春の花、入荷しました。」のままのため、文言の範囲を白くしたマスクで「夏の花、入荷しました。」に替えた。オプション: `--reference <手順5の画像> --mask <文言のマスク> --resolution 2K`
7. 夏のポスターを 8K に拡大した。オプション: `--task upscale --reference <夏のポスター> --resolution 8K`
8. 4層の図、春と夏の比較、8K の切り出しを作った（API は使わない処理）

**結果と注記**

- 分解は1回目で4層がそろいました。重ね直した画像と元の画像の差は平均 5.33/255 です。花束の層には、花瓶の下の影も入っています
- 花の差し替えでも文言の差し替えでも、マスクの外側の差は平均 1 以下でした（0.96/255 と 0.78/255）。どちらも1回目で成功しました
- 8K を等倍で見ると、花は写真というより、滑らかな塗りに近い見え方になります。縮小して見る分には問題ありません
- 分解した層の空白部分には、アルファが 1〜5 の画素が残っていました。アルファ 16 未満を空とみなす処理が必要でした
- 8K の画像（10880×6120）は、このリポジトリには入れていません

**費用**: $0.841（API 呼び出し 7回のうち1回は利用額の上限のエラーで、課金なし。8K への拡大は $0.342）

<details>
<summary>プロンプト全文</summary>

手順1（ポスター）

```text
A flat, print-ready 16:9 campaign poster for a flower shop, not a photo of a poster. Back to front: a warm plaster wall in pale apricot (#F3D9C4) with the soft diagonal shadow of a window frame; then a giant bold sans-serif headline in deep green (#1E4D3B) spanning almost the full width: "BLOOM"; then, in front of the headline, a large loose bouquet of spring flowers (pink tulips, white ranunculus, yellow mimosa, eucalyptus) in a matte white ceramic vase, standing right of center on a pale wooden shelf that runs along the bottom, so that the bouquet partly covers the two letters "O"; then a small line of Japanese text at the bottom left in deep green Gothic type: "春の花、入荷しました。" The flowers and the vase are photorealistic, lit by soft daylight from one side, with a soft contact shadow under the vase; the wall and the lettering are flat and graphic. No other text, no logos.
```

手順2（4層への分解）

```text
Split this exact poster into 4 pixel-aligned layers for compositing. Every layer must use the same 2720x1530 canvas as the input, and each element must stay at exactly the same pixel coordinates and size as in the input, so that stacking layer 1 at the bottom and layers 2 to 4 on top reproduces the input exactly. Do not move, enlarge, shrink, center, or crop anything. Layer 1: the plaster wall with the window shadow and the wooden shelf only, with the headline, the bouquet, the vase and the small text removed and inpainted. Layer 2: ONLY the giant headline "BLOOM", on transparency, with the parts of the letters hidden behind the bouquet fully restored. Layer 3: ONLY the vase and the bouquet together with the soft contact shadow under the vase, on transparency. Layer 4: ONLY the small Japanese text line "春の花、入荷しました。", on transparency.
```

手順5（花の差し替え）

```text
Replace the spring bouquet inside the masked area with a loose summer bouquet of sunflowers, blue delphinium and white cosmos with green foliage, arranged in the same white ceramic vase and filling a similar outline. Match the soft daylight of the scene. Keep the vase, the shelf, the headline, the wall, the small text and everything outside the masked area unchanged.
```

手順6（文言の差し替え）

```text
Replace the Japanese text line inside the masked area with this exact text: "夏の花、入荷しました。" Use the same deep green color, the same Gothic typeface, the same size and the same left edge and baseline as the original line, on the same pale wooden shelf surface. Keep everything outside the masked area unchanged.
```

</details>

### 09 レイヤーで作る視差アニメーション — 夜明けの熱気球

奥行きの異なる4つの面を持つ絵を作り、4層に分解して、層ごとに動かす量を変えたアニメーションにしました。

![09 夜明けの熱気球の絵](../assets/nb3-showcase/09_master.jpg)

分解した4層を斜めに並べた図です（奥から、空と山並み、3つの熱気球、丘と小屋、手前の草花と枝）。

![09 4層の分解図](../assets/nb3-showcase/09_exploded.jpg)

動かした結果です（640×360、24コマ）。

![09 視差アニメーション](../assets/nb3-showcase/09_parallax_640.gif)

アニメーションの3コマを横に並べた静止画です。

![09 3コマの静止画](../assets/nb3-showcase/09_frames.jpg)

**Claude への依頼文**

> 冒険ゲームのタイトル画面みたいな一枚絵を作って。奥行きのあるアニメーションにもして。

**Claude が取った手順**

1. 分解しやすいように、奥行きを4つの面に分けた絵を設計した。人物と動物は描かない構成にし、候補を2枚生成した。丘が小さく、手前の草花が黒い影の帯としてはっきり分かれている2枚目を選んだ（1344×756）。オプション: `--aspect 16:9`
2. 4層に分解した。画素数をプロンプトに明記した。オプション: `--reference <選んだ画像> --thinking high`
3. 各層を 110% に広げ、奥から 0.12・0.38・0.72・1.0 の比で左右に動かす 24コマを作り、GIF にした。分解図も作った（API は使わない処理）

**結果と注記**

- 分解は1回目で4層がそろい、重ね直した画像と元の画像の差は平均 3.15/255 でした
- 小屋の丸屋根は「銅」の指定に対し、緑青のふいた緑色になりました。作り直していません
- はじめは「空に浮かぶ島と石の塔」という題材で作りましたが、既存の作品を連想させるおそれがあったため、熱気球に変えて作り直しました。最初の題材の分（約 $0.266）は、費用に含めています
- GIF は 640×360・24コマ・96色で、1.8MB です

**費用**: $0.531（API 呼び出し 8回のうち2回は利用額の上限のエラーで、課金なし）。採用した熱気球の分は $0.265 です。

<details>
<summary>プロンプト全文</summary>

手順1（絵の生成）

```text
A 16:9 key art illustration of an original scene, a dawn balloon festival over a wide valley, in a clean stylized digital illustration style with soft gradients and crisp silhouettes, built from four clearly separated depth planes with open air between them. Plane 1, far background: a huge pale-gold and peach dawn sky with thin layered clouds, a low sun, and a distant range of blue-violet mountains above a misty valley floor. Plane 2, middle distance: three large hot-air balloons floating at different heights in the left and center of the frame, each with its own pattern: vermilion and cream vertical stripes, teal with small white stars, and mustard with navy chevrons, each carrying a small wicker basket. Plane 3, near: a grassy hilltop at the lower right with a small round weather station hut with a copper dome, a brass telescope on a tripod, and a tall pole flying a line of colorful signal flags. Plane 4, closest foreground: tall wildflowers and grasses along the bottom edge and a birch branch with leaves entering from the top left corner, larger and darker than everything else. No people, no animals. Everything sharp, no depth blur, no text.
```

手順2（4層への分解）

```text
Split this exact illustration into 4 pixel-aligned depth layers for 2.5D parallax. Every layer must use the same 1344x756 canvas as the input, and each element must stay at exactly the same pixel coordinates and size as in the input. Do not move, enlarge, shrink, center, or crop anything. Layer 1: the dawn sky, the clouds, the sun, the distant mountains and the misty valley only, with the balloons, the hilltop, the hut, the telescope, the flag pole, the wildflowers and the birch branch removed and inpainted. Layer 2: ONLY the three hot-air balloons with their baskets, on transparency. Layer 3: ONLY the grassy hilltop with the weather station hut, the telescope and the flag pole with its signal flags, on transparency. Layer 4: ONLY the foreground wildflowers and grasses and the birch branch, on transparency.
```

</details>

### 10 描き込んで指示する模様替え

部屋の画像も、この作例のために生成するところから始めています。生成した部屋の画像に、Claude が丸と矢印を描き込み、その画像を指示として編集に渡しました。

左上が描き込んだ画像、右上が椅子とスタンドライトを動かした結果、左下が夜にした結果、右下がソファを張り替えた結果です。

![10 描き込みと3つの編集結果](../assets/nb3-showcase/10_grid.jpg)

**Claude への依頼文**

> このリビングの椅子を窓際に動かして、スタンドライトを置いて。夜の様子と、ソファを張り替えた案も見たい。

**Claude が取った手順**

1. 部屋の写真を生成した。オプション: `--resolution 2K --aspect 16:9`
2. 画像を見て椅子と棚の位置を割り出し、椅子を青い破線の丸で囲み、窓際の床まで青い矢印を引き、木の立方体と花瓶を赤い丸で囲んだ。描き込んだ画像を表示して位置を確かめてから、編集に渡した（API は使わない処理）
3. 描き込みに従って、椅子を動かし、立方体と花瓶をスタンドライトに替えた。オプション: `--reference <描き込んだ画像> --resolution 2K`
4. 手順3の結果を元に、夜にした画像を作った。オプション: `--reference <手順3の画像> --resolution 2K`
5. 手順3の結果を元に、ソファを張り替えた画像を作った。オプション: `--reference <手順3の画像> --resolution 2K`

**結果と注記**

- 1回目で、椅子が窓際に移り、立方体と花瓶がアーチ形の真鍮のスタンドライトに替わり、描いた印はすべて消えました。夜の画像とソファの張り替えも1回目で、家具の位置と形が保たれています
- 生成された部屋では立方体の上に花瓶が載っていたため、赤い丸は花瓶ごと囲み、プロンプトにも「立方体と花瓶を替える」「椅子があった場所は床と敷物だけにする」と書き足しました

**費用**: $0.235（API 呼び出し 4回）

<details>
<summary>プロンプト全文</summary>

手順1（部屋の写真）

```text
A photorealistic interior photograph of a calm Japanese-modern living room in the late morning. Back wall: pale plaster, with a low oak sideboard on one side and a large window with sheer linen curtains on the other, sunlight falling across an oak floor. Center: a three-seat sofa in cobalt blue fabric facing a low round travertine coffee table on a cream wool rug. In the foreground on the side away from the window: a cognac leather lounge chair with a tubular steel frame, angled toward the table. Beside the sofa: a plain wooden cube side table with a ceramic vase of dried pampas grass. Eye-level view from the room's entrance, 28mm lens, everything sharp, natural colors, no people, no text.
```

手順3（椅子の移動とスタンドライト）

```text
Move the cognac leather lounge chair inside the dashed blue circle to the sunlit spot on the floor by the window where the blue arrow points, angled inward toward the coffee table, and leave only the bare floor and rug where the chair used to be. Replace the wooden cube side table and its vase, circled in red, with an arched brushed-brass floor lamp with a white shade. Remove all drawn marks completely and match the room's daylight and shadows. Keep the sofa, the rug, the coffee table, the sideboard, the curtains, the walls, the floor and the camera angle unchanged.
```

手順4（夜）

```text
Change the time to night. The room is lit only by the brass floor lamp, which casts a warm pool of light on the sofa and the rug; the window shows a dark blue evening sky; no ceiling lights. Keep every piece of furniture, its position, the camera angle and the framing identical. Change nothing else.
```

手順5（ソファの張り替え）

```text
Reupholster the cobalt blue sofa in warm terracotta boucle (#C86D49), keeping the same shape, cushions and position. Keep the lounge chair, the floor lamp, the rug, the coffee table, the curtains, the daylight and the camera angle identical. Change nothing else.
```

</details>

### 11 間取り図から立体の部屋へ

Claude がコードで描いた間取り図を参照に渡し、図面どおりの部屋を立体のイラストにしました。左が図面、右が結果です。

![11 間取り図と立体の部屋](../assets/nb3-showcase/11_plan_room.jpg)

**Claude への依頼文**

> 1LDK の間取りを考えて、家具を置いた立体のイメージにして。南向きの窓で、北欧っぽく。

**Claude が取った手順**

1. 1LDK の間取りを考え、壁・扉・窓・家具の位置と英語の名前・方位の記号を描いた図面（1600×1200）を Pillow で作った（API は使わない処理）
2. 図面を参照に、候補を2枚生成した。オプション: `--reference <図面> --resolution 2K --aspect 4:3 --thinking high`
3. 部屋の位置、窓とベランダの向き、家具の位置を図面と見比べ、立体感のある2枚目を選んだ（API は使わない処理）

**結果と注記**

- 2枚とも図面どおりになりました。玄関・浴室・寝室が西側に上から並び、東側が居間、南側にベランダ、という配置が、左右反転せずに再現されています。流し台、食卓と椅子4脚、低いテーブル、ソファ、ベッド、衣装棚、浴槽の位置も図面と一致しました。図面の文字と方位の記号は、絵に残りませんでした
- 図面にない物が足されました（浴室の洗面台と便器、玄関の棚、東の壁の窓、観葉植物、ベランダの椅子）

**費用**: $0.207（API 呼び出し 2回）

<details>
<summary>プロンプト全文</summary>

```text
Image 1 is an architectural floor plan drawn as a simple diagram, with north at the top. Turn it into a detailed isometric 3D cutaway illustration of the same apartment, seen from above the south side, with the walls cut at half height so that every room is visible. Follow the floor plan exactly: the same room shapes, wall positions, doors, windows and balcony, and place each piece of furniture where its rectangle is drawn in the plan (sofa, low table, dining table with four chairs, kitchen counter, double bed, wardrobe, bathtub). Scandinavian style: pale birch floors, white walls, light gray textiles, a few green plants, warm pendant lamps. Soft daylight enters through the south windows. A clean, finely detailed 3D illustration on a plain light-gray background. Do not draw the labels, the compass mark or any text.
```

</details>

## そのまま使える形で受け取る

### 12 透過ステッカー6種と販売ページ

背景が透明な PNG のステッカーを6種作り、HTML の販売ページ（サンプル）に組み込みました。

黄・墨色（濃いグレー）・緑の3色の背景に並べた画像です。

![12 3色の背景に並べたステッカー](../assets/nb3-showcase/12_on_colors.jpg)

販売ページのサンプルを、明るい背景と暗い背景で表示した画面です。

| 明るい背景 | 暗い背景 |
|---|---|
| ![12 販売ページ（明るい背景）](../assets/nb3-showcase/12_page_light.jpg) | ![12 販売ページ（暗い背景）](../assets/nb3-showcase/12_page_dark.jpg) |

**Claude への依頼文**

> レトロ喫茶のステッカーを6種類、背景透過で作って。販売ページのサンプルも組んでみて。

**Claude が取った手順**

1. 6種の題材と文言（クリームソーダ、プリン、ナポリタン、サイフォン珈琲、ホットケーキ、モーニング）を決め、1枚目を画風の基準として生成した。オプション: `--background transparent --aspect 1:1`
2. 残りの5枚を、1枚目を参照に生成した。共通の前文の後に、題材ごとの文を続けた。オプション: `--reference <1枚目> --background transparent --aspect 1:1`
3. アルファの分布を測り、アルファ 16 未満を空とみなして余白を切り落とした。6枚を並べた販売ページ（HTML と CSS）を作り、画面を表示しない Chrome で、明るい背景と暗い背景の2通りを撮影した（API は使わない処理）

**結果と注記**

- 6枚とも1回目で採用できました。画風・輪郭の太さ・白い縁・帯の意匠がそろい、文言に誤りはありませんでした
- 完全に透明な画素は 62〜74%、半透明の画素は約 0.3%（輪郭）で、市松模様や色の縁は出ませんでした
- 販売ページのサンプルの HTML は、このリポジトリには入れていません（撮影した画面のみ）

**費用**: $0.276（API 呼び出し 6回）

<details>
<summary>プロンプト全文</summary>

1枚目（画風の基準）

```text
A die-cut vinyl sticker of a retro Japanese coffee-shop cream soda: a tall glass of emerald-green melon soda with a scoop of vanilla ice cream and a red cherry on top, drawn in a nostalgic flat illustration style with bold dark-brown outlines, a slightly off-register print texture and a limited palette (emerald #1FA67A, cream #FFF1D6, cherry red #D7263D, mustard #F2B544, brown #4A2C2A). Below the glass, a small cream banner with the Japanese text "クリームソーダ" in rounded brown Gothic letters. Surrounded by a thick even white die-cut contour. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

2枚目以降の共通の前文

```text
Image 1 is the style master. Draw a new die-cut vinyl sticker in exactly the same illustration style, outline weight, print texture, palette, banner design and thick even white die-cut contour as image 1, but with a different subject. Do not copy the cream soda. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

題材の文（プリン）

```text
Subject: a firm custard pudding with dark caramel on top, whipped cream and a red cherry, on a small footed silver dish. Banner text: "プリン"
```

題材の文（ナポリタン）

```text
Subject: a plate of Napolitan spaghetti with green pepper and sausage, with a fork resting on the plate. Banner text: "ナポリタン"
```

題材の文（サイフォン珈琲）

```text
Subject: a glass siphon coffee maker with a small flame under it. Banner text: "サイフォン珈琲"
```

題材の文（ホットケーキ）

```text
Subject: a stack of two thick hotcakes with a square of butter and dripping syrup. Banner text: "ホットケーキ"
```

題材の文（モーニング）

```text
Subject: a thick slice of toast with a boiled egg in an egg cup and a small coffee cup. Banner text: "モーニング"
```

</details>

### 13 文字を直せる SVG のチラシ

活版印刷の体験教室のチラシを、文字を編集できる SVG で作りました。日付を書き換えた翌月分と、色を替えた版は、API を呼ばずに作っています。

左から、5月分、6月分、6月分の色違いです。

![13 5月分、6月分、6月分の色違い](../assets/nb3-showcase/13_flyer_variants.jpg)

**Claude への依頼文**

> 活版印刷の体験教室のチラシを、あとで日付を直せる形式で作って。来月分も同じデザインで用意して。

**Claude が取った手順**

1. 5つの文言（見出し・小見出し・日付・詳細・料金）と書体（Zen Old Mincho、Noto Sans JP）を決め、SVG を生成した。2027年5月15日が土曜日であることは、Python の `datetime` で確かめた。オプション: `--task svg --aspect 3:4`
2. SVG を読み、5つの文言が `<text>` として入っているかを確かめた（API は使わない処理）
3. 日付の `<text>` を書き換えた6月分（2027年6月19日（土）・20日（日））と、朱色の指定5か所を青緑に置き換えた色違いを作った（API は使わない処理）
4. 3種類を PNG に変換して並べた（API は使わない処理）

**結果と注記**

- 1回目で SVG が返りました。5つの文言がすべて `<text>` として入り、書体は指定どおり（Google Fonts を `@import` で読み込む指定）、`<g>` は13個（`layer-headline`、`layer-date` などの名前付き）、埋め込みの画像は2つでした
- 活版印刷機の絵は埋め込みの画像のため、色違いでも朱色のまま残ります（丸・縞・小見出し・料金の丸だけが青緑になります）
- 詳細の行の全角の空白は、半角の空白になっていました
- SVG は 10.3MB あり、このリポジトリには入れていません。ここに載せているのは、変換した画像のみです

**費用**: $0.152（API 呼び出し 1回）

<details>
<summary>プロンプト全文</summary>

```text
A layered flyer in a vertical 3:4 format with live editable text layers, for a letterpress printing workshop. Two-color print look on warm off-white paper (#F5EFE4): vermilion (#D9482B) and ink navy (#1B2A49). Clean imagery on its own layers: large overlapping circles and stripes as a geometric background in the upper half, and in the lower half a simple flat illustration of a tabletop letterpress machine, a tray of metal type and a few printed cards.

Editable text, each on its own text layer, exactly as quoted and nothing else:
- headline, large, navy, font "Zen Old Mincho" bold: "はじめての活版印刷"
- subheading, vermilion, font "Noto Sans JP" medium: "名刺づくり体験教室"
- date line, navy, font "Noto Sans JP": "2027年5月15日（土）・16日（日）"
- details line, navy, smaller, font "Noto Sans JP": "各日 10:00 / 14:00（約90分）　定員 各回6名"
- price badge, white text on a vermilion circle, font "Noto Sans JP" bold: "参加費 3,500円"
```

</details>

### 14 半透明の素材 — シャボン玉

当初はガラスの風鈴を題材にしていましたが、ガラスの半透明を再現できなかったため、シャボン玉に変えました。

シャボン玉を、市松模様・夏空・作例03の夏の部分・濃紺の4種類の背景に重ねた画像です。背景が膜越しに透けて見えます。

![14 シャボン玉を4種類の背景に重ねた画像](../assets/nb3-showcase/14_bubbles_on_backgrounds.jpg)

不透明になったガラスの風鈴の記録です。球の内側に市松模様が透けていないため、ガラスの部分が不透明だと分かります。

<img src="../assets/nb3-showcase/14_furin_opaque_glass.jpg" width="400" alt="14 ガラスの部分が不透明になった風鈴">

**Claude への依頼文**

> ガラスの風鈴を、後ろが透けて見える素材として作って。

**Claude が取った手順**

1. ガラスの風鈴を、背景透過で生成した。オプション: `--background transparent --resolution 2K --aspect 3:4`
2. ガラスの部分のアルファの分布（16 以上 240 未満の画素の割合）を測った。ガラスの部分はアルファ 255 の灰色で、不透明だった（API は使わない処理）
3. 「半透明」の指示を先頭に移して作り直した。オプション: 手順1と同じ
4. 公式の例に近い短い文にして、もう一度作り直した。オプション: `--background transparent --aspect 3:4`
5. 題材をシャボン玉に変えて生成した。オプション: `--background transparent --aspect 1:1`
6. シャボン玉のアルファの分布を測り、4種類の背景に重ねた（API は使わない処理）

**結果と注記**

- ガラスの風鈴は3回とも、ガラスの部分が不透明で返りました。半透明の画素（アルファ 16〜239）は、最初の2回が球の範囲で 0.5〜0.7%、3回目が画像全体で 0.4% しかありませんでした
- シャボン玉は1回目で、全体の 28% が半透明の画素になりました。薄い膜は半透明になりましたが、ガラスの器は再現できませんでした
- 解像度は、当初の計画の 2K ではなく 1K です

**費用**: $0.198（API 呼び出し 4回。風鈴の3回分 $0.160 を含む）

<details>
<summary>プロンプト全文</summary>

風鈴（1回目）

```text
A Japanese glass wind chime (furin): a clear hand-blown glass globe painted with two small red goldfish and a few blue water lines, a thin cord, and a long pale-blue paper strip hanging below, swaying slightly. The glass is semi-transparent in the alpha channel, so that whatever is placed behind it shows through, with only its thin bright highlights, its rim and the painted goldfish clearly visible; the cord and the paper strip are opaque. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

風鈴（2回目）

```text
A transparent-background asset whose glass is semi-transparent in the alpha channel: a Japanese glass wind chime (furin). The clear hand-blown glass globe must have low alpha, around 20 to 40 percent opacity, across its whole body, so that any backdrop placed behind it shows through the glass. Only the thin bright highlights, the rim, two small painted red goldfish and a few blue water lines on the globe are fully opaque. A thin cord and a long pale-blue paper strip hang below the globe; the cord and the paper strip are opaque. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

風鈴（3回目）

```text
A Japanese glass wind chime (furin) with two small painted red goldfish, a thin cord and a pale-blue paper strip, the glass globe semi-transparent in the alpha channel.
```

シャボン玉

```text
Three large soap bubbles of different sizes floating in the air, each a thin iridescent film with soft rainbow reflections and one bright highlight, semi-transparent in the alpha channel so that whatever is placed behind them shows through the film.
```

</details>

## この作例集について

- 生成日: 2026-12-11 から 2026-12-12
- モデル: Nano Banana 3（`--model nb3`。モデル ID は `gemini-nano-banana-3`）
- 費用: 全体で API を 70回呼び出し、費用は見積もりで約 $5.57 でした（うち3回は、月の利用額の上限によるエラーで、課金されていない見積もりです）。選ばなかった候補、作り直し、取り消した題材（09）、手順の誤り（07）の分を、すべて含んだ値です。費用は、生成ログのトークン数と公開単価（画像の出力 100万トークンあたり $30、テキストと思考 $7.50、入力 $1.50）からの見積もりです
- 画像: 幅 1200px 以下の JPEG（09 のアニメーションのみ GIF）に縮小して載せています。8K・4K の元の画像（たとえば 02 の 8K の画像は 31.6MB）は、このリポジトリに入れていません。「等倍」と書いた切り出しは、縮小していません
- 商品名: 「HAMANONE」は架空です。2026-12-11 に Web 検索を2回行い、同名の飲料は見つかりませんでした。商標の調査ではありません
- 訳文: 07 の韓国語版・中国語版は、Claude による翻訳です。母語話者の確認はありません
- プロンプト: 全文を、各作例の折りたたみに載せています。画像に入れる文字は、引用符で囲んで渡しています

Nano Banana 2 Lite で生成した作例は、[別のページ](gallery-lite.ja.md)に掲載しています。
