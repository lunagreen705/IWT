# IWT 倉庫導覽與保存規則

2026-12-30　／　0.11-study　／　作者原稿、審稿素材與引擎交付分開。此頁不新增劇情或核准素材。

## 目前工作樹

| 位置 | 用途 | 管理原則 |
| --- | --- | --- |
| [writing/](../writing/) | 作者正式序章、閱讀稿及早期寫作草稿 | 正式第一部序章為 `dos-010-opening.json`（原 0.10 72 頁）；第 1–13 章用 `part1-source.json`。`opening-04-b.txt` 保留為 0.11 原型。生成稿不手改，drafts 不當定稿。 |
| [docs/](./) | 最新設定、製作規範、工程與驗收、素材 CSV | 每個文件各有用途；在 [README](../README.md) 看入口，在 [HANDOFF](../HANDOFF.md) 看現況。 |
| [art/design/approved/](../art/design/approved/) | 六人已拍板造型原圖與同框 | 保留原始 PNG，後續裁切、差分另存。不是正式運行素材的總清單。 |
| [art/a01/](../art/a01/) · [art/a02/](../art/a02/) · [art/sprites/](../art/sprites/) | 原始編輯庫、16 組音效、12 份 PSD、108 格重組、特效、圖紙、原 CG | [148 個原件來源核對](../art/source-import.md)，待審／參考與待接入，不取代核准引擎素材。 |
| [art/a05/](../art/a05/) | A01/A02 原始選片；A03/A04 繪本組與獨立試鏡 | 94 格狀態由 116 PNG 等來源組成。差分依同組親本替換，不跨版混拼。 |
| [art/a06/](../art/a06/) | 70 格校色、九張 CG 及兩張對照圖 | A 組候選審稿，不覆寫 A05，也不自動進引擎。 |
| [art/](../art/) 其餘 | 原畫、作者指定參考、場景／道具與視覺圖錄 | 歷史參考留存，不能僅因未在目前場景出現而刪除。 |
| [game/](../game/) | Ren’Py 正式原型、核准運行資源、角色與試段 | 目前使用 A03/A04 同一組五位互動人物與六人頭像；舊八格保留作缺件及獨立試驗。 |
| [editor/](../editor/) | 離線 IWT 編輯工作區 | 匯入／匯出獨立稿，按作者核准進正式遊戲；不覆蓋原稿。 |
| [web/](../web/) | 獨立視覺試演、顯色與圖錄 | 保留現行使用及測試依賴，不等於正篇。 |
| [tools/](../tools/) | 生成、素材檢查、隔離排演、驗收、建置 | 不把暫存或成品放入 Git。 |
| [vendor/noto/](../vendor/noto/) | 字型還原來源與授權 | 與遊戲現行字型用途不同，不能去重刪除。 |
| [GitHub Actions](https://github.com/lunagreen705/IWT/actions) | 交接、Chromium、桌面原生驗收及私人 QA | 成品由 CI 建置，非正式發行；下載連結有保存期限。 |

## 01 改名與來源保存

總監於 12/29 20:14 拍板「埃斯特・魏斯（Esther Weiss）」。所有現行顯示與規範改名；內部角色 ID `nora`、素材檔名、既有 ZIP 與逐位元驗證的來源附件不變。原始 `art/a02/cast.json` 與 `art/sprites/index.html` 保留舊署名作來源證據；[現行組合試看](../art/sprites/review.html) 以新版名稱顯示，不覆寫原附件。舊稿標籤輸入仍識別 01。隔離排演若重新生成，既有生成器的相容命名規則仍生效。

## 原始附件

以下三件在 2026-12-29 已以**原始 ZIP 檔名及大小**於作者 ChatGPT 檔案庫核實存在，保留既有位置和檔案，不重新壓縮、不移進 Git 工作樹。大小採十進位 MB；本次另將指定原件逐檔與 ZIP 位元比對後合併，ZIP 本身仍不入 Git。包內音效不因入庫成為正式核准。

| 檔名 | 保存位置（檔案庫） | 大小 | 用途 |
| --- | --- | ---: | --- |
| IWT-A01.zip | IWT-A01 資料夾 | 170.5 MB | 第一批完整美術與音效原始交件 |
| IWT-A02.zip | IWT-A02 資料夾 | 162.9 MB | 第二批差分、CG、特效與原始工程檔 |
| IWT-Sprites.zip | IWT-A02 資料夾 | 19.1 MB | 輕量立繪組合工具 |

另外保留 `IWT-DOS-010-source.zip`（21.665 MB，完整 67 檔）作 A 組審稿母件；[SHA-256 檔案索引](dos-010-source-manifest.json) 記錄原件，正式引擎只採用核准資源，不重複匯入 ZIP 或候選圖片／音訊。可離線用 `python tools/verify_dos010_reference.py IWT-DOS-010-source.zip` 核對。

建議下載額外本地備份；Git 歷史僅能恢復曾入庫的檔案，並不取代原始 ZIP。A06 的 CG 仍為修色候選，九張原始 CG 現分別保留於 A01/A02 CG 目錄。

## 清理判斷

整理前主分支 [快照](https://github.com/lunagreen705/IWT/tree/770258839a0f9138d144a11d7b55b2eed5c221ae) 盤點 565 個檔案，邏輯尺寸約 184.7 MB；非 Git 歷史或實際 clone 大小。283 件現行媒體檔全部列入 [素材清單](assets.csv)，302 項中 19 項尚未製作，其餘有對應路徑。當時未發現追蹤的 ZIP、PSD、執行檔、編譯檔、存檔或暫存檔。依總監本次要求，原 12 份 PSD 作為可編輯原件加入，當時 419 列、55 個引擎素材；目前 461 列、81 個引擎素材；全量 ZIP 仍保留外部備份。

49 組完全相同的 Git blob 包含 4 組造型原圖／A01 試鏡與 45 組來源／B62 運行時映射。不同路徑承擔不同用途，舊路徑亦為測試、回退或參考依據；同一 blob 已共享 Git 物件，直接刪除不能帶來對等的 Git 物件瘦身，反而可能破壞流程。此回合不移動或刪除任何素材。

- 素材的「已完成／審稿」與「引擎／參考／待接入」是不同欄位，以 CSV 為準。引擎原生只包核准列（現行 81 項）。
- 早期 0.1～0.4、舊網頁 00～03 和不採用造型已移出工作樹，必要時由[歷史快照](https://github.com/lunagreen705/IWT/tree/1494fce7387a2dc367c2dd8861c357328771592a)復原。不要重新混入現行主分支。
- 大型 ZIP、建置包、存檔、暫存和憑證維持 [忽略規則](../.gitignore)；不使用 force 或改寫歷史清除物件。
- 已有紀錄的歷史與工程明細不重複堆疊到首頁；[整理前 README](https://github.com/lunagreen705/IWT/blob/770258839a0f9138d144a11d7b55b2eed5c221ae/README.md)、[整理前 HANDOFF](https://github.com/lunagreen705/IWT/blob/770258839a0f9138d144a11d7b55b2eed5c221ae/HANDOFF.md) 保留完整脈絡。

## 離線自主管理

使用 [IWT-Start.cmd](../IWT-Start.cmd) 進入統一製作中心；[操作手冊](offline-production.md) 說明文字、素材、演出、私人試玩與 QA。完整來源快照由 [備份工具](project-backup.md) 建立並驗證；原始外部 ZIP 仍需另外保存。品質報告落在本機 `local/`，不提交。

## 維護順序

1. 讀 [README](../README.md)、[HANDOFF](../HANDOFF.md) 及必要規範；核對最新 main。
2. 修改原稿、素材或技術時只更新唯一來源與其生成物／相關索引，保留原版。新增原稿不要自行宣布正式採用。
3. 核對素材 CSV、生成稿和相對路徑。執行 `python3 tools/verify.py`、`python3 tools/verify.py --base HEAD`。
4. 更新 HANDOFF 的本版變更、測試及未完成事項；驗收後再交私人試玩包。
