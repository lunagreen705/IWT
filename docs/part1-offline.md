# 歷史十三章｜第一部離線試玩與私人驗收

**本頁僅適用獨立十三章歷史副本，不是現行 DUO30。** 現行三十章的建置與驗收見 [DUO30 說明](../tools/duet/README.md)。勿在正式工作樹執行舊十三章生成／套用映射。

目的：沒有 AI、Token、GitHub 網路或 Node.js 時，仍能用本機已安裝的 Python 3.11+（圖形工具需 Tkinter）及 Ren’Py 8.6.2 SDK，從完整 IWT 倉庫試讀、檢查與建置第一部。不需要搬移或覆寫正式劇本、已核准素材或既有存檔。

## 直接用 GUI

1. 解壓完整倉庫（保留 `game/`、`tools/`、`docs/`、`writing/`、`art/`、`vendor/`）。Windows 雙擊 [IWT-First-Part.cmd](../IWT-First-Part.cmd)，Linux 執行 `sh IWT-First-Part.sh`。
2. 若未自動找到 SDK，按「選擇」指定已解壓的 Ren’Py SDK 根目錄。請先在有網路時自行取得官方 Ren’Py 8.6.2 SDK；本工具不下載、不更新 SDK 或安裝套件。SDK 放於倉庫同層 `renpy-8.6.2-sdk` 可自動辨識；也可指定環境變數 `IWT_RENPY_SDK`。預檢只有檔案可用性檢查，不能證明 SDK 的版本或完整性。
3. 選擇報告保存位置（倉庫外）。「修訂稿（選填）」留空即使用現行倉庫定稿。也可選作者工作台保存的 HTML 或 JSON；只解析資料，由本倉庫的作者修訂校驗器比對章節、方向／分支脊柱與已安裝演出綁定，生成隔離劇本。無效、過期或不相容修訂停止，不會執行外來 HTML/JS 或任意 RPY。
4. 按「第一部試玩」，完成預檢與 Lint 後開啟遊戲，從主選單選「第一部試讀」。退出後保留報告。第一部支援獨立手動與快速存讀。在同一報告保存父資料夾、試玩完全相同的生成稿（含修訂及演出）即可重新開啟同份存檔；每次報告仍使用新資料夾。
5. 完成遊玩後，可按「A/B 路線驗收」；需要私人分享包時按「私人 PC ZIP」。所有按鈕生成獨立新資料夾、不覆寫，輸出的 ZIP 不是正式發行。

## 單一終端指令

在倉庫根目錄或任何資料夾用絕對路徑指定腳本。Windows 可用 `IWT-First-Part.cmd`，Linux 用 `sh IWT-First-Part.sh`；或直接以 Python 執行 [工具](../tools/part1_offline.py)。以下以 PowerShell 為例，輸出父目錄需已存在、輸出資料夾本身不得已存在：

```powershell
.\IWT-First-Part.cmd preflight --output "D:\IWT-驗收\預檢01"
.\IWT-First-Part.cmd play --sdk "D:\renpy-8.6.2-sdk" --output "D:\IWT-驗收\試玩01"
.\IWT-First-Part.cmd play --sdk "D:\renpy-8.6.2-sdk" --revision "D:\作者\IWT-第一部修訂.html" --output "D:\IWT-驗收\修訂試玩01"
.\IWT-First-Part.cmd qa --sdk "D:\renpy-8.6.2-sdk" --output "D:\IWT-驗收\路線01"
.\IWT-First-Part.cmd build --sdk "D:\renpy-8.6.2-sdk" --output "D:\IWT-驗收\私人包01"
```

| 模式 | 實際執行 |
| --- | --- |
| `preflight` | 不需要 SDK；核對現行生成稿及靜態路線測試、清單／核准媒體／字型、可選修訂稿與必要來源 SHA-256。無修改或遊戲執行。 |
| `lint` | 預檢 → 以既有引擎正式白名單隔離複製 → Ren’Py Lint。 |
| `play` | Lint → 打開隔離本機遊戲，使用同一輸出父資料夾下 `IWT-Part1-Saves/生成稿SHA-256` 的固定私人存檔目錄；舊的每次執行存檔原樣保留。 |
| `qa` | Lint → 實際全選 A／全選 B 原生路線回測，另做獨立存讀、回退與跨程序讀回，要求四次真正的 Ren’Py 通過標記。 |
| `build` | Lint → 乾淨私人 PC ZIP → 核對 ZIP 路徑、完整性、範圍及核准資源逐檔雜湊 → SDK 及解壓版的 A/B 原生路線、獨立存讀／跨程序讀回與解壓版 Lint → 全部通過才複製 ZIP。 |

`--revision` 適用每一個模式；修訂稿若改動文字而影響既有 QA 的站位或閱讀節點測試，私人包驗收會阻擋，仍可先 Lint／私人試玩確認。完整素材庫與原稿由本倉庫驗證，未核准參考物、候選、開發稿、測試腳本、存檔、PSD 音畫原件一律不進私人包。全選 A/B 原生驗收不代表所有 512 個組合逐一原生或人工試讀，也不代表 A 組的候選素材已批准。

## 報告、診斷與隔離

- 開啟輸出資料夾中的 **IWT-第一部驗收.txt**，即可查看通過、未執行及失敗步驟。JSON 同時記錄來源與隔離檔案雜湊、修訂摘要、通過步驟、平台、私人 ZIP SHA-256 及 `formal_release_approved: false`。各步驟 `.log`／`-renpy.log` 可追查錯誤。在 GUI 也可按「開啟最近的報告資料夾」。
- 正式原型、舊 04-B、第一部作者原稿不會改寫。暫存專案只收引擎白名單，核准素材雜湊逐檔核對。只在暫存 `game/script.rpy` 換成與第一部生成稿雜湊綁定的私有存檔命名，避免直接啟動解壓包時讀寫既有正式原型存檔。本機試讀存檔以生成稿雜湊分開，報告記錄實際存檔位置；相同資料夾及完全相同稿件才能續讀。測試存檔使用不同暫存目錄，絕不進 ZIP。 Ren’Py 建置器會自行附上 `game/cache/build_info.json`；只允許此確切檔名，內容限空的 `info`、與可信任專案 literal 相符的名稱／版號及合理建置時間。其他遊戲 JSON、原稿與私人資訊仍拒絕。
- 結束碼非零、缺少實際測試成績或封包違反清單都會中止交付；失敗報告保留，重新執行須指定新輸出資料夾。
- 離線 PC 建置要求 SDK 已具有 Windows/Linux 所需 PC 支援。工具接受本機官方 SDK，不遠端更新；若 SDK 不完整會明示失敗。建置包供 Windows/Linux 執行，而當地回測只證明執行工具的作業系統；另一平台仍需實測。

## 開發者回歸

`python tools/test_part1_offline.py` 不需 Ren’Py、網路或素材下載。使用真正 launcher／清單驗證／封包政策和隔離的測試資料，驗平台 wrapper、無覆寫、修訂入口、核准門檻、ZIP 路徑／連結安全；POSIX 另外使用明確的模擬 SDK 逐步驗 lint/play/QA/建包／解壓回測／跨次本機續讀及不同稿隔離／跨測試程序讀回／連結存檔拒絕／缺測試標記／候選漏包／素材篡改／來源工作期間變更，**不等於實際 Ren’Py 驗收**。Windows fixture 不建立假的 `.exe`。真正 SDK 回測另以 `lint`、`qa` 或 `build` 命令指定合法安裝的 SDK 與倉庫外新目錄。
