# issue 044 作例集の企画書

- 作成日: 2026-12-11
- 状態: ユーザの承認待ち。画像生成 API はまだ1回も呼んでいない
- 読み手: 生成に進んでよいかを決めるユーザと、承認後にこの手順で生成する担当
- 扱わないもの: 作例ページの本文と英語版の文面（生成後に書く）、`generate_image.py` などのコードの変更

根拠の示し方: 「実測」は `.claude/skills/ccskill-nanobanana/SKILL.ja.md`、`guides/prompting-nb3.md` の [T]、`.claude/issues/041.md` に記録された 2026-12-10 の試行（各1回）を指す。「推定」は実測のない値を公開単価から計算したもの。「報告」は `.claude/issues/034/03-research-prompting-community.md` にまとめた公式以外の情報で、多くが1回の試行に基づく。


## 1. コンセプトとページ構成

### 1.1 コンセプト

題は「ひとことから、納品まで」。どの作例も、ユーザが Claude Code に話しかける短い日本語の依頼から始める。ページでは依頼文、Claude が行った手順、完成した画像を並べ、「依頼は一言で、その先の設計と段取りは Claude が受け持つ」ことを作例そのもので示す。

Claude の役割は次の5種類に分け、作例ごとにどれを見せるかを決めた。

| No | Claude の役割 | 内容 | 主な作例 |
|---|---|---|---|
| 1 | プロンプトの設計 | 一言の依頼を、構図・光・質感・配色・余白まで決めた英文の指示に展開する | 01、02、03 |
| 2 | 文面の作成と校正 | 画像に入れる文言を先に書き、翻訳し、生成後に1文字ずつ読み直す | 04、05、07 |
| 3 | 設定の持ち回り | キャラクターや商品の設定を文章と参照画像で固定し、複数枚に同じ設定を渡す | 06、07、12 |
| 4 | 画像への描き込みと下絵 | 画像を見て位置を割り出し、印・マスク・下絵をコードで描いて次の指示に使う | 02、08、10、11 |
| 5 | 手順の連結と後処理 | 生成・分解・編集・拡大をつなぎ、合成・切り出し・アニメーション化・HTML への組み込みをローカルで行う | 08、09、12、13、14 |

### 1.2 作例の一覧

| No | タイトル | 見せ場（Nano Banana 3 の能力） | 最終の解像度 | 見積もり |
|---|---|---|---|---|
| 01 | 同じ依頼、ふたつの結果 — 和菓子の広告写真 | 写実的な商品写真。構図・余白・配色の指定への追従 | 2K | $0.112 |
| 02 | 8K の探し絵 — 港町の朝市 | 多数の物体の配置、8K への拡大、マスクによる部分修正 | 8K | $0.575 |
| 03 | 四季の絵巻 — 8:1 の超横長 | 8:1 の縦横比、画面内の位置指定、4K への拡大 | 4K | $0.280 |
| 04 | 縦書きの日本語ポスター — 花火大会 | 日本語の文字組み（縦書きの見出しと横書きの小さい文字） | 2K | $0.118 |
| 05 | 図解 — ひとことが画像になるまで | 日本語と数字が入った図解 | 2K | $0.160 |
| 06 | 設定画から4つの場面へ — 灯台守のラッコ | 参照画像によるキャラクターの一貫性 | 2K | $0.420 |
| 07 | 架空のクラフトソーダ「HAMANONE」の発売告知一式 | 曲面へのラベルの巻き付け、HEX での色替え、商品の一貫性、多言語化、4K への拡大 | 4K | $0.625 |
| 08 | 一枚の広告を、直せる素材に戻す — 花屋のポスター | レイヤー分解（隠れた文字の復元）、マスク編集、8K への拡大 | 8K | $0.827 |
| 09 | レイヤーで作る視差アニメーション | 奥行きごとのレイヤー分解 | 1K | $0.288 |
| 10 | 描き込んで指示する模様替え | 印を描き込んだ画像での編集、周囲を変えない編集 | 2K | $0.251 |
| 11 | 間取り図から立体の部屋へ | 下絵（図面）に沿った生成 | 2K | $0.170 |
| 12 | 透過ステッカー6種と販売ページ | 透過 PNG、日本語の文字入り、画風をそろえた連作 | 1K | $0.295 |
| 13 | 文字を直せる SVG のチラシ | 編集できる文字を持つレイヤー付き SVG | SVG（2K） | $0.150 |
| 14 | ガラスの風鈴 — 半透明の素材 | アルファチャンネルでの半透明 | 2K | $0.065 |
| | 合計 | | | $4.336 |

### 1.3 ページの構成

| No | 節の見出し | 載せる作例 | この節で伝えること |
|---|---|---|---|
| 1 | （冒頭） | なし | 作例はすべて短い依頼から始まること、Lite の作例ページへのリンク |
| 2 | ひとことから一枚へ | 01、02、03 | 一言の依頼がどこまで作り込んだ一枚になるか |
| 3 | 文字を組む | 04、05 | 日本語の文字と数字を正しく入れられること |
| 4 | 同じキャラクター、同じ商品で描き続ける | 06、07 | 複数枚にわたって設定が保たれること |
| 5 | 分ける、直す、動かす | 08、09、10、11 | 生成した画像を後から加工できること |
| 6 | そのまま使える形で受け取る | 12、13、14 | デザインや実装の作業にそのまま渡せる形式で出せること |
| 7 | この作例集について | なし | 生成日、モデル ID、費用の合計、プロンプト全文の置き場所 |

01 を先頭に置くのは、「Claude を通すと何が変わるか」を最初の1組で見せるためである。高額な 8K の作例（02、08）は節2と節5に分け、ページの前半と後半のどちらにも大きな作例が入るようにする。

### 1.4 各作例に添える情報

| No | 項目 | 内容 |
|---|---|---|
| 1 | 完成画像 | 幅 1200px 以下に縮小した JPEG。8K・4K の作例は等倍の切り出しを別に添える |
| 2 | Claude への依頼文 | この企画書の各作例の「依頼文」をそのまま載せる |
| 3 | Claude が行ったこと | 手順を番号付きで並べる。API を呼ばないローカル処理もここに書く |
| 4 | 使ったオプション | 手順ごとの `--resolution`、`--aspect`、`--thinking`、`--background`、`--task`、`--mask`、`--reference` |
| 5 | 費用と API の呼び出し回数 | 生成時に記録した実測値（作り直しを含めた値と、採用した分だけの値） |
| 6 | プロンプト全文 | `<details>` で折りたたむ |

うまくいかなかった点（指定した書体にならなかった、など）も、作例の説明に1行で書く。


## 2. 生成の共通条件

### 2.1 実行のしかた

- 作業フォルダ `$W` は `generated_images/044/` とする。`generated_images/` は `.gitignore` の対象である
- ギャラリーストアは `CCSKILL_NANOBANANA_GALLERY_DIR=$W/gallery` に切り替え、ユーザ共通のギャラリーには入れない（issue 041 と同じ扱い）
- すべての呼び出しを、issue 041 の計測用ラッパー（`.claude/issues/041/02-run041-wrapper.py`）を複製した `.claude/issues/044/02-run044-wrapper.py` で実行し、所要時間とトークン数を `.claude/issues/044/03-generation-log.jsonl` に記録する。プロンプトは `.claude/issues/044/prompts/` にテキストで保存し、ラッパーがファイルから読んで CLI に渡す（引用符を含む長いプロンプトをシェルで扱わないため）
- この企画書のコマンドは `ccskill-nanobanana generate` の形で書く。`"<P02-1>"` はプロンプト P02-1 の全文を表す。全コマンドに `--model nb3` を付ける（表記では省略）
- 手順ごとに出力フォルダを分け、採用した画像は `$W/02/master.jpg` のような固定の名前に複製してから次の手順に渡す
- 「ローカル処理」と書いた手順は API を呼ばない。Pillow 12.0.0（venv に導入済み）、`rsvg-convert`、`ffmpeg`、`magick` がこのマシンにあることを確認した

CLI の動作のうち、手順に影響するものを2つ挙げる（`generate_image.py` を読んで確認）。

- `--reference` があり `--resolution` を省くと、CLI は 1K を送る。2K の画像を編集・分解するときは `--resolution 2K` を必ず付ける
- `--reference` があり `--aspect` を省くと、縦横比は送られない。参照が複数あるとき、または参照と違う縦横比にするときは `--aspect` を明記する

### 2.2 単価

