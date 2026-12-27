# 《我也想知道》開發交接

I Wonder, Too（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.6-study

- 更新日期：2026-12-28
- 本版變更：統一新片名、01 女性寄宿生人設與學院設定。主專案改讀 04-B 原稿，保留 0.5 舊稿。開場兩句及〈頁邊〉第七句加入點線面動效，可切回純字色。新增網頁試演、無聲短片及第一章無色窗紋扉頁。
- 測試結果：開場同步及 tools/verify.py 通過，含升版前後交接比較。另核對 74 行文字、字型涵蓋、86 格動畫取景與最後一格停留。Node Canvas 橫直式 12 句、顯色比較、窗景切換、重播、自動翻頁與減少動態測試通過。
- 未完成：未在 Ren’Py 8 引擎或手機實機試讀。長廊等分鏡、環境音與第一章正文未製作。IWT-Writer.zip 及 IWT-Story.docx 仍為舊版獨立交付物，未納入此版。
- 下一步：用 Ren’Py 8 執行 Lint，試讀 01、02 的兩種顯色模式，特別檢查句號圓心、四個「好奇」的字距與快速翻頁。確認 03 的八種表情及返回目錄。

[開發規則](AGENTS.md) · [主分支](https://github.com/lunagreen705/IWT/tree/main) · [交接歷史](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md)

## 接手資訊

> 你接手《我也想知道》的遊戲製作。作者主導故事。先核對 lunagreen705/IWT 的 main、近期提交和未合併 PR，讀 README.md、AGENTS.md 及 docs/development.md。分清已整合內容、獨立試作、尚未實測項目與作者留白。

- **身份與關係**　[01「我」](docs/protagonist.md) 是國立高等工業預科學院的女性寄宿生。她想當第一個發現的人，也樂意做第二個點頭的人。02～06 共五人，已知姊妹，個別編號未定。初始透明的窗格隨關係逐漸染色。詳見[學院與人物](docs/world-and-cast.md)。
- **現行開場**　[04-B 原稿](writing/opening-04-b.txt) 有五段畫面。四行終端文字與 70 段獨白合計 74 行，合併連續提示後為 72 次閱讀。保留作者原文，含「快到連自己都來備忘」。文字疑點交作者決定。上版 126 段見[歷史稿](writing/drafts/opening-05.md)。
- **畫面**　[介面說明](docs/interface.md) 區分當下的情緒色與長期關係的彩窗。主專案用透明圖集配合引擎文字。橫直式 [互動版](web/06.html) 與 [短片](art/point-line-plane.mp4) 保留試演構圖。〈頁邊〉獨立於主線，沒有替 02～06 指定人物色。
- **既有內容**　[圖錄](art/README.md) 保留姊妹每人三張圖集與八格表情。程式索引 0～7 對應畫面 01～08。四版早期 Ren’Py 專案與五份舊網頁分開保存。IWT-Expressions.pdf、IWT-Sprites.zip、IWT-0.5.zip 為舊版附件。

## 驗收與後續

1. 執行 `python3 tools/build_opening.py --check` 及 `python3 tools/verify.py`。升版時用 `--base` 指定升版前的 Git 提交，核對交接與摘要。檢查包括 04-B、〈頁邊〉、三張透明圖集、姊妹頭像與歷版素材。詳見[製作說明](docs/development.md)。
2. [閱讀版](writing/opening.md) 和 [引擎稿](game/opening.rpy) 由原稿重建。編輯原稿後執行 `python3 tools/build_opening.py`。顯色句須與 [web/ink/cues.js](web/ink/cues.js) 相符。
3. 個別人物的名字、年級、分科、配色與感情走向留給作者。舊稿中蒐集重寫字的朋友未被指定為五人之一。
4. 若未來整合 IWT-Writer.zip，先核對其 game/story/ 與 local/ 同名副本讀取機制。避免帶入私人試讀稿或覆蓋 04-B。

每版在同一次提交更新本頁五個欄位，使用台北日期。推送後另核對遠端分支、提交和交接內容。
