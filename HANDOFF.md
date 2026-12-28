# 《我也想知道》開發交接

I Wonder, Too（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.7-study

- 更新日期：2026-12-28
- 本版變更：同步六人檔案、15 組關係的設定進度、DOS 主場與彩窗對照圖。新增每次變更的交接與雙組並行檢查。遊戲程式、04-B 原稿和〈頁邊〉七句維持原版。
- 測試結果：開場 74 行同步、倉庫驗證、交接基準比對與四項交接測試通過。六人代碼、15 組配對與 SVG 已核對。0.7 網頁橫直版通過姊妹兩種主場、四段留痕、微震與減少動態測試。
- 未完成：尚未執行 Ren’Py 8 Lint、引擎試讀或手機實機測試。04～06 目前只有介面設計。網頁的手動試震、留痕與窗紋比較尚未接入引擎。長廊演出、聲音與第一章正文待製作。
- 下一步：編劇組接續核對錯誤代碼 09 與舊翼相遇的時序。介面組依洛朗與基甸的靜態圖樣試做動態，兩組可分開推進。

## 雙組並行任務

| 團隊 | 狀態 | 當前任務 | 交付物 | 驗收條件 |
| --- | --- | --- | --- | --- |
| A 編劇與設定 | 進行中 | 整理 04-B 與共犯相遇的連戲。已分出宵禁前後，接著對照兩人的視角，標出哪些細節能讓「我」直接敘述。 | [共犯的起點](docs/relationships.md#共犯的起點) 的時序與知情表 | 三個時點各列兩人所知，諾拉未見的事情另標。第一章先遇到誰仍留白。 |
| B 介面與美術 | 進行中 | 製作 04、05 主場。已完成[構圖](art/dos-cast.svg)，接著試做告辭倒數與折線驟停。 | 依[動效節點](docs/interface.md#動效節點) 製作獨立網頁試演，放在 `web/` | 可分別觸發兩種轉折。藍色倒數按秒更新，黃色折線停穩後無重影。減少動態時仍看得出狀態，框線不遮字。 |

兩組各用現有資料開工。A 組只動關係稿，B 組用標註文字試畫面，無需等新劇本。交付時合併兩組進度，保留未定事項。每次變更都更新本檔，[歷次交接](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md) 可逐次回查。

## 接手先讀

- **人物**　[六人檔案](docs/world-and-cast.md) · [人物關係](docs/relationships.md) · [諾拉](docs/protagonist.md) · [史坦因姊妹](docs/stein.md)。01 諾拉與 02 維拉同讀檔案檢索與系統編目科。03 米拉的學籍仍是提案。04 洛朗記得諾拉遺忘的往事。05 基甸與維拉另有私交。06 奧蕾莉亞無條件地愛諾拉，橙紫覆寫與對決等暗線仍是提案。
- **開場**　[04-B 原稿](writing/opening-04-b.txt) 含五段畫面、四行終端文字和 70 段獨白，合併連續提示後共 72 次閱讀。保留「快到連自己都來備忘」等原句，疑點交作者決定。[舊稿](writing/drafts/opening-05.md) 的朋友未指定為五人之一。
- **介面**　[主場、留痕與情緒](docs/interface.md) 各自控制。〈頁邊〉獨立於主線。02 的綠線與 03 的紅框都能配第七句的琥珀字，七句全程不自動微震。[0.7 互動版](web/07.html) · [28 秒短片](art/stein.mp4) · [0.6 顯色](web/06.html) · [顯色短片](art/point-line-plane.mp4)。
- **素材**　[圖錄](art/README.md) 有姊妹各八格表情，程式索引 0～7 對應畫面 01～08。四版早期 Ren’Py 專案與歷史網頁分開保存。IWT-Expressions.pdf、IWT-Sprites.zip、IWT-0.5.zip 是舊附件。IWT-Writer.zip、IWT-Story.docx 未合併。整合前核對 game/story/ 與 local/ 同名副本，避免帶入私人稿或覆蓋 04-B。

## 驗收與交付

1. 先核對 [main](https://github.com/lunagreen705/IWT/tree/main)、最新提交與未合併 PR。見 [README](README.md)、[開發規則](AGENTS.md)、[製作說明](docs/development.md)。
2. 交付前跑 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`。提交後改用這批變更之前的提交作基準。檢查交接可另跑 `python3 tools/test_handoff.py`。推送後核對主分支、短碼和交接內容。
3. 開場修改後用 `python3 tools/build_opening.py` 重建[閱讀版](writing/opening.md)和[引擎稿](game/opening.rpy)，加 `--check` 校對。顯色句同步到 [cues.js](web/ink/cues.js)。
4. 已安裝 `@napi-rs/canvas` 時，用 `node tools/test_stein.cjs` 回測橫直版。引擎端待跑 Lint，以三種主場各試讀〈頁邊〉，核對第七句、游標、回退及遮字。
