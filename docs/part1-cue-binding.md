# 第一部演出綁定台｜零 AI 操作手冊

直接以 Chrome／Edge 開啟 [editor/part1-cues.html](../editor/part1-cues.html)。不需要登入、伺服器、網路或 AI。它是既有第一部劇本／美術工作流的精確素材綁定工具，不取代作者劇本文本或通用 IWT Editor。

## 操作順序

1. 展開章節篩選、搜尋 cue 原字或分支 Flag。**全部 232 條原演出逐行保留**；在支援的類型裡選素材，備忘不會被執行。
2. 選擇素材 ID。來源只含 `docs/assets.csv` 中「已完成／引擎」且與 `game/catalog.rpy` 白名單路徑完全相同的相容項目。未審、候選、參考和圖集均不能選。預覽素材；選完整倉庫資料夾，核對已選 ID 實檔並在本機運算 SHA256，不會上傳。
3. 下載 `part1-bindings.json`。選定完整倉庫資料夾時輸出 **v2**，記錄每個已選素材的種類、路徑及實檔 SHA256；沒有選資料夾時只有在明確確認不可遷移後才允許輸出 v1。在工作台可重新載入它、修改或清空畫面草稿；清空不會刪掉任何已保存文件。
4. 將下載的 JSON 放在 IWT 根目錄，開啟 PowerShell 或終端機。先驗證，再由你明確套用：

```powershell
python tools/build_part1_bindings.py --mapping part1-bindings.json
python tools/build_part1.py --apply-bindings part1-bindings.json
python tools/build_part1.py --check
```

Windows 亦可將 python 換成 py -3。套用會保存至 `writing/part1-bindings.json`、重建 `game/part1_reading.rpy` 與 `docs/part1-cues.tsv`。整篇正文、A 組原始資產、catalog 及舊原型不更動。驗證失敗不會覆寫任何上述文件；每檔原子更新，若中途被關機可重跑 --check 及原套用指令確認一致性。建議先保存上一份 JSON 或由 Git 追蹤版本。未套用 JSON 只在瀏覽器草稿，不影響遊戲。

## 何時更新素材白名單

A/B 組正式核准且完成既有 assets.csv 與 catalog 接入後，執行：

```powershell
python tools/build_catalog.py
python tools/build_part1_bindings.py
```

重開工作台。正常驗證仍拒絕舊修訂；但白名單新增／調整時，**具 v2 素材 SHA256 見證的舊映射不需要重新選擇全部 cue**：

- GUI 載入舊 v2 JSON，展開原見證清單，選擇完整資料夾，按「核對並遷移舊白名單映射」。只有原 cue 修訂不變、所有舊素材 ID 仍核准、用途／路徑／實檔 SHA256 全等，才顯示明確確認；按確認後另行匯出新 JSON。
- 也可在原白名單仍有效時，把 v1 轉成有見證 v2。此指令不寫入遊戲，須審閱並明確套用輸出：

```powershell
python tools/build_part1_bindings.py --witness writing/part1-bindings.json --output part1-bindings-witnessed.json
python tools/build_part1.py --apply-bindings part1-bindings-witnessed.json
```

- 白名單更新後，CLI 產生待審遷移候選，同樣不會寫入遊戲：

```powershell
python tools/build_part1_bindings.py --migrate writing/part1-bindings.json --output part1-bindings-reviewed.json
python tools/build_part1_bindings.py --mapping part1-bindings-reviewed.json
python tools/build_part1.py --apply-bindings part1-bindings-reviewed.json
```

前兩個 --output 不覆寫已有文件。若任一已選 ID 被撤銷、種類／路徑／內容改變、缺檔，或原稿演出 cue 改變，整份遷移拒絕，沒有偷偷丟掉舊選擇、替代或核准新資產。缺乏原始見證的 v1 不可跨白名單版本遷移；保留舊 JSON 以供手動覆核。GUI 檔案見證單檔上限 64 MiB，較大素材改用 Python 見證/遷移。原稿純文字更改、不移動演出指令的語意與次序，不改 cue ID。ID 基於章、分支原旗標、精確原 cue、同字串出現序次；參照修訂基於有序 cue 身分，不依相鄰正文區塊號。白名單修訂鎖定核准素材 ID／相容類型／路徑；v2 另以每個已選檔案 SHA256 確認實際內容一致，非密碼簽章或作者授權憑證。正式素材核准與權利仍須既有 A/B 流程。

此版本批准項目中只有一張可綁背景（bg_classroom）；它可預覽，但**未自動指定給任何 cue**。大量場景、音效仍待 A/B 核准並登錄，不代表要全部重新製作。

## 支援和限制

- 明示 `scene bg_...` / `scene cg_...` 可綁相應背景／事件 CG 靜態圖；未綁或檔案不存在時暗底。章、scene 清理原背景／道具；不實作影片／轉場動畫。
- 明示 `show prop_...` 可綁核准靜態道具；未綁不顯示，scene/hide 清理；本版不重現道具動畫、精確投影或分鏡。
- 明示 `play ambient` 可綁循環環境音、`play sound` 可綁單次音效，固定管道、有限 fade，未綁 ambient 停止上次循環，未綁 sound 靜音；原 `stop` 固定管道停止。跳讀/回退不主動重播一次音效；原生音畫細節仍待 SDK 驗收。作者 raw cue 永遠不作 Python 或 Ren'Py 程式執行。
- 原稿角色 pose／夜裝／VFX／鏡頭指令保留備忘，已接入的 6 次 base 立繪不覆寫。選單保持文字排演 UI，不承諾完整演出。
- 第一部讀檔由 [獨立存讀模組](part1-saves.md) 管理，與舊原型分離；映射變更後的新版本不混用舊讀檔。

### 驗證

`python tools/test_part1_bindings.py` 檢查精確 cue 身分、純正文更改穩定、素材核准、類型／路徑／缺檔／檔頭、舊修訂拒絕、v2 完整見證與 catalog-only 遷移、映射對原腳本與 TSV 生效；實際 CLI 套用/重建/核對在合成臨時工作樹執行，舊版映射失敗不寫檔。

`python tools/test_part1_cues_browser.py` 為選用 Playwright/Chromium 瀏覽器回歸，可設 CHROMIUM_PATH 或使用 Playwright 自帶 Chromium。實際驗證離線 file:// 入口、232 行、背景選擇、真實合成 PNG 預覽、匯出匯入、舊版拒絕、明確遷移、異常位元拒絕、資料夾實檔核對、375px 響應式且無外部網路請求。此測試不需要商業美術、不修改遊戲。原生 Ren'Py SDK 仍須在現有桌面 QA 驗收。

## 工程介面

`tools/part1_bindings.py` 的 reference(data, root) 回傳核准資產與穩定 cue；validate(read_mapping(path), ref, root, verify_files=True) 回傳純 ID 映射供 build_part1.render(data, bindings=compiled) 及 cue_inventory(data, bindings=compiled) 生成。原有 render(data) 仍預設無素材安全回退。