| ID | 内容 | 単価 | 根拠 |
|---|---|---|---|
| U1 | 1K の生成 | $0.039 | 実測（SKILL.ja.md） |
| U2 | 2K の生成 | $0.056 | 実測（SKILL.ja.md） |
| U3 | レイヤー分解（1K、4層、`--thinking high`） | $0.21 | 実測 $0.16〜0.21 の上側（SKILL.ja.md） |
| U4 | SVG | $0.15 | 実測（SKILL.ja.md） |
| U5 | 透過 PNG（1K） | $0.045 | 実測（041.md の No.5） |
| U6 | 日本語ポスター（2K） | $0.059 | 実測（041.md の No.10） |
| E1 | 2K の生成 + `--thinking high` | $0.08 | 推定。2K の画像 $0.0504 に、1K の high で実測した思考 2,409 トークン（$0.018）と余裕を加えた |
| E2 | 参照画像つきの 2K の生成・編集 | $0.065 | 推定。2K の画像 $0.0504 + 思考と入力。1K のマスク編集の実測は $0.043（画像 $0.0336 + $0.009） |
| E3 | 参照画像つきの 2K + `--thinking high` | $0.085 | 推定。E1 に入力の分を加えた |
| E4 | 参照画像つきの透過 PNG（1K） | $0.05 | 推定。U5 に入力の分を加えた |
| E5 | 透過 PNG（2K） | $0.065 | 推定。2K の画像 $0.0504 + 思考（1K の透過で実測 1,527 トークン = $0.011） |
| E6 | 4K への拡大 | $0.12 | 推定。4K の画像 $0.113 + 入力。4K の生成の実測 $0.12 と同じ水準 |
| E7 | 8K への拡大 | $0.35 | 推定。8K の画像 $0.3402 + 入力。8K の生成の実測 $0.35 と同じ水準 |
| E8 | レイヤー分解（2K、4層、`--thinking high`） | $0.30 | 推定。2K の画像4枚 $0.20 + 思考とテキスト（1K の2回目の実測で約 $0.077）と余裕 |

推定の計算には、041.md に記録された公開単価（画像の出力 100万トークンあたり $30。1K は 1,120、2K は 1,680、4K は 3,780、8K は 11,340 トークン。テキストと思考は $7.50、入力は $1.50）を使った。思考のトークン数は呼び出しごとに変わるため、推定には幅がある。

### 2.3 題材の選び方

モデルの特性として記録されているものを避ける、または確かめる設計にした。

| No | 記録されている特性 | 出典 | 企画への反映 |
|---|---|---|---|
| 1 | 人物の肌がプラスチックのように見えるという報告 | prompting-nb3.md [R4][R10] | 人物の写真を主役にしない。写真の作例は和菓子・缶・室内・ガラスにした |
| 2 | 背景をぼかした写真になりにくいという報告 | 同 [R4][R7][R8] | ぼかしに頼らない構図にし、全体にピントが合う前提で書く |
| 3 | 鉛筆・水彩など画材の質感への変換は Pro の方が良いという報告 | 同 [R9] | イラストは平塗りと線画の様式にした |
| 4 | 1K では小さい文字がぼやけやすい | 同 [MC] | 文字が主役の作例は 2K で作る |
| 5 | 左右の取り違えがある | 同 [MC] | 位置は百分率・下絵・描き込みで渡す。左右が逆でも成立する文面にする |
| 6 | 実在の物の構造を誤ることがある（五重塔が4層） | 同 [T] | 数を数えられる実在の建造物を題材にしない |
| 7 | 透過の出力は不透明よりブロックされやすい | 同 [VT] | 透過の作例は作り直しを見込む |
| 8 | レイヤーの枚数が指示と違う、重複する、影が入らない | 同 [AS][R1][R3] | 枚数と重複を確認し、影は層に含めるよう明記する |
| 9 | 写真の中の看板の文字が読めなかったという報告（1件） | 03-research の C3 | 絵の中の看板は5つに絞り、引用符で文言を渡す |


## 3. 作例ごとの計画

### 01 同じ依頼、ふたつの結果 — 和菓子の広告写真

| 項目 | 内容 |
|---|---|
| 見せ場 | 写実的な商品写真の質感と、構図・余白・配色の指定への追従 |
| Claude の役割 | 一言の依頼を、被写体・配置・光・質感・余白まで決めた撮影の指示書に展開する。依頼文をそのまま渡した結果と並べ、違いを見せる |
| 依頼文 | 「和菓子屋の春の新作を告知したい。サイトのトップに置く横長の写真を作って。右側に文字を入れる余白がほしい。」 |
| 最終の解像度 | 2K（16:9） |
| 見積もり | U2 × 2 = $0.112 |

手順

1. 依頼文をそのまま渡して生成する

   ```bash
   ccskill-nanobanana generate "<P01-1>" --resolution 2K --aspect 16:9 --output $W/01/raw
   ```

2. Claude が展開したプロンプトで生成する

   ```bash
   ccskill-nanobanana generate "<P01-2>" --resolution 2K --aspect 16:9 --output $W/01/expanded
   ```

3. ローカル処理: 2枚を左右に並べた比較画像を作る。手順2の画像の余白に見出し「春の新作、そろいました。」を重ねた画像も作り、余白が使えることを示す

P01-1

```text
和菓子屋の春の新作を告知したい。サイトのトップに置く横長の写真を作って。右側に文字を入れる余白がほしい。
```

P01-2

```text
A photorealistic editorial food photograph for a Japanese confectionery's spring campaign, composed as a wide website hero image. Three nerikiri wagashi sit on a matte black lacquer tray in the left third of the frame: one shaped like a pale pink cherry blossom with a tiny yellow center, one like a fresh green leaf bud, and one white-and-pink gradient dome. Beside the tray stand a small hand-thrown celadon cup of matcha with fine foam and a single cherry blossom twig that casts a soft shadow. The surface is warm unvarnished hinoki wood with visible grain. The right half of the frame is an empty, softly lit sand-beige plaster wall (#E9DFD0), kept completely clean as copy space. Soft morning window light from the upper left, long gentle shadows, natural color. Shot on a medium-format camera with an 80mm lens from slightly above the tray, everything in focus, fine film grain. Visible texture: the matte, slightly grainy surface of the bean paste, tiny tool marks on the petals, the moist sheen of the matcha foam. Avoid: glossy plastic look, HDR, oversaturated pink, text, logos, watermarks.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 2枚の差が小さい | 比較の説明を「余白と配色の指定が守られたか」に絞る。それでも差が読み取れなければ比較をやめ、手順2の画像だけを載せる |
| 2 | 和菓子の表面がつるつるに見える | P01-2 の質感の記述を強めて作り直す |
| 3 | 片方だけ選び直すと比較が不公平になる | 両方とも1回目の出力を使う。絵の崩れやブロックで作り直すときは、理由を記録し、もう片方も作り直す |


### 02 8K の探し絵 — 港町の朝市

| 項目 | 内容 |
|---|---|
| 見せ場 | 多数の物体と小さな場面の配置、マスクによる部分修正、8K への拡大 |
| Claude の役割 | 12の小さな場面と配置を考えてプロンプトにする。生成後に12場面と5つの看板を切り出して1つずつ確認し、欠けた場面はマスクを作って描き足す。8K から等倍の切り出しを作る |
| 依頼文 | 「港町の朝市を、細かいところまで眺めて楽しめる一枚絵にして。最後は 8K で。」 |
| 最終の解像度 | 8K（16:9。8K の生成の実測は 10880×6120。拡大での画素数は生成時に記録する） |
| 見積もり | E1 × 2 + E2 × 1 + E7 = $0.575 |

手順

1. 候補を2枚生成する

   ```bash
   ccskill-nanobanana generate "<P02-1>" --resolution 2K --aspect 16:9 --thinking high --output $W/02/cand
   ```

   （同じコマンドを2回実行する）

2. ローカル処理: 2枚それぞれについて、12場面と5つの看板の位置を切り出して確認し、確認表を作る。そろっている数が多い方を `$W/02/master.jpg` にする
3. 欠けた場面や崩れた看板があれば、その範囲を白くしたマスク `$W/02/mask.png` を Pillow で作り、描き足す（1回分を見積もりに含めた）

   ```bash
   ccskill-nanobanana generate "<P02-2>" --reference $W/02/master.jpg --mask $W/02/mask.png --resolution 2K --output $W/02/fixed
   ```

4. 8K に拡大する

   ```bash
   ccskill-nanobanana generate --task upscale --reference $W/02/master.jpg --resolution 8K --output $W/02/8k
   ```

5. ローカル処理: 全体を縮小した画像（場面の位置に番号を付ける）と、等倍の切り出し6枚を作る

P02-1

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

P02-2（欠けた場面に合わせて書き換える。下は場面9が欠けた場合の例）

```text
Inside the masked area, add a postman on a red bicycle ringing his bell at a shiba dog lying in the street, drawn in the same flat-color style with fine dark-brown ink outlines and the same palette and scale as the surrounding figures. Keep everything outside the masked area unchanged.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 12場面の一部が欠ける、重複する | 手順3で描き足す。3場面以上欠けた候補は使わず、場面を10に減らして作り直す |
| 2 | 看板の文字が崩れる | 手順3と同じ方法で看板だけ直す。直らなければ看板を「鮮魚」「花」「喫茶」の3つに減らす |
| 3 | 8K の等倍で人物の細部が崩れて見える（041 の 8K は細部がやや平坦だった） | 切り出す場所を選ぶ。等倍で見せられる場所がなければ、4K に縮小した切り出しを載せ、その旨を書く |
| 4 | 2K の画像（2720×1530）がマスク編集の入力として受け付けられない（入力の上限は「2K 相当」と記録されている。この寸法では試していない） | 1K に縮小した画像で描き足し、`--task upscale` で 2K に戻してから 8K にする |
| 5 | 8K への拡大がエラーになる | 4K に拡大する（E6） |


