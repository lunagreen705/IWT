# IWT Editor 0.1｜B18 劇本草稿工作台

這是 B 組的第一個離線編輯器原型，**不是正式劇本的取代品，也不是完整 Ren’Py IDE**。

## 使用

1. 下載完整倉庫或此目錄，保留 `index.html`、`style.css`、`core.js`、`app.js` 同一層。直接在桌面瀏覽器開啟 `index.html`；不用伺服器、登入或網路。
2. 新增場次、台詞，選擇角色／旁白；以唯一英文 ID 管理去向。可設定直達下一場、選項分支或收尾。
3. 「從入口試讀」讀完台詞、選擇去向。這是草稿閱讀預覽，不代表正式遊戲構圖或播放演出。
4. 「匯出草稿」產生 JSON（可再次載入）。未完成草稿也可儲存；瀏覽器不自動覆蓋既有檔案。
5. 自動檢查出現錯誤時不可匯出 Ren’Py；不可達與無法收尾循環列為警告。輸出是獨立、可審核的 `iwt_editor_draft.rpy`。不會修改 `game/` 或 `writing/`。

## 輸出限制

- 生成物使用 `iwt_editor_entry` 入口及 `iwt_ed_` 前綴。不替換正式 `start`，只在總監核准後另行接入。以 Ren’Py Lint 與實際試玩確認後，才可用作故事製作。
- JSON schema=1：`title`、`entry`、`scenes`；每場 `id`、`title`、`lines`（speaker/text）、`choices`（text/target）、`next`。沒有選項且未填下一場即 `return`。
- 第一版只輸出獨立普通 Character 台詞及 menu/jump，尚未整合 IWT 專用 DOS 對話 UI、原稿格式、場景圖、差分、動作、音效、條件、留痕或存讀。不要把草稿當成正式章節；不會自動生成劇情。
- 自動檢查並非完整流程證明：圖上無收尾的循環可以是作者有意安排。警告需由總監審核。文本轉義不等於引擎 Lint。

## 驗收

- `node tools/test_editor.cjs`：無外部依賴的資料檢查、轉義、分支、匯出及 JSON 往返回歸。
- `python tools/test_editor_browser.py`：選用的 Chromium/Playwright 離線瀏覽器煙霧測試；需先準備可用的 Chromium，必要時用 `CHROMIUM_PATH` 指定執行檔。
- `python3 tools/verify.py`：沿用整倉庫交接與原稿驗證。完成真正接入後，另跑 Ren’Py Lint 和桌面測試。

[八大類開發路線](../docs/b-engineering-roadmap.md) · [目前交接](../HANDOFF.md)
