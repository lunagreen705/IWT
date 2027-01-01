# IWT 倉庫導覽與保存規則

2027-01-01　／　0.12.1-DUO30　／　Ⅰ《孤島》與Ⅱ《廢墟》共三十章。

## 唯一入口與狀態

| 狀態 | 查詢入口 | 不可混用 |
| --- | --- | --- |
| Windows 正式版 | [下載與版本資訊](https://github.com/lunagreen705/IWT/releases/tag/v0.12.1-DUO30) · [存檔說明](../release/DUO30.md) · [校驗碼](../release/DUO30.sha256) | 解壓後執行 IWT.exe。發行後的閱讀與存檔操作修正尚未重新打包。 |
| 主線開發 | [遊戲](../game/) · [DUO30 操作手冊](../tools/duet/README.md) | 版本號與正式版相同。核對操作時請看 [README](../README.md) 的主線說明。 |
| 已棄用，僅供回歸測試 | [十三章試讀](part1-reading.md) · [十三章底稿](../writing/part1-source.json) | 舊工作台只在獨立副本執行，避免覆寫三十章主線。 |
| 候選審稿線 | [《孤島》15 章](../writing/drafts/part1-15/)、[《廢墟》16–30 章及連讀](../writing/drafts/part2-16-30/)、[章詩與演出](../writing/drafts/chapter-poems/README.md) | 供逐章比對與審稿。實際演出以對應版本的遊戲為準。 |
| 0.11 原型／獨立試演 | [開場原型](../writing/opening.md)、[網頁試演](../web/index.html) | 歷史及玩法試段不是正篇。 |
| 現行任務及審核 | [HANDOFF](../HANDOFF.md)、[素材清單](assets.csv)、[演出對接](part1-cue-binding.md) | 現 A 劇本、B 音畫、C 技術；舊 A/B 批次 ID 照舊。 |

## 目前工作樹

| 位置 | 用途 | 管理原則 |
| --- | --- | --- |
| [writing/](../writing/) | [04-B 序章](../writing/dos-010-opening.json)、閱讀稿與歷史草稿 | 保留各版原稿，修改前先核對生成工具的輸入。 |
| [docs/](./) | 最新設定、製作規範、工程與驗收、素材 CSV | 每個文件各有用途；在 [README](../README.md) 看入口，在 [HANDOFF](../HANDOFF.md) 看現況。 |
| [art/design/approved/](../art/design/approved/) | 六人已拍板造型原圖與同框 | 保留原始 PNG，後續裁切、差分另存。不是正式運行素材的總清單。 |
| [art/a01/](../art/a01/) · [art/a02/](../art/a02/) · [art/sprites/](../art/sprites/) | 原始編輯庫、16 組音效、12 份 PSD、108 格重組、特效、圖紙、原 CG | [148 個原件來源核對](../art/source-import.md)，待審／參考與待接入，不取代核准引擎素材。 |
| [art/a05/](../art/a05/) | A01/A02 原始選片；A03/A04 繪本組與獨立試鏡 | 94 格狀態由 116 PNG 等來源組成。差分依同組親本替換，不跨版混拼。 |
| [art/a06/](../art/a06/) | 70 格校色、九張 CG 及兩張對照圖 | 現 B 組（舊 A）候選審稿，不覆寫 A05，也不自動進引擎。 |
| [art/a11/](../art/a11/) | 24 張 PNG、45 份 OGG、45 份 WAV 母帶 | 保留不同音訊格式。三十章目錄中有 11 組與 A11 相同的檔案。 |
| [art/intake/](../art/intake/) | 候選收件與來源記錄 | 收件不是核准；保留原件及來源關係。 |
| [art/](../art/) 其餘 | 原畫、作者指定參考、場景／道具與視覺圖錄 | 歷史參考留存，不能僅因未在目前場景出現而刪除。 |
| [game/](../game/) | Ren’Py 8.6.2 專案，含序章、三十章與運行素材 | [版本設定](../game/script.rpy)與兩部遊戲資料目錄 `game/duet/`一起核對。 |
| [release/](../release/) | 發行說明與校驗碼 | 校驗下載的 ZIP 時選用相同版本的檔案。 |
| [art/b03/](../art/b03/README.md) | 兩部視聽連戲交件 | 保留建置來源。173 組與三十章目錄內容相同。 |
| [editor/](../editor/) | 離線 IWT 編輯工作區 | 匯入／匯出獨立稿，按作者核准進正式遊戲；不覆蓋原稿。 |
| [web/](../web/) | 獨立視覺試演、顯色與圖錄 | 保留現行使用及測試依賴，不等於正篇。 |
| [IWT-Start](../IWT-Start.cmd) | 本機離線製作中心入口 | 不是 Ren’Py 遊戲入口；遊戲從 Ren’Py Launcher 或已驗收的私人包開啟。 |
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

## 重複檔案盤點

以 `7148184` 的 1,510 個追蹤檔案為準。逐位元組核對 265 組相同內容，共涉及 536 條路徑。每組只算一份時，其餘 271 條路徑合計 94,760,820 位元組。Git 已共用相同的 blob，刪除路徑無法等量縮小 Git 歷史。

| 按路徑分類（互斥） | 組數 | 保留原因 |
| --- | ---: | --- |
| B03 與三十章目錄 | 173 | [建置程式](../tools/duet/build.py) 使用 B03，遊戲副本另由[媒體驗證](../tools/duet/check.py)核對。 |
| A11 與三十章目錄 | 11 | 保留原始交件與遊戲參照素材。 |
| 其他含三十章目錄的組別 | 7 | 閣樓等場景橫跨收件、舊舞台與三十章參照目錄。 |
| 其餘跨目錄組別 | 72 | 含角色原圖與差分、收件音效、字型授權及已核准造型。 |
| 同批次或同一美術目錄 | 2 | [Mila 圖集](../art/a02/effects/atlas.json) 分別引用 mila_fx 與 mila_still。[素材表](assets.csv) 分別登記拱窗來源 source_bg_arch 與引擎用 bg_arch。 |

在專案根目錄執行 `python3 tools/audit_duplicates.py 7148184 > duplicates.csv` 可重建明細。若本機沒有該提交，省略提交碼即可查目前 HEAD。工具只讀取已提交的普通檔案，不含未提交變更。清單按額外邏輯大小排序，列出每組全部路徑。內容相同不表示用途相同。

## 清理判斷

**2027-01-01 主線快照 e57cdd6** 共 1,509 個追蹤檔案，對應 1,238 個不同的 Git blob。265 組內容相同的檔案分布在多個路徑，清理前需核對來源、授權與程式引用。[素材清單](assets.csv) 共 750 筆，其中參考 402、待接入 266、引擎 81、網頁 1。這是清單的用途分類，不能直接當成發行包的檔案數。

### 歷史盤點

整理前主分支 [快照](https://github.com/lunagreen705/IWT/tree/770258839a0f9138d144a11d7b55b2eed5c221ae) 盤點 565 個檔案，邏輯尺寸約 184.7 MB；非 Git 歷史或實際 clone 大小。283 件現行媒體檔全部列入 [素材清單](assets.csv)，302 項中 19 項尚未製作，其餘有對應路徑。當時未發現追蹤的 ZIP、PSD、執行檔、編譯檔、存檔或暫存檔。依總監本次要求，原 12 份 PSD 作為可編輯原件加入，當時 419 列、55 個引擎素材；後續曾到 461 列、81 個引擎素材；全量 ZIP 仍保留外部備份。

當時 49 組完全相同的 Git blob 包含 4 組造型原圖／A01 試鏡與 45 組來源／B62 運行時映射。不同路徑承擔不同用途，舊路徑亦為測試、回退或參考依據；同一 blob 已共享 Git 物件，直接刪除不能帶來對等的 Git 物件瘦身，反而可能破壞流程。此回合不移動或刪除任何素材。

**2026-12-31 基準 b3d83da**：完整 Git 工作樹 976 檔、554.1 MB（按路徑邏輯大小），`art/` 516 檔、445.6 MB，`game/` 125 檔、88.3 MB；78 組相同 Git blob，80 個額外路徑約 33.3 MB，不等於可節省 Git 容量。未發現常見暫存、ZIP、空檔或 Windows 大小寫碰撞。現行素材清單 575 項（109 已完成、462 待審、2 需修正、2 尚未製作；81 個引擎素材）。來源／收件／引擎同 blob 的情況（例如閣樓背景）保留，不視為可刪資料。

### 保存原則

- 十三章歷史工作台的 `writing/part1-source.json`、`dos-010-opening.json`、`part1-bindings.json`、`part1-vfx-cues.json`、`part1-vfx-completion.json` 是生成第一部 `game/part1_reading.rpy` 與 `docs/part1-cues.tsv` 的來源；後兩者不可當重複稿刪除或手改。`docs/part1-asset-coverage.json` 為舊版快照；十三章 cue 與綁定以生成 TSV 和工作台為準。
- 素材的「已完成／審稿」與「引擎／參考／待接入」是不同欄位，以 CSV 為準。三十章版的封裝範圍另見 [DUO30 手冊](../tools/duet/README.md)。
- 早期 0.1～0.4、舊網頁 00～03 和不採用造型已移出工作樹，必要時由[歷史快照](https://github.com/lunagreen705/IWT/tree/1494fce7387a2dc367c2dd8861c357328771592a)復原。不要重新混入現行主分支。
- 大型 ZIP、建置包、存檔、暫存和憑證維持 [忽略規則](../.gitignore)；不使用 force 或改寫歷史清除物件。
- 已有紀錄的歷史與工程明細不重複堆疊到首頁；[整理前 README](https://github.com/lunagreen705/IWT/blob/770258839a0f9138d144a11d7b55b2eed5c221ae/README.md)、[整理前 HANDOFF](https://github.com/lunagreen705/IWT/blob/770258839a0f9138d144a11d7b55b2eed5c221ae/HANDOFF.md) 保留完整脈絡。

## 離線自主管理

正式三十章工作區請執行 Windows `IWT-Start.cmd --open duo_offline` 或 Linux/macOS `sh IWT-Start.sh --open duo_offline`。依 [DUO30 手冊](../tools/duet/README.md) 進行隔離檢查與試玩。完整來源快照由 [備份工具](project-backup.md) 建立並驗證；原始外部 ZIP 仍需另外保存。品質報告落在本機 `local/`，不提交。

## 維護順序

1. 讀 [README](../README.md)、[HANDOFF](../HANDOFF.md) 及必要規範；核對最新 main。
2. 修改原稿、素材或技術時只更新唯一來源與其生成物／相關索引，保留原版。新增原稿不要自行宣布正式採用。
3. 核對素材 CSV、生成稿和相對路徑。執行 `python3 tools/verify.py`、`python3 tools/verify.py --base HEAD`。
4. 更新 HANDOFF 的本版變更、測試及未完成事項；驗收後再交私人試玩包。