### 03 四季の絵巻 — 8:1 の超横長

| 項目 | 内容 |
|---|---|
| 見せ場 | 8:1 の縦横比（SKILL.ja.md が nb3 の対応として挙げる14種の1つ）、画面内の位置の指定、4K への拡大 |
| Claude の役割 | 1本の谷が左から右へ春夏秋冬に移る構成を、画面の横位置（百分率）で指定する。完成後に季節ごとの4枚に分ける |
| 依頼文 | 「同じ谷の春夏秋冬を、左から右へ移り変わる一本の絵巻にして。」 |
| 最終の解像度 | 4K（8:1。画素数は生成時に記録する。この CLI での 8:1 の実測はない） |
| 見積もり | E1 × 2 + E6 = $0.280 |

手順

1. 候補を2枚生成する

   ```bash
   ccskill-nanobanana generate "<P03-1>" --resolution 2K --aspect 8:1 --thinking high --output $W/03/cand
   ```

2. ローカル処理: 季節の順番、川と稜線のつながり、季節の境目を確認し、良い方を `$W/03/master.jpg` にする
3. 4K に拡大する

   ```bash
   ccskill-nanobanana generate --task upscale --reference $W/03/master.jpg --resolution 4K --output $W/03/4k
   ```

4. ローカル処理: 全体の帯と、季節ごとの4枚（各 2:1）を切り出す

P03-1

```text
An ultra-wide panoramic illustration of one continuous river valley in the Japanese countryside, in which the seasons change smoothly from left to right like a picture scroll. Clean flat color shapes with soft gradients and fine detail, no outlines, calm muted palette, everything in focus.

Follow this exact spatial layout along the width:
- x = 0-25% (far left): spring. Cherry trees in full bloom on the riverbank, pale pink petals drifting, light-green rice seedlings in flooded paddies, morning haze.
- x = 25-50%: summer. Deep green rice fields and forest, towering white cumulus clouds, a wooden bridge crossing the river, a child with a straw hat and an insect net.
- x = 50-75%: autumn. Golden rice ready for harvest, rice sheaves drying on racks, red and orange maples on the hillside, persimmons on a bare tree, low warm sunlight.
- x = 75-100% (far right): winter. Deep snow on thatched farmhouses, smoke from a chimney, bare trees, the river edged with ice, a blue dusk sky with the first stars.

The same river flows unbroken through all four parts from left to right, and the same mountain ridge runs along the horizon. Between neighboring seasons the colors blend gradually over a short distance, with no hard border, no panels and no frames. No text.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 季節の並びが左右逆になる | 文字のない絵なので、ローカルで左右を反転して使う |
| 2 | 季節が枠で区切られる、川が途切れる | 「no panels」の指示を先頭に移して作り直す |
| 3 | 8:1 が受け付けられない、または極端に低い画素数になる | 4:1 で作り直す（季節ごとの切り出しは 1:1 になる） |


### 04 縦書きの日本語ポスター — 花火大会

| 項目 | 内容 |
|---|---|
| 見せ場 | 日本語の文字組み。縦書きの大きな見出しと、横書きの小さい案内文を1枚に入れる |
| Claude の役割 | 見出し・添え書き・案内文を先に書き（曜日も計算で確認）、生成後に全文字を読み直して誤字のない方を選ぶ |
| 依頼文 | 「町内の花火大会のポスターを作って。見出しは縦書きで、日時と場所も入れて。」 |
| 最終の解像度 | 2K（3:4） |
| 見積もり | U6 × 2 = $0.118 |

入れる文言（2027年8月14日が土曜日であることは Python の `datetime` で確認した）

| No | 役割 | 文言 |
|---|---|---|
| 1 | 見出し（縦書き） | 納涼 花火の夕べ |
| 2 | 添え書き（縦書き） | 川風と、二千発。 |
| 3 | 案内1（横書き） | 2027年8月14日（土）19:30〜20:30 |
| 4 | 案内2（横書き） | 会場　河川敷 特設会場　入場無料 |
| 5 | 案内3（横書き） | 雨天の場合は翌日に順延します |

手順

1. 候補を2枚生成する

   ```bash
   ccskill-nanobanana generate "<P04-1>" --resolution 2K --aspect 3:4 --output $W/04/cand
   ```

2. ローカル処理: 文言の部分を等倍で切り出し、上の表と1文字ずつ見比べる。誤字のない方を採用する

P04-1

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

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 見出しが横書きになる | 見出しを1文字ずつ改行して渡す形に書き換えて作り直す。2回で縦書きにならなければ横書きのポスターとして載せ、その旨を書く |
| 2 | 縦書きの句読点や「〜」の向きが不自然 | 添え書きを句読点のない文言「川風と二千発」に替える |
| 3 | 誤字がある | `--thinking high` を付けて作り直す |
| 4 | 明朝体にならない（041 では指定が守られずゴシック体に近かった） | 作り直しの理由にしない。ページに結果を書く |


### 05 図解 — ひとことが画像になるまで

| 項目 | 内容 |
|---|---|
| 見せ場 | 日本語の短文と数字を、4段階の図解に正しく配置する |
| Claude の役割 | 図に入れる内容をリポジトリの文書から拾って文言にし、生成後に文言と数字を出典と見比べる |
| 依頼文 | 「このスキルの仕組みを、README に載せられる図解にして。数字はリポジトリの文書から拾って。」 |
| 最終の解像度 | 2K（16:9） |
| 見積もり | E1 × 2 = $0.160 |

入れる文言と出典

| No | 位置 | 文言 | 出典 |
|---|---|---|---|
| 1 | 題 | ひとことが、画像になるまで | この企画書 |
| 2 | 手順1 | 1 依頼する ／ 「ヒーロー画像がほしい」 | SKILL.ja.md の概要 |
| 3 | 手順2 | 2 Claude がプロンプトを書く ／ モデルと解像度も選ぶ | SKILL.ja.md の概要 |
| 4 | 手順3 | 3 Nano Banana 3 が描く ／ 1K なら約8.5秒・約$0.039 | SKILL.ja.md のモデルの選び方（試行の結果） |
| 5 | 手順4 | 4 保存する ／ 画像とメタデータ（JSON） | SKILL.ja.md の出力 |
| 6 | 下段 | 透過 PNG ・ レイヤー分解 ・ 編集できる SVG ・ マスク編集 ・ 最大 8K | SKILL.ja.md の冒頭の説明 |

手順

1. 候補を2枚生成する

   ```bash
   ccskill-nanobanana generate "<P05-1>" --resolution 2K --aspect 16:9 --thinking high --output $W/05/cand
   ```

2. ローカル処理: 文言を切り出して上の表と見比べ、誤りのない方を採用する

P05-1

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

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 誤字や数字の誤りがある | 誤りが1枚のカードに収まっていれば、そのカードを白くしたマスクを作り、正しい文言を引用符で渡して直す（E2）。複数あれば作り直す |
| 2 | 指定していない文言が足される | 「no other text」をカードごとに書いて作り直す |
| 3 | 2回作り直しても誤字が残る | 下段のタグを外して文言を減らす |


### 06 設定画から4つの場面へ — 灯台守のラッコ

| 項目 | 内容 |
|---|---|
| 見せ場 | 参照画像によるキャラクターの一貫性。場所・時刻・構図が変わっても同じ見た目を保つ |
| Claude の役割 | 色（HEX）と持ち物まで決めた設定文を書き、設定画を作る。4場面すべてに同じ設定文と設定画を渡し、生成後に確認項目（帽子・ぼんぼん・マフラー・鞄の星・ランタン・毛色）を1つずつ確かめる |
| 依頼文 | 「灯台守のラッコのキャラクターを作って。同じ子で、絵本の場面を4枚描いて。」 |
| 最終の解像度 | 2K（16:9） |
| 見積もり | E1 × 2 + E2 × 4 = $0.420 |

手順

1. 設定画の候補を2枚生成し、良い方を `$W/06/sheet.jpg` にする

   ```bash
   ccskill-nanobanana generate "<P06-1>" --resolution 2K --aspect 16:9 --thinking high --output $W/06/sheet
   ```

2. 4場面を生成する。プロンプトは共通の前文 P06-2 の後に、場面ごとの文 P06-A〜D を続ける

   ```bash
   ccskill-nanobanana generate "<P06-2 + P06-A>" --reference $W/06/sheet.jpg --resolution 2K --aspect 16:9 --output $W/06/a
   ```

   （B、C、D も同じ形で実行する）

3. ローカル処理: 場面ごとに確認項目の表を作る。設定画と4場面を並べた画像を作る

P06-1

```text
A character design sheet for an original picture-book character: a young sea otter who works as a lighthouse keeper. Soft-shaded 2D illustration with clean dark-brown outlines and gentle flat fills, on a plain warm off-white sheet.

