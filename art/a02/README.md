# A02｜原始素材合併

2026-12-29 · IWT 0.11-study · 原附件 IWT-A02.zip

## 原始編輯檔

- [A01 六份 PSD](source/A01/) · [A02 六份 PSD](source/A02/)：每份 1024 × 1536 RGBA、10 個點陣圖層（完整挖空臉部的身體加九個互斥臉層）。保留原始 PSD，未重存或轉格式。這些是歷史 A01/A02，並非 A06 修整後的圖層。
- [Sprites 工具](../sprites/review.html)與[兩組原圖層](../sprites/README.md)：6 人 × 2 組 × 9 表情，共 108 組。若瀏覽器不允許本機 Canvas 匯出，可開本機伺服器，方式見[合併說明](../source-import.md)。
- [角色座標](cast.json)與[六套主場框特效](effects/atlas.json)：1280 × 188，原點 (0,532)；含角色靜態替代圖，避免與既有程式框、游標重疊。
- [彩窗](glass/)：五人各有色片、光暈，加一張無色鉛條；色片 800 × 920，合成時等比縮到 400 × 460。[疊層試片](reference/glass_layers.png)。
- [特效原始碼](source/fx/)：hostfx.cjs、glass.cjs。從本目錄執行，依賴 Node 的 sharp 及 @napi-rs/canvas；只在副本重新輸出。原 PNG 無需安裝工具即可用於審稿。
- [新增三個音效](audio/levels.json)：銀錶、鉚釘、茶杯（WAV／OGG 各一）。[原試片 cue](audio/cues.json)為舊片秒數，非正式遊戲事件。
- [W-17 原圖](props/sheet_w17_old.png)／[修訂圖](props/sheet_w17_new.png)，兩張 SVG 原稿同存；[疊合校樣](reference/W17.png)。正式答案／命中區不更動。
- [六張 CG 原畫](CG/) · [三張背景](backgrounds/) · [標題向量與主視覺](title/)（保留 Noto OFL 授權檔）。

[音效／特效試看](../source-preview.html) · [來源檔案雜湊](../source-import.json) · [正式素材清單](../../docs/assets.csv)

原始包的扳手、夜裝足部及未選表情作歷史可編輯參考保存，不是遊戲核准版本。初版試片與 A06 修整版畫風不同。正式發行與使用權尚待審，所有新入庫資料留在 art/，不改引擎白名單。
