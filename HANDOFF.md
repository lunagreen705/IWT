# 《我也想知道》開發交接

I Wonder, Too（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.7-study

- 更新日期：2026-12-28
- 本版變更：A 組統籌創意、美術與聲音，B 組負責遊戲開發與技術。完成首輪引擎盤點、模組規格、開場事件表及視聽清單檢查工具。雙重標題都公開，取消重啟換名。遊戲程式與原稿維持原版。
- 測試結果：核對 22 個檔案、13 項開場需求（含候選配樂）與 6 個事件。清單檢查、74 行開場、交接測試、倉庫驗證及兩組橫直版 Canvas 測試通過。
- 未完成：A 組三份創作規範待接手。正式主選單、存讀檔、設定、長廊演出、聲音、檢索與留痕未整合。15 分鐘為試玩目標。未跑 Ren’Py Lint、實機、手機觸控或盲測。
- 下一步：A 組核對 04-B 分鏡、原創音樂和聲音規格。B 組按 B1 建立正式選單、存讀檔和設定，使用現有試演與靜音驗證。

## 雙組並行任務

| 團隊 | 狀態 | 當前任務 | 交付物 | 驗收條件 |
| --- | --- | --- | --- | --- |
| A 創意內容製作 | 進行中 | 接續[圖錄](art/README.md)、[介面設計](docs/interface.md)與[試玩分段](docs/play.md#15-分鐘試玩)，依 04-B 事件逐項審圖、排配樂與音效。 | `docs/art-direction.md`、`docs/music-direction.md`、`docs/sound-direction.md` 及[視聽清單](docs/assets.csv) | 區分完成、需修正與未製作。每場有畫面、音樂進退或留白、環境音及單次音效。拱窗初現透明，只響一次玻璃聲。 |
| B 遊戲開發與技術 | 進行中 | 已盤點引擎、拆分模組、建立清單檢查工具。接續 B1，將讀稿入口與正式遊戲狀態分開。 | [技術規格](docs/engineering.md)、[清單檢查](tools/check_assets.py)，後續在 `game/` 實作 | 素材 ID 唯一，路徑與 PNG 尺寸能核對。B1 驗收新局、空存檔、讀回原頁與文字設定，三個試演入口可返回。 |

兩組沿用既有製作進度。本輪清單底稿由 B 組建立，A 組可直接接手審核。A 依原稿分鏡，B 用現有素材驗證，彼此不必等待。合併前逐項保留對方進度，每次更動都在同一筆提交更新本檔。[歷次交接](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md)

後續文字校對保留[六種試句](docs/play.md#同一個選擇)與[舊翼知情表](docs/relationships.md#熄燈後的舊翼)。檢查維拉的口氣與洛朗在重讀時才聽得出的伏筆。

## 接手先讀

- **人物**　[六人檔案](docs/world-and-cast.md) · [人物關係](docs/relationships.md) · [諾拉](docs/protagonist.md) · [史坦因姊妹](docs/stein.md)。01 諾拉與 02 維拉同讀檔案檢索與系統編目科。03 米拉的學籍仍是提案。04 洛朗記得諾拉遺忘的往事。05 基甸與維拉另有私交。06 奧蕾莉亞無條件地愛諾拉，橙紫覆寫與對決等暗線仍是提案。
- **開場**　[04-B 原稿](writing/opening-04-b.txt) 含五段畫面、四行終端文字和 70 段獨白，合併連續提示後共 72 次閱讀。保留「快到連自己都來備忘」等原句，疑點交作者決定。[舊稿](writing/drafts/opening-05.md) 的朋友未指定為五人之一。
- **介面**　[六人試演](web/cast.html) 按 1～6 選主場，T 看轉折，R 重設。覆寫示例未列入劇本。[主場、留痕與情緒](docs/interface.md) 各自控制。〈頁邊〉獨立於主線。02 的綠線與 03 的紅框都能配第七句的琥珀字，七句全程不自動微震。[0.7 互動版](web/07.html) · [28 秒短片](art/stein.mp4) · [0.6 顯色](web/06.html) · [顯色短片](art/point-line-plane.mp4)。
- **素材**　[圖錄](art/README.md) 有姊妹各八格表情，程式索引 0～7 對應畫面 01～08。四版早期 Ren’Py 專案與歷史網頁分開保存。IWT-Expressions.pdf、IWT-Sprites.zip、IWT-0.5.zip 是舊附件。IWT-Writer.zip、IWT-Story.docx 未合併。整合前核對 game/story/ 與 local/ 同名副本，避免帶入私人稿或覆蓋 04-B。

## 驗收與交付

1. 先核對 [main](https://github.com/lunagreen705/IWT/tree/main)、最新提交與未合併 PR。見 [README](README.md)、[開發規則](AGENTS.md)、[製作說明](docs/development.md)。
2. 交付前跑 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`。提交後改用這批變更之前的提交作基準。檢查交接可另跑 `python3 tools/test_handoff.py`。推送後核對主分支、短碼和交接內容。
3. 開場修改後用 `python3 tools/build_opening.py` 重建[閱讀版](writing/opening.md)和[引擎稿](game/opening.rpy)，加 `--check` 校對。顯色句同步到 [cues.js](web/ink/cues.js)。
4. 已安裝 `@napi-rs/canvas` 時，用 `node tools/test_cast.cjs` 和 `node tools/test_stein.cjs` 回測橫直版。引擎端待跑 Lint，以三種主場各試讀〈頁邊〉，核對第七句、游標、回退及遮字。
