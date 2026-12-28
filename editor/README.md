# IWT Editor 0.2｜劇本、素材與構圖工作台

這是 B 組的離線編輯器原型，**不是正式劇本的取代品，也不是完整 Ren’Py IDE**。

## B18 劇本草稿工作台

1. 下載完整倉庫或此目錄，保留 `index.html`、`style.css`、`core.js`、`app.js` 同一層。直接在桌面瀏覽器開啟 `index.html`；不用伺服器、登入或網路。
2. 新增場次、台詞，選擇角色／旁白；以唯一英文 ID 管理去向。可設定直達下一場、選項分支或收尾。
3. 「從入口試讀」讀完台詞、選擇去向。這是草稿閱讀預覽，不代表正式遊戲構圖或播放演出。
4. 「匯出草稿」產生 JSON（可再次載入）。未完成草稿也可儲存；瀏覽器不自動覆蓋既有檔案。
5. 自動檢查出現錯誤時不可匯出 Ren’Py；不可達與無法收尾循環列為警告。輸出是獨立、可審核的 `iwt_editor_draft.rpy`。不會修改 `game/` 或 `writing/`。

## B19 素材與構圖工作台

從劇本工作台點「素材與構圖工作台」，或直接開啟 `assets.html`。選擇完整 IWT 倉庫資料夾（用支援資料夾選取的 Chrome／Edge 等桌面瀏覽器）。只能讀取所選資料夾內的 `docs/assets.csv` 及選擇的圖片，不上傳或寫回檔案。

- 素材庫依 ID、類別、審核、用途及文字篩選，顯示路徑、規格、備註和缺檔狀態；引擎是否可用仍以清單為準。
- 選擇背景或單張透明角色 PNG，放入 1280×720 預覽。合版表情圖集只供瀏覽，不作單張角色。
- 自動量測 alpha ≥ 24 的可見範圍，使用最低 2% 區域計算腳底中線；以可見高度等比例縮放，不修改原圖。可手動調整腳底 X/Y、畫面像素高度、來源圖腳底偏移及圖層順序；支援拖曳。對話安全區 188 px 可開關。
- 六人同框採相同可見高度與同腳底基準，便於檢查畫風與比例；不是總監核定身高，也不使用預覽數值覆寫設定。
- 構圖 JSON 只存素材 ID、畫面位置、腳底、可見高度、偏移及順序，不存本機路徑或圖檔。可載入並修改；PNG 預覽為 1280×720、標註 DRAFT，供總監審視。
- 候選、參考與定稿待接入圖片可見，但不得直接當正式引擎素材；缺失的本機檔案或清單 ID 會阻止輸出預覽。正式接入另循 A/B 組流程。

`asset-core.js` 是獨立資料與構圖計算模組；IWT 專屬六人預設留在介面層，日後其他遊戲可沿用清單與座標介面。B19 構圖 JSON 尚未與 B18 劇本 JSON 或引擎演出綁定；下一階段 B20 才處理分鏡、音畫時間軸及正式介面預覽。

## 輸出限制

- 生成物使用 `iwt_editor_entry` 入口及 `iwt_ed_` 前綴。不替換正式 `start`，只在總監核准後另行接入。以 Ren’Py Lint 與實際試玩確認後，才可用作故事製作。
- JSON schema=1：`title`、`entry`、`scenes`；每場 `id`、`title`、`lines`（speaker/text）、`choices`（text/target）、`next`。沒有選項且未填下一場即 `return`。
- 劇本工作台只輸出獨立普通 Character 台詞及 menu/jump，尚未整合 IWT 專用 DOS 對話 UI、原稿格式、場景圖、差分、動作、音效、條件、留痕或存讀。不要把草稿當成正式章節；不會自動生成劇情。
- 自動檢查並非完整流程證明：圖上無收尾的循環可以是作者有意安排。警告需由總監審核。文本轉義不等於引擎 Lint。

## 驗收

2026-12-29：B18、B19 Node 及 Chromium 離線煙霧測試通過；另核對六張原圖 Git blob 後，以現行 60 項清單載入六人、拖曳並輸出 1280×720 PNG。測試只使用六張原圖的本機試驗目錄，未驗證完整素材庫、Windows 實體螢幕或 Ren’Py 接入。

- `node tools/test_editor.cjs`：無外部依賴的資料檢查、轉義、分支、匯出及 JSON 往返回歸。
- `node tools/test_asset_editor.cjs`：核對現行素材清單、CSV、相對路徑、審核邊界、alpha 腳底定位、構圖 JSON。
- `python tools/test_asset_editor_browser.py`：選用的 B19 資料夾、圖層、PNG 匯出及重新載入測試（需要 Chromium／Playwright）。
- `python tools/test_editor_browser.py`：選用的 Chromium/Playwright 離線瀏覽器煙霧測試；需先準備可用的 Chromium，必要時用 `CHROMIUM_PATH` 指定執行檔。
- `python3 tools/verify.py`：沿用整倉庫交接與原稿驗證。完成真正接入後，另跑 Ren’Py Lint 和桌面測試。

[八大類開發路線](../docs/b-engineering-roadmap.md) · [目前交接](../HANDOFF.md)