Design, kept identical in every view: a round body with chestnut-brown fur (#7A4E2D) and a cream face and chest (#F3E3C8); small black eyes and a dark nose; a navy knit cap (#1F3A5F) with a mustard pom-pom (#E0A526); a vermilion scarf (#D9482B) with one end hanging down the back; a teal canvas satchel (#2E7F86) worn across the body with one white star patch on its flap; a small brass lantern with a warm light carried in one paw.

Layout: on the left, three full-body views in a row at the same scale, standing on a faint ground line: front, side, back. On the right, four head-and-shoulder expressions in a 2x2 grid: happy, surprised, sleepy, determined. Along the bottom, five round color chips showing the palette. No text, no labels, no logos.
```

P06-2（共通の前文）

```text
Image 1 is the character design sheet. Draw the same sea otter character from image 1 in a new picture-book scene, keeping its design exactly: chestnut-brown fur, cream face and chest, navy knit cap with a mustard pom-pom, vermilion scarf, teal satchel with one white star patch, small brass lantern. Use the same illustration style as image 1. Do not copy the sheet layout, the color chips or the plain background. No text.
```

P06-A

```text
Scene: inside the lighthouse at dusk. The otter climbs a spiral iron staircase holding up the lit lantern, seen from above looking down the stairwell. Warm lantern light on the curved white wall, blue evening light from a round window.
```

P06-B

```text
Scene: a bright windy morning on a rocky cape. The otter sits on a wooden crate outside the red-and-white lighthouse eating a rice ball, the satchel still across its body and the unlit lantern at its feet. Seagulls overhead, a sparkling sea, a wide shot with the lighthouse standing tall on one side.
```

P06-C

```text
Scene: a stormy night on the gallery at the top of the lighthouse. The otter, scarf blowing sideways, braces against the wind at the rail and holds the lantern high toward a small fishing boat on huge dark waves, while the great lamp behind sweeps a beam through the rain. Low angle, dramatic.
```

P06-D

```text
Scene: a quiet snowy afternoon in the keeper's small round room. The otter, cap and scarf still on, is curled in an armchair by an iron stove reading a big book, with the satchel hanging on a hook and the lantern glowing on a side table. Snow falls outside the window. A close, cozy view.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 設定画に文字や注釈が入る | 作り直す。小さければ「Remove all text and labels. Keep everything else unchanged.」で消す（E2） |
| 2 | 場面で持ち物や色が抜ける（モデルカードは人物の一貫性が完全でないことを制限に挙げている） | 抜けが1項目なら、その場面の画像を参照にして「星の当て布を足す。ほかは変えない」と1点だけ直す。2項目以上なら作り直す |
| 3 | 設定画の並び（3面図）が場面に写り込む | P06-2 の「Do not copy the sheet layout」を先頭に移して作り直す |
| 4 | 既存の作品のキャラクターに似て見える | 載せない。設定（動物の種類、服の組み合わせ）を変えて設定画から作り直す |


### 07 架空のクラフトソーダ「HAMANONE」の発売告知一式

| 項目 | 内容 |
|---|---|
| 見せ場 | 平らなラベルを缶の曲面に巻く合成、HEX での色替え、複数枚での商品の一貫性、画像内の文言の多言語化、4K への拡大 |
| Claude の役割 | 1つの依頼を7つの手順に分けて順に実行する。広告の文言を書き、英語・韓国語・中国語に翻訳して引用符で渡し、缶のラベルと各言語の文言を読み直す |
| 依頼文 | 「架空のクラフトソーダ『HAMANONE』の発売告知を一式作って。ラベル、3つの味、広告写真、海外向けの英語・韓国語・中国語版まで。」 |
| 最終の解像度 | 4K（16:9） |
| 見積もり | U1 + U2 + E2 + E2 + E3 + E2 × 3 + E6 = $0.625 |

名前について: 2026-12-11 に「ハマノネ ソーダ」「HAMANONE soda」で Web 検索を2回行い、同名の飲料は見つからなかった。商標の調査ではない。

手順

1. 平らなラベルの図案を作る → `$W/07/label.jpg`

   ```bash
   ccskill-nanobanana generate "<P07-1>" --aspect 16:9 --output $W/07/label
   ```

2. ラベルのない缶の写真を作る → `$W/07/can.jpg`

   ```bash
   ccskill-nanobanana generate "<P07-2>" --resolution 2K --aspect 3:4 --output $W/07/can
   ```

3. ラベルを缶に巻く → `$W/07/yuzu.jpg`

   ```bash
   ccskill-nanobanana generate "<P07-3>" --reference $W/07/can.jpg --reference $W/07/label.jpg --resolution 2K --aspect 3:4 --output $W/07/yuzu
   ```

4. 3つの味を並べる → `$W/07/lineup.jpg`

   ```bash
   ccskill-nanobanana generate "<P07-4>" --reference $W/07/yuzu.jpg --resolution 2K --aspect 16:9 --output $W/07/lineup
   ```

5. 広告写真を作る（日本語の文言入り） → `$W/07/hero_ja.jpg`

   ```bash
   ccskill-nanobanana generate "<P07-5>" --reference $W/07/lineup.jpg --resolution 2K --aspect 16:9 --thinking high --output $W/07/hero
   ```

6. 文言を3言語に差し替える（`--aspect` は付けない）

   ```bash
   ccskill-nanobanana generate "<P07-6-EN>" --reference $W/07/hero_ja.jpg --resolution 2K --output $W/07/hero_en
   ```

   （P07-6-KO、P07-6-ZH も同じ形で実行する）

7. 日本語版を 4K に拡大する

   ```bash
   ccskill-nanobanana generate --task upscale --reference $W/07/hero_ja.jpg --resolution 4K --output $W/07/4k
   ```

8. ローカル処理: 手順1〜4の経過を1列に並べた画像、4言語を並べた画像、4K の等倍の切り出し（水滴とラベル）を作る

P07-1

```text
Flat print-ready label artwork for a fictional craft soda, as a wide rectangle meant to wrap around a can. It is not a photo and not a mockup. Solid pale yuzu-yellow background (#F4E04D). A band of three hand-drawn navy (#1B2A49) wave lines runs across the lower third. Centered, the brand name in bold rounded navy capital letters: "HAMANONE". Beneath it, in smaller navy letters: "YUZU SODA". At the left end, a small simple line icon of a seashell. At the right end, small navy text: "350ml". Flat colors only, no gradients, no shadows, no other text.
```

P07-2

```text
A photorealistic studio product photograph of one blank matte silver aluminum 350ml beverage can with no label, standing upright in the center on a pale gray seamless backdrop. Even soft light from both sides, a soft contact shadow, the silver lid and pull tab visible. Vertical framing with space around the can. No text, no logos.
```

P07-3

```text
Wrap the label artwork from image 2 around the blank aluminum can in image 1 as a matte printed label covering the can body, leaving the silver lid and the bottom rim exposed. The brand name "HAMANONE" faces the camera and bends naturally with the cylinder, with "YUZU SODA" below it. Add fine cold condensation droplets over the print. Keep the can's position, the backdrop, the lighting and the camera angle of image 1 unchanged. No other text.
```

P07-4

```text
Using the can in image 1 as the master, create a product lineup photo of three cans standing side by side on the same pale gray backdrop, evenly spaced, with the same lighting. Left: the original yellow can exactly as in image 1, reading "HAMANONE" and "YUZU SODA". Center: the same design recolored to shiso red-purple (#8E2A5B) with cream lettering, reading "HAMANONE" and "SHISO SODA". Right: the same design recolored to deep teal (#1F7A7A) with cream lettering, reading "HAMANONE" and "SALT LEMON". Keep the wave lines, the seashell icon, "350ml", the typeface and the condensation identical on all three cans. No other text.
```

P07-5

```text
Create a summer advertising key visual using the three cans from image 1, keeping every label, color and letter exactly as they are. The three cans stand half-buried in crushed ice inside a weathered wooden fish crate on a sunlit harbor quay, in the left 60% of the frame, with a few yuzu slices and shiso leaves on the ice. Behind them, a calm blue sea and a clear pale sky. Bright midday sun from above, sharp sparkling highlights on the ice and droplets. The right 40% of the frame is open sky and sea, kept clean as copy space, carrying this Japanese text in bold navy (#1B2A49) rounded Gothic type: the headline "海辺の、ひとやすみ。" and below it, smaller, "クラフトソーダ 3つの味、新発売". No other text, no logos.
```

P07-6-EN

```text
Localize the Japanese text in this advertisement into English. Replace the headline with "A little break by the sea." and the smaller line below it with "Craft soda. Three new flavors." Use the same weight, color, position and size of type. Keep the cans, their labels, the ice, the crate, the sea, the sky and the lighting identical. Change nothing else.
```

P07-6-KO

```text
Localize the Japanese text in this advertisement into Korean. Replace the headline with "바닷가에서, 잠깐 쉬어가요." and the smaller line below it with "크래프트 소다 3가지 맛 새로 출시". Use the same weight, color, position and size of type. Keep the cans, their labels, the ice, the crate, the sea, the sky and the lighting identical. Change nothing else.
```

P07-6-ZH

```text
Localize the Japanese text in this advertisement into Simplified Chinese. Replace the headline with "海边，小憩片刻。" and the smaller line below it with "手工苏打 三种口味 全新上市". Use the same weight, color, position and size of type. Keep the cans, their labels, the ice, the crate, the sea, the sky and the lighting identical. Change nothing else.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 曲面で「HAMANONE」の綴りが崩れる | 手順3に `--thinking high` を付けて作り直す（公式ガイドは、曲面の包装の文言を差し替えるときに high を勧めている） |
| 2 | 3缶でラベルの意匠が変わる | 意匠が保たれた缶だけを参照にして、味を1缶ずつ作る形に変える（E2 が2回増える） |
| 3 | 広告写真で缶のラベルが描き直される | 維持する項目を缶ごとに書いて作り直す。直らなければ文言のない広告写真を先に作り、文言だけを追加する2段階に分ける |
| 4 | 写真の中の色が指定の HEX より暗い（報告あり） | 作り直しの理由にしない。ページで色の一致をうたわない |
| 5 | 韓国語・中国語の文字が崩れる | 2回まで作り直す。直らない言語は載せない |
| 6 | 韓国語・中国語の訳文が不自然 | 訳文は Claude が作ったもので、母語話者の確認はない。載せるかどうかはユーザが決める（7章 No.3） |


### 08 一枚の広告を、直せる素材に戻す — 花屋のポスター

| 項目 | 内容 |
|---|---|
| 見せ場 | レイヤー分解（花に隠れた見出しの文字の復元を含む）、マスク編集、8K への拡大を1本につなぐ |
| Claude の役割 | 生成・分解・マスク編集・拡大の順に実行する。分解したレイヤーを重ね直して元の画像との差を測り、花のレイヤーのアルファからマスクを自動で作り、レイヤーを動かした別の配置を API を呼ばずに作る |
| 依頼文 | 「花屋の春のポスターを作って。あとで花を差し替えたいから、レイヤーに分けておいて。夏の花に替えたものも作って、最後は 8K で。」 |
| 最終の解像度 | 8K（16:9） |
| 見積もり | U2 × 2 + E8 + E2 + E7 = $0.827 |

手順

1. ポスターの候補を2枚生成し、良い方を `$W/08/master.jpg` にする。実際の画素数を記録する（2K の 16:9 の実測は 2720×1530）

   ```bash
   ccskill-nanobanana generate "<P08-1>" --resolution 2K --aspect 16:9 --output $W/08/cand
   ```

2. 4層に分解する（`--background` と `--aspect` は付けない）

   ```bash
   ccskill-nanobanana generate "<P08-2>" --reference $W/08/master.jpg --resolution 2K --thinking high --output $W/08/layers
   ```

3. ローカル処理
   - 4層を重ね直し、元の画像との差の平均を測る（041 では約 18/255）
   - 見出しのレイヤーだけを表示し、花に隠れていた文字が復元されているかを確認する
   - レイヤーを動かした別の配置を3種類作る（花を左へ移す、見出しの色を変える、1:1 に組み直す）
   - 花のレイヤーのアルファから、花瓶より上の部分を取り出して少し広げ、マスク `$W/08/mask.png`（元の画像と同じ画素数の PNG）を作る
4. マスクの範囲を夏の花に差し替える → `$W/08/summer.jpg`

   ```bash
   ccskill-nanobanana generate "<P08-3>" --reference $W/08/master.jpg --mask $W/08/mask.png --resolution 2K --output $W/08/summer
   ```

5. ローカル処理: マスクの外側について、差し替えの前後の差の平均を測る（041 では 1.08/255）
6. 夏の花に替えた画像を 8K に拡大する

   ```bash
   ccskill-nanobanana generate --task upscale --reference $W/08/summer.jpg --resolution 8K --output $W/08/8k
   ```

7. ローカル処理: 4層を市松模様の上に並べた図、別の配置3種、春と夏の比較、8K の等倍の切り出しを作る

P08-1

```text
A flat, print-ready 16:9 campaign poster for a flower shop, not a photo of a poster. Back to front: a warm plaster wall in pale apricot (#F3D9C4) with the soft diagonal shadow of a window frame; then a giant bold sans-serif headline in deep green (#1E4D3B) spanning almost the full width: "BLOOM"; then, in front of the headline, a large loose bouquet of spring flowers (pink tulips, white ranunculus, yellow mimosa, eucalyptus) in a matte white ceramic vase, standing right of center on a pale wooden shelf that runs along the bottom, so that the bouquet partly covers the two letters "O"; then a small line of Japanese text at the bottom left in deep green Gothic type: "春の花、入荷しました。" The flowers and the vase are photorealistic, lit by soft daylight from one side, with a soft contact shadow under the vase; the wall and the lettering are flat and graphic. No other text, no logos.
```

P08-2（2720x1530 は手順1で記録した画素数に書き換える）

```text
Split this exact poster into 4 pixel-aligned layers for compositing. Every layer must use the same 2720x1530 canvas as the input, and each element must stay at exactly the same pixel coordinates and size as in the input, so that stacking layer 1 at the bottom and layers 2 to 4 on top reproduces the input exactly. Do not move, enlarge, shrink, center, or crop anything. Layer 1: the plaster wall with the window shadow and the wooden shelf only, with the headline, the bouquet, the vase and the small text removed and inpainted. Layer 2: ONLY the giant headline "BLOOM", on transparency, with the parts of the letters hidden behind the bouquet fully restored. Layer 3: ONLY the vase and the bouquet together with the soft contact shadow under the vase, on transparency. Layer 4: ONLY the small Japanese text line "春の花、入荷しました。", on transparency.
```

P08-3

```text
Replace the spring bouquet inside the masked area with a loose summer bouquet of sunflowers, blue delphinium and white cosmos with green foliage, arranged in the same white ceramic vase and filling a similar outline. Match the soft daylight of the scene. Keep the vase, the shelf, the headline, the wall, the small text and everything outside the masked area unchanged.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | レイヤーの枚数が違う、同じ層が重複する | 重複は捨てる。足りなければ作り直す |
| 2 | レイヤーの位置や大きさがずれる（041 では画素数を書かない1回目でずれた） | P08-2 は画素数を明記する形にしてある。それでもずれたら作り直す |
| 3 | 隠れていた文字が復元されない | 作り直す。2回で復元されなければ、復元を見せ場から外し、配置の変更だけを見せる |
| 4 | 花のレイヤーに影が入らない（報告あり） | 別の配置では Pillow で薄い影を足す。足したことをページに書く |
| 5 | 2K の画像がマスク編集の入力として受け付けられない | 02 の No.4 と同じ（1K で差し替え、2K に拡大してから 8K にする） |
| 6 | 差し替えた花の輪郭が小さく、マスクの中に元の花が残る | マスクを花瓶の口まで広げて作り直す |


### 09 レイヤーで作る視差アニメーション

| 項目 | 内容 |
|---|---|
| 見せ場 | 1枚の絵を奥行きごとの4層に分ける。分けた層が実際に別々に動くことをアニメーションで示す |
| Claude の役割 | 分解しやすいように、奥行きを4つの面に分けた絵を設計する。分解したレイヤーを奥行きに応じた量だけずらすスクリプトを書き、GIF にする |
| 依頼文 | 「冒険ゲームのタイトル画面みたいな一枚絵を作って。奥行きのあるアニメーションにもして。」 |
| 最終の解像度 | 1K（16:9）。アニメーションは幅 960px 以下 |
| 見積もり | U1 × 2 + U3 = $0.288 |

手順

1. 絵の候補を2枚生成し、4つの面がはっきり分かれている方を `$W/09/master.jpg` にする。画素数を記録する

   ```bash
   ccskill-nanobanana generate "<P09-1>" --aspect 16:9 --output $W/09/cand
   ```

2. 4層に分解する

   ```bash
   ccskill-nanobanana generate "<P09-2>" --reference $W/09/master.jpg --thinking high --output $W/09/layers
   ```

3. ローカル処理: 各層を 108% に広げ、奥の層ほど小さく、手前の層ほど大きく左右に動かした 36 コマを Pillow で作り、`ffmpeg` で GIF にする。層を斜めに並べた分解図も作る

P09-1

```text
A 16:9 key art illustration for an original adventure story, in a clean stylized digital painting style with soft gradients and crisp silhouettes, built from four clearly separated depth planes with open air between them. Plane 1, far background: a huge golden sunrise sky with layered pale clouds and a distant range of blue mountains. Plane 2, middle distance: a tall ancient stone tower on a rock island floating in the air, with thin waterfalls falling from its edge, left of center. Plane 3, near: a grassy cliff ledge at the lower right where a young courier with a big teal backpack stands beside a white dog, both seen from behind, looking toward the tower. Plane 4, closest foreground: dark pine branches and hanging paper lanterns framing the top and one side, larger and darker than everything else. Everything sharp, no depth blur, no text.
```

P09-2（{幅}x{高さ} は手順1で記録した画素数に書き換える）

```text
Split this exact illustration into 4 pixel-aligned depth layers for 2.5D parallax. Every layer must use the same {幅}x{高さ} canvas as the input, and each element must stay at exactly the same pixel coordinates and size as in the input. Do not move, enlarge, shrink, center, or crop anything. Layer 1: the sky, the clouds and the distant mountains only, with the tower island, the cliff, the courier, the dog, the branches and the lanterns removed and inpainted. Layer 2: ONLY the stone tower on its floating island with its waterfalls, on transparency, with any part hidden behind nearer objects reconstructed. Layer 3: ONLY the grassy cliff ledge with the courier and the dog, on transparency. Layer 4: ONLY the foreground pine branches and paper lanterns, on transparency.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | レイヤーの枚数の違い、重複、位置のずれ | 08 の No.1、No.2 と同じ |
| 2 | 背景の層に手前の物の跡が残る | 動かす量を小さくして跡が見えない範囲に収める。目立つなら作り直す |
| 3 | GIF の容量が大きい（既存の作例は1枚 270KB 以下） | 幅 720px・24 コマ・色数 128 まで下げ、3MB 以下にする。載せるかどうかはユーザが決める（7章 No.2） |
| 4 | GIF を載せない場合 | 3コマを横に並べた静止画と分解図を載せる |

GitHub の文書（docs.github.com の Attaching files。2026-12-11 に確認）は、GIF をすべての場面で対応する画像形式に挙げている。リポジトリ内の Markdown でアニメーションとして再生されるかは、ブランチを GitHub に送った後の表示で確かめる。


### 10 描き込んで指示する模様替え

| 項目 | 内容 |
|---|---|
| 見せ場 | 印を描き込んだ画像による編集と、触れていない部分を変えない編集（時刻の変更、張り替え） |
| Claude の役割 | 生成した部屋の画像を見て椅子と棚の位置を割り出し、丸と矢印を Pillow で描き込む。描き込んだ画像を自分で見て位置を確かめてから編集に渡す。編集は1回に1つの変更に分け、同じ元画像から枝分かれさせる |
| 依頼文 | 「このリビングの椅子を窓際に動かして、スタンドライトを置いて。夜の様子と、ソファを張り替えた案も見たい。」 |
| 最終の解像度 | 2K（16:9） |
| 見積もり | U2 + E2 × 3 = $0.251 |

手順

1. 部屋の写真を作る → `$W/10/base.jpg`

   ```bash
   ccskill-nanobanana generate "<P10-1>" --resolution 2K --aspect 16:9 --output $W/10/base
   ```

2. ローカル処理: 椅子を青い破線の丸で囲み、窓際の床まで青い矢印を引き、木の立方体を赤い丸で囲んだ `$W/10/annotated.png` を作る
3. 描き込みに従って動かす → `$W/10/moved.jpg`

   ```bash
   ccskill-nanobanana generate "<P10-2>" --reference $W/10/annotated.png --resolution 2K --output $W/10/moved
   ```

4. 夜にする（手順3の結果から）

   ```bash
   ccskill-nanobanana generate "<P10-3>" --reference $W/10/moved.jpg --resolution 2K --output $W/10/night
   ```

5. ソファを張り替える（手順3の結果から）

   ```bash
   ccskill-nanobanana generate "<P10-4>" --reference $W/10/moved.jpg --resolution 2K --output $W/10/sofa
   ```

6. ローカル処理: 描き込みのある画像、移動後、夜、張り替えの4枚を 2×2 に並べる

P10-1

```text
A photorealistic interior photograph of a calm Japanese-modern living room in the late morning. Back wall: pale plaster, with a low oak sideboard on one side and a large window with sheer linen curtains on the other, sunlight falling across an oak floor. Center: a three-seat sofa in cobalt blue fabric facing a low round travertine coffee table on a cream wool rug. In the foreground on the side away from the window: a cognac leather lounge chair with a tubular steel frame, angled toward the table. Beside the sofa: a plain wooden cube side table with a ceramic vase of dried pampas grass. Eye-level view from the room's entrance, 28mm lens, everything sharp, natural colors, no people, no text.
```

P10-2

```text
Move the cognac leather lounge chair inside the dashed blue circle to the sunlit spot by the window where the blue arrow points, angled inward toward the coffee table. Replace the wooden cube circled in red with an arched brushed-brass floor lamp with a white shade. Remove all drawn marks completely and match the room's daylight and shadows. Keep the sofa, the rug, the coffee table, the sideboard, the curtains, the walls, the floor and the camera angle unchanged.
```

P10-3

```text
Change the time to night. The room is lit only by the brass floor lamp, which casts a warm pool of light on the sofa and the rug; the window shows a dark blue evening sky; no ceiling lights. Keep every piece of furniture, its position, the camera angle and the framing identical. Change nothing else.
```

P10-4

```text
Reupholster the cobalt blue sofa in warm terracotta boucle (#C86D49), keeping the same shape, cushions and position. Keep the lounge chair, the floor lamp, the rug, the coffee table, the curtains, the daylight and the camera angle identical. Change nothing else.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 描いた印が結果に残る | 「Remove all drawn marks」を先頭に移して作り直す |
| 2 | 椅子が元の場所にも残る（2脚になる） | 「元の場所は床と敷物だけにする」と書き足して作り直す |
| 3 | 触れていない家具が変わる | 変わった家具を維持する項目に名指しして作り直す |
| 4 | 張り替えでソファの形が変わる（報告あり） | P10-4 は形の維持を明記してある。変わったら作り直す |


### 11 間取り図から立体の部屋へ

| 項目 | 内容 |
|---|---|
| 見せ場 | 下絵（図面）に沿った生成。部屋の配置と家具の位置を図面どおりに立体化する |
| Claude の役割 | 依頼から 1LDK の間取りを考え、壁・扉・窓・家具の位置を描いた図面をコードで作る。生成後に部屋ごとに図面と見比べる |
| 依頼文 | 「1LDK の間取りを考えて、家具を置いた立体のイメージにして。南向きの窓で、北欧っぽく。」 |
| 最終の解像度 | 2K（4:3） |
| 見積もり | E3 × 2 = $0.170 |

この使い方（図面から立体のイラスト）は、この CLI でも、調査した報告でも試した記録がない。公式には「ラフ画から仕上げる」プロンプトの型だけが示されている（`034/02-research-prompting-official.md` の 1.3）。14点の中で、結果の見通しが最も立てにくい作例である。

手順

1. ローカル処理: 間取り図 `$W/11/plan.png`（4:3）を Pillow で描く。居間と食堂と台所、寝室、浴室、玄関、南側のベランダを壁の線で区切り、扉と窓の位置、家具の位置（長方形と英語の名前）、方位の記号を入れる
2. 候補を2枚生成する

   ```bash
   ccskill-nanobanana generate "<P11-1>" --reference $W/11/plan.png --resolution 2K --aspect 4:3 --thinking high --output $W/11/cand
   ```

3. ローカル処理: 部屋の位置、窓とベランダの向き、家具の位置を図面と見比べた表を作り、一致の多い方を採用する。図面と結果を左右に並べる

P11-1

```text
Image 1 is an architectural floor plan drawn as a simple diagram, with north at the top. Turn it into a detailed isometric 3D cutaway illustration of the same apartment, seen from above the south side, with the walls cut at half height so that every room is visible. Follow the floor plan exactly: the same room shapes, wall positions, doors, windows and balcony, and place each piece of furniture where its rectangle is drawn in the plan (sofa, low table, dining table with four chairs, kitchen counter, double bed, wardrobe, bathtub). Scandinavian style: pale birch floors, white walls, light gray textiles, a few green plants, warm pendant lamps. Soft daylight enters through the south windows. A clean, finely detailed 3D illustration on a plain light-gray background. Do not draw the labels, the compass mark or any text.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 間取りが左右反転する、部屋の位置が入れ替わる | 図面の部屋を色分けし、プロンプトに「青い部屋が寝室」のように色で対応を書いて作り直す |
| 2 | 図面の文字や記号が絵に残る | 文字のない図面に替え、家具の対応をプロンプトの文章で渡す |
| 3 | 2回作り直しても図面と一致しない | この作例を外し、9章の予備案 R1 に替える |


### 12 透過ステッカー6種と販売ページ

| 項目 | 内容 |
|---|---|
| 見せ場 | 透過 PNG、日本語の文字入り、1枚目を参照にして画風をそろえた連作 |
| Claude の役割 | 6種の題材と文言を決め、1枚目を画風の基準として残りの5枚に渡す。透過の余白を切り落とし、6枚を HTML の販売ページ（サンプル）に組み込んで、明るい背景と暗い背景で表示を確かめる |
| 依頼文 | 「レトロ喫茶のステッカーを6種類、背景透過で作って。販売ページのサンプルも組んでみて。」 |
| 最終の解像度 | 1K（1:1）× 6 |
| 見積もり | U5 + E4 × 5 = $0.295 |

手順

1. 1枚目（画風の基準）を作る → `$W/12/s1.png`

   ```bash
   ccskill-nanobanana generate "<P12-1>" --background transparent --aspect 1:1 --output $W/12/s1
   ```

2. 残りの5枚を作る。プロンプトは共通の前文 P12-2 の後に、題材ごとの文 P12-B〜F を続ける

   ```bash
   ccskill-nanobanana generate "<P12-2 + P12-B>" --reference $W/12/s1.png --background transparent --aspect 1:1 --output $W/12/s2
   ```

3. ローカル処理
   - アルファの最小値と最大値、完全に透明な画素の割合を記録する
   - アルファ 16 未満を空とみなして余白を切り落とす
   - 6枚を並べた販売ページ（静的な HTML と CSS）を作り、明るい背景と暗い背景の2通りで撮影する

P12-1

```text
A die-cut vinyl sticker of a retro Japanese coffee-shop cream soda: a tall glass of emerald-green melon soda with a scoop of vanilla ice cream and a red cherry on top, drawn in a nostalgic flat illustration style with bold dark-brown outlines, a slightly off-register print texture and a limited palette (emerald #1FA67A, cream #FFF1D6, cherry red #D7263D, mustard #F2B544, brown #4A2C2A). Below the glass, a small cream banner with the Japanese text "クリームソーダ" in rounded brown Gothic letters. Surrounded by a thick even white die-cut contour. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

P12-2（共通の前文）

```text
Image 1 is the style master. Draw a new die-cut vinyl sticker in exactly the same illustration style, outline weight, print texture, palette, banner design and thick even white die-cut contour as image 1, but with a different subject. Do not copy the cream soda. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

| ID | 題材の文 |
|---|---|
| P12-B | `Subject: a firm custard pudding with dark caramel on top, whipped cream and a red cherry, on a small footed silver dish. Banner text: "プリン"` |
| P12-C | `Subject: a plate of Napolitan spaghetti with green pepper and sausage, with a fork resting on the plate. Banner text: "ナポリタン"` |
| P12-D | `Subject: a glass siphon coffee maker with a small flame under it. Banner text: "サイフォン珈琲"` |
| P12-E | `Subject: a stack of two thick hotcakes with a square of butter and dripping syrup. Banner text: "ホットケーキ"` |
| P12-F | `Subject: a thick slice of toast with a boiled egg in an egg cup and a small coffee cup. Banner text: "モーニング"` |

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | 応答がブロックされる | 題材の言い方を変えて作り直す |
| 2 | 輪郭に明るい縁が残る、市松模様が描かれる | プロンプトに背景を表す語がないことを確かめて作り直す |
| 3 | 2枚目以降にクリームソーダが写り込む | 前文の「Do not copy the cream soda」を題材の後にも書いて作り直す |
| 4 | 文字の誤り（「珈琲」など画数の多い字） | 作り直す。2回で直らなければ「サイフォンコーヒー」に替える |
| 5 | 6枚の画風がそろわない | そろわない1枚だけ作り直す |


### 13 文字を直せる SVG のチラシ

| 項目 | 内容 |
|---|---|
| 見せ場 | `--task svg` による、文字を編集できるレイヤー付き SVG。日本語の文言が `<text>` として入る |
| Claude の役割 | SVG の中身を読み、`<text>` の日付と料金を書き換えて翌月分を作る。配色の HEX を置き換えた色違いも作る。いずれも API を呼ばない |
| 依頼文 | 「活版印刷の体験教室のチラシを、あとで日付を直せる形式で作って。来月分も同じデザインで用意して。」 |
| 最終の解像度 | SVG と 2K 相当のプレビュー（3:4） |
| 見積もり | U4 = $0.150 |

入れる文言（曜日は Python の `datetime` で確認した）

| No | 役割 | 文言 | 翌月分への書き換え |
|---|---|---|---|
| 1 | 見出し | はじめての活版印刷 | 変えない |
| 2 | 小見出し | 名刺づくり体験教室 | 変えない |
| 3 | 日付 | 2027年5月15日（土）・16日（日） | 2027年6月19日（土）・20日（日） |
| 4 | 詳細 | 各日 10:00 / 14:00（約90分）　定員 各回6名 | 変えない |
| 5 | 料金 | 参加費 3,500円 | 変えない |

書体は Google Fonts の「Zen Old Mincho」と「Noto Sans JP」を指定する。2書体とも Google Fonts から配信されていることを 2026-12-11 に確認した。

手順

1. SVG を生成する → `$W/13/svg/` に SVG とプレビュー PNG

   ```bash
   ccskill-nanobanana generate "<P13-1>" --task svg --aspect 3:4 --output $W/13/svg
   ```

2. ローカル処理
   - SVG を読み、5つの文言が `<text>` として入っているか、`<g>` の数、埋め込まれた画像の数、ファイルの大きさを記録する
   - 日付の `<text>` を書き換えた翌月分と、朱色の HEX を別の色に置き換えた色違いを作る
   - 3種類を PNG に変換して並べる。`rsvg-convert` で指定の書体にならない場合は、Chrome（このマシンにあることを確認した）のヘッドレスモードで変換する

P13-1

```text
A layered flyer in a vertical 3:4 format with live editable text layers, for a letterpress printing workshop. Two-color print look on warm off-white paper (#F5EFE4): vermilion (#D9482B) and ink navy (#1B2A49). Clean imagery on its own layers: large overlapping circles and stripes as a geometric background in the upper half, and in the lower half a simple flat illustration of a tabletop letterpress machine, a tray of metal type and a few printed cards.

Editable text, each on its own text layer, exactly as quoted and nothing else:
- headline, large, navy, font "Zen Old Mincho" bold: "はじめての活版印刷"
- subheading, vermilion, font "Noto Sans JP" medium: "名刺づくり体験教室"
- date line, navy, font "Noto Sans JP": "2027年5月15日（土）・16日（日）"
- details line, navy, smaller, font "Noto Sans JP": "各日 10:00 / 14:00（約90分）　定員 各回6名"
- price badge, white text on a vermilion circle, font "Noto Sans JP" bold: "参加費 3,500円"
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | SVG が返らず PNG だけになる | 作り直す |
| 2 | 文言が `<text>` ではなく画像として埋め込まれる | 「live editable text layers」を文言ごとに書いて作り直す |
| 3 | 書き換えた文言が枠からはみ出す | 翌月分の日付は元と同じ文字数にしてある。はみ出したら `font-size` を調整し、調整したことをページに書く |
| 4 | SVG の容量が大きい（041 では 11MB） | SVG はリポジトリに入れず、変換した PNG と `<text>` の抜粋を載せる。500KB 以下なら SVG も `assets/` に置く |


### 14 ガラスの風鈴 — 半透明の素材

| 項目 | 内容 |
|---|---|
| 見せ場 | ガラスの部分をアルファチャンネルの半透明として出力する。どの背景に置いても背景が透けて見える |
| Claude の役割 | アルファの分布を測って半透明になっているかを数値で確かめ、3種類の背景に重ねて見せる |
| 依頼文 | 「ガラスの風鈴を、後ろが透けて見える素材として作って。」 |
| 最終の解像度 | 2K（3:4） |
| 見積もり | E5 = $0.065 |

手順

1. 生成する

   ```bash
   ccskill-nanobanana generate "<P14-1>" --background transparent --resolution 2K --aspect 3:4 --output $W/14/furin
   ```

2. ローカル処理: ガラスの部分のアルファの分布（16 以上 240 未満の画素の割合）を測る。夏空のグラデーション、作例 03 の夏の部分、濃紺の3種類の背景に重ねる

P14-1

```text
A Japanese glass wind chime (furin): a clear hand-blown glass globe painted with two small red goldfish and a few blue water lines, a thin cord, and a long pale-blue paper strip hanging below, swaying slightly. The glass is semi-transparent in the alpha channel, so that whatever is placed behind it shows through, with only its thin bright highlights, its rim and the painted goldfish clearly visible; the cord and the paper strip are opaque. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

失敗しうる点と対処

| No | 失敗しうる点 | 対処 |
|---|---|---|
| 1 | ガラスが不透明で返る（半透明で返った報告と、不透明だった報告の両方がある） | 「semi-transparent in the alpha channel」を先頭に移して作り直す |
| 2 | 2回作り直しても半透明にならない | 題材をシャボン玉に替える。それでも不透明なら、この作例を外す |
| 3 | 応答がブロックされる | 言い方を変えて作り直す |


## 4. 費用

| No | 作例 | 内訳 | 見積もり | API の呼び出し |
|---|---|---|---|---|
| 01 | 和菓子の比較 | U2 × 2 | $0.112 | 2回 |
| 02 | 8K の探し絵 | E1 × 2 + E2 + E7 | $0.575 | 4回 |
| 03 | 四季の絵巻 | E1 × 2 + E6 | $0.280 | 3回 |
| 04 | 縦書きポスター | U6 × 2 | $0.118 | 2回 |
| 05 | 図解 | E1 × 2 | $0.160 | 2回 |
| 06 | ラッコの設定画と4場面 | E1 × 2 + E2 × 4 | $0.420 | 6回 |
| 07 | HAMANONE | U1 + U2 + E2 × 5 + E3 + E6 | $0.625 | 9回 |
| 08 | 花屋のポスター | U2 × 2 + E8 + E2 + E7 | $0.827 | 5回 |
| 09 | 視差アニメーション | U1 × 2 + U3 | $0.288 | 3回 |
| 10 | 模様替え | U2 + E2 × 3 | $0.251 | 4回 |
| 11 | 間取り図 | E3 × 2 | $0.170 | 2回 |
| 12 | ステッカー | U5 + E4 × 5 | $0.295 | 6回 |
| 13 | SVG のチラシ | U4 | $0.150 | 1回 |
| 14 | 風鈴 | E5 | $0.065 | 1回 |
| | 合計 | | $4.336 | 50回 |

- 見積もりの合計は約 $4.34 で、企画の上限 $14 を下回る。候補を2枚作って選ぶ分と、02 の描き足し1回は含めた。それ以外の作り直しは含めていない
- 合計のうち実測の単価によるものは $0.98、推定の単価によるものは $3.36 である。推定が大きく外れるとすれば、思考のトークン数が多い `--thinking high` の呼び出しである（041 のレイヤー分解では、1回目が 3,186、2回目が 8,482 トークンだった）
- 作り直しを「1つの手順につき2回まで」とすると、全手順を上限まで作り直しても約 $13.0（$4.336 の3倍）で、ユーザが決めた上限 $20 に届かない


## 5. 既存の10点の扱い

提案は「作例ページからは10点とも外し、新しい14点に置き換える。ただし新しい作例がそろうまでは外さない」である。

| No | 既存の作例 | 見せていた機能 | 同じ機能を見せる新しい作例 |
|---|---|---|---|
| 01 | 室内の写真 | 基本の生成 | 01、10 |
| 02 | ロケットのステッカー | 透過 PNG | 12、14 |
| 03 | パン屋のアイソメトリック | イラスト、`--thinking minimal` | 02、11 |
| 04 | ジャズのポスター | SVG | 13 |
| 05 | 京都のポスター | 日本語の文字 | 04、05 |
| 06 | 棚田の 8K | 8K | 02、08 |
| 07 | レイヤー分解 | レイヤー分解 | 08、09 |
| 08 | マグの差し替え | マスク編集 | 02、08 |
| 09 | 拡大の比較 | 拡大 | 02、03、07、08 |
| 10 | 8K の等倍 | 8K の細部 | 02、08 |

理由

- 既存の10点は動作確認の副産物で、題材が1つの室内写真に偏っている。10 の等倍表示は木の葉の細部が平坦に見え（041 の記録も「細部はやや平坦」）、「実力を見せる」目的に合わない
- 10点で得た実測値は `guides/prompting-nb3.md` の [T] と `041.md` に残っており、ページから外しても記録は失われない
- 新旧を同じページに並べると、作例の番号が2系統になり、後から番号で指定しにくい

進め方

- 新しい作例が失敗して、ある機能の作例が欠けた場合は、その機能の既存の作例だけを残す
- `--thinking minimal` を名指しで見せる作例は新しい14点にない。必要なら 02 の候補づくりを minimal と high の比較にできる
- 画像ファイル（`assets/nb3-examples/`）を削除するか残すかは、ページを作り替える時にユーザに確認する。新しい画像は `assets/nb3-showcase/` に置く


## 6. 生成の進め方

### 6.1 準備

1. `ccskill-nanobanana doctor` で環境を確認する
2. 計測用ラッパーとプロンプトのファイルを `.claude/issues/044/` に置く。ラッパーには、呼び出しごとの費用の計算と累計の表示を加える
3. 作業フォルダとギャラリーの切り替えを設定する（2.1）

### 6.2 順番

| 段階 | 作例と手順 | ねらい |
|---|---|---|
| 1 | 01、03 の手順1〜2、04、05 | 単発で安い作例から始め、ラッパーの費用の記録が見積もりと合うかを確かめる |
| 2 | 06、12、13、14 | 参照画像・透過・SVG の作例 |
| 3 | 10、11、09 | 描き込み・下絵・レイヤー分解（1K） |
| 4 | 07 の手順1〜6、08 の手順1〜5、02 の手順1〜3 | 手順の多い作例。高額な拡大の手前まで進める |
| 5 | 02・08 の 8K、07・03 の 4K への拡大 | 元の画像を確定してから、最後に拡大する（公式ガイドの習慣4） |
| 6 | ローカル処理の仕上げ、縮小と圧縮、一覧の作成 | ページに載せる画像をそろえる |

段階ごとに費用の累計を作業記録に書く。次の呼び出しで累計が $20 を超える場合は、その呼び出しをせずに止めて報告する。累計が $14 に達した時点でも一度報告する。

### 6.3 作り直しの基準

| No | 状態 | 判断 |
|---|---|---|
| 1 | 画像内の文言に誤字・脱字・余分な文字がある | 必ず直す（部分修正または作り直し） |
| 2 | 各作例の確認項目（02 の12場面、06 の持ち物、07 のラベル、11 の部屋の配置）を満たさない | 各作例の表の対処に従う |
| 3 | 指定と違うが作例として成立する（書体、HEX の色の差、左右の反転） | 作り直さず、ページに結果を書く |
| 4 | 実在の人物・ブランド・既存の作品のキャラクターに似て見える | 載せない。題材を変えて作り直す |
| 5 | 1つの手順で2回作り直しても基準を満たさない | 各作例の表の代わりの案に切り替える。案がなければその作例を外し、9章の予備案に替える |

### 6.4 画像の選び方

- 候補が2枚あるときは、両方を等倍の切り出しまで見て、確認項目を満たす数が多い方を選ぶ。同数なら構図が明快な方を選ぶ。選んだ理由を作業記録に1行で残す
- 01 の比較は選び直しをしない（01 の No.3）
- 採用しなかった候補と作り直しの回数も記録に残し、ページの「費用と API の呼び出し回数」に反映する
- 生成が終わったら、14点の一覧（縮小した画像と、確認項目の結果）をユーザに見せ、ページの作成に進んでよいかを確認する
- 画像はすべて目視で確認する（`deliverable-check` スキルに従う）

### 6.5 ページに載せる画像

- 幅 1200px 以下の JPEG に縮小し、既存の作例と同じく1枚 270KB 以下を目安にする
- 透過の作例は、市松模様や色のついた背景に重ねた画像にする
- 8K・4K の元画像（041 の 8K は 45MB）はリポジトリに入れない


## 7. ユーザに決めてほしいこと

| No | 内容 | 推奨 | 理由 |
|---|---|---|---|
| 1 | 既存の10点の扱い | ページから外して置き換える（5章） | 5章のとおり |
| 2 | 09 のアニメーション GIF を載せるか（この1点だけ 270KB の目安を超え、3MB 以下になる） | 載せる | レイヤーが別々に動くことを静止画より直接に示せる |
| 3 | 07 の韓国語版・中国語版を載せるか | 「Claude による翻訳」と書いた上で載せる | 多言語化は Claude の役割がはっきり出る。ただし訳文と文字の確認は Claude だけで、母語話者の確認はない。確認を重く見るなら英語版だけにする |
| 4 | 架空の商品名「HAMANONE」でよいか | この名前で進める | Web 検索2回で同名の飲料は見つからなかった |
| 5 | 生成した画像をユーザ共通のギャラリーに入れるか | 入れない（作業フォルダに隔離） | 候補や途中の画像が 50回分以上入るため。041 と同じ扱い |


## 8. 起票候補

| No | 内容 | 根拠 |
|---|---|---|
| 1 | 費用とトークン数をメタデータに記録する。現状は記録がなく、計測のたびにラッパーを複製している | `generate_image.py` の `build_metadata` に usage の項目がない。041 と 044 で同じラッパーが必要になる |
| 2 | `--reference` があり `--resolution` を省いたとき、1K を送らずに API に任せるかを検討する | 現状は 1K を送るため、2K の画像を編集すると 1K になる。公式は、小さな編集では解像度を指定せず元の解像度を保つ使い方を案内している（`034/02-research-prompting-official.md` の 3.4） |
| 3 | 作例づくりで得た結果を `guides/prompting-nb3.md` に反映する（縦書き、8:1 の画素数、2K のレイヤー分解の費用、2K の画像へのマスク編集、図面からの生成、半透明） | いずれもこの CLI での実測がまだない |
| 4 | `assets/capability-survey/pro-comparison/` の2枚（合計 約 6.6MB）の扱いを決める | どのページからも参照されていない（044.md の現状） |
| 5 | 07 の韓国語・中国語の訳文を母語話者が確認する | 7章 No.3 |


## 9. 予備の作例案

14点のどれかを外すことになった場合に替える案。費用は推定。

| No | 案 | 見せ場 | 見積もり |
|---|---|---|---|
| R1 | アプリのアイコン9種を透過で作り、HTML の画面に組み込む | 透過 PNG の連作と、実装への組み込み | 約 $0.45 |
| R2 | 家具6点を別々に作り、6点すべてを参照にして1つの部屋を組む | 複数の参照画像（物体は最大10点）の忠実度 | 約 $0.35 |
| R3 | 屋台の品書きを日本語で作り、英語版に差し替える | 日本語の文字組みと多言語化 | 約 $0.13 |
