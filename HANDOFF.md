# 《我也想知道》開發交接

I Wonder, Too（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.7-study

- 更新日期：2026-12-28
- 本版變更：確定 02 維拉與 03 米拉的身分、三組關係、DOS 代碼與彩窗。新增主場試演與 28 秒短片。Ren’Py 可在〈頁邊〉選擇原版、綠線或紅框。網頁另提供窗紋草圖、手動試震與 01 留痕比較。保留原有七句對話和 04-B 原稿。
- 測試結果：開場同步、tools/verify.py 及升版前後交接比對通過。Node Canvas 測過倉庫網頁和離線匯出檔的橫直版、兩種主場各七句、四段獨白、綠線留存、紅框邊界、窗紋、翻頁與減少動態。另回測 0.6 的 12 句。短片為 1280 × 720、30 fps、848 格。
- 未完成：未執行 Ren’Py 8 Lint、引擎試讀或手機實機測試。網頁的手動試震、留痕與窗紋比較尚未接入引擎。長廊分鏡、環境音與第一章正文待製作。IWT-Writer.zip 及 IWT-Story.docx 仍為獨立舊版，未合併。
- 下一步：在 Ren’Py 8 先跑 Lint，再以三種主場各試讀〈頁邊〉。檢查第七句、游標與回退，確認框線不遮字。由作者決定主場安排和 01 初次染色的時機。

[開發規則](AGENTS.md) · [主分支](https://github.com/lunagreen705/IWT/tree/main) · [交接歷史](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md)

## 接手資訊

> 你接手《我也想知道》的遊戲製作。作者主導故事。先核對 lunagreen705/IWT 的 main、近期提交和未合併 PR，讀 README.md、AGENTS.md 及 docs/development.md。分清已整合內容、獨立試作、尚未實測項目與作者留白。

- **身份與關係**　[01「我」](docs/protagonist.md) 是國立高等工業預科學院的女性寄宿生。她想當第一個發現的人，也樂意做第二個點頭的人。五位主要人物中，02 維拉・史坦因是 01 的同學，03 米拉・史坦因是她妹妹。04～06 留白。詳見[史坦因姊妹與三組關係](docs/stein.md)。初始透明的窗格隨關係逐漸染色。詳見[學院與人物](docs/world-and-cast.md)。
- **現行開場**　[04-B 原稿](writing/opening-04-b.txt) 有五段畫面。四行終端文字與 70 段獨白合計 74 行，合併連續提示後為 72 次閱讀。保留作者原文，含「快到連自己都來備忘」。文字疑點交作者決定。上版 126 段見[歷史稿](writing/drafts/opening-05.md)。
- **畫面**　[介面說明](docs/interface.md) 區分當下的情緒色與長期關係的彩窗。主專案用透明圖集配合引擎文字。[0.7 互動版](web/07.html) 與 [短片](art/stein.mp4) 試看人物色。02 的綠線和 03 的紅框可與第七句的琥珀色並存。主場獨立於發言人。米拉捨不得操控維拉，七句全程沒有自動試震。〈頁邊〉獨立於主線。保留 [0.6 互動版](web/06.html) 與 [情緒顯色短片](art/point-line-plane.mp4)。
- **既有內容**　[圖錄](art/README.md) 保留姊妹每人三張圖集與八格表情。程式索引 0～7 對應畫面 01～08。四版早期 Ren’Py 專案與六份早期網頁分開保存。IWT-Expressions.pdf、IWT-Sprites.zip、IWT-0.5.zip 為舊版附件。

## 驗收與後續

1. 執行 `python3 tools/build_opening.py --check` 及 `python3 tools/verify.py`。升版時用 `--base` 指定升版前的 Git 提交，核對交接與摘要。檢查包括 04-B、〈頁邊〉、三張透明圖集、姊妹頭像與歷版素材。詳見[製作說明](docs/development.md)。
2. [閱讀版](writing/opening.md) 和 [引擎稿](game/opening.rpy) 由原稿重建。編輯原稿後執行 `python3 tools/build_opening.py`。顯色句須與 [web/ink/cues.js](web/ink/cues.js) 相符。
3. 維拉的分科、米拉的年齡與學籍、米拉會在 01 的介面留下什麼、04～06 和各段感情走向仍待作者決定。舊稿中蒐集重寫字的朋友未被指定為五人之一。
4. 執行 `node tools/test_stein.cjs` 可檢查兩種畫幅的主場與留痕。需可載入 `@napi-rs/canvas`。詳見[試演入口](web/index.html)。
5. 若未來整合 IWT-Writer.zip，先核對其 game/story/ 與 local/ 同名副本讀取機制。避免帶入私人試讀稿或覆蓋 04-B。

每版在同一次提交更新本頁五個欄位，使用台北日期。推送後另核對遠端分支、提交和交接內容。
