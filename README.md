# 我也想知道

**I Wonder, Too · IWT**　／　繁體中文純寫實心理群像視覺小說　／　Ren’Py 8.6.2　／　0.12.1-DUO30

> 我想當那個開頭的人。
>
> 不過，如果哪天剛好被我撞見了。
>
> 我也很樂意搬張椅子坐到旁邊，當那第二個點頭的人。

埃斯特・魏斯在國立高等工業預科學院的 04-B 終端敲進三個禁用字元。距離鎖門還有十分鐘，她朝舊校舍的燈光迎了過去。

[V6 故事設定（含劇透）](docs/narrative-v6.md) · [04-B 序章原稿](writing/dos-010-opening.json) · [保留的 0.11 序章](writing/opening.md) · [六位人物](docs/world-and-cast.md) · [製作交接](HANDOFF.md) · [倉庫導覽與原始附件保存](docs/repository-guide.md)

![雨後的寄宿學院](art/concept/campus.png)

## 正式發行｜Ⅰ 孤島・Ⅱ 廢墟

**下載 [IWT-0.12.1-DUO30-pc.zip](https://github.com/lunagreen705/IWT/releases/download/v0.12.1-DUO30/IWT-0.12.1-DUO30-pc.zip)**。Windows 解壓後啟動 `IWT.exe`，選擇「新遊戲」從序章玩到第 30 章。[版本與存檔說明](release/DUO30.md) · [SHA-256](release/DUO30.sha256)

根目錄 `game/` 已含 04-B 序章、三十章正篇與全套媒體。使用 Ren’Py 8.6.2 可直接開啟專案。下載 Windows 成品請選上方 ZIP。

## 目前離線工具

正式 DUO30 的檢查、隔離 Lint 與私人試玩從 `IWT-Start.cmd --open duo_offline`（Linux/macOS：`sh IWT-Start.sh --open duo_offline`）開啟。詳見 [DUO30 操作手冊](tools/duet/README.md)；舊十三章工作台僅限獨立歷史副本，禁止覆寫現行主線。

## 主線原始碼的閱讀操作

下列修正已合併至 `main`，既有 Windows 發行包仍使用發行時的操作。初次預設無邊框全螢幕，F 切換視窗。A 自動閱讀、Tab 已讀快轉，「跳段」確認後才會略過未讀。序章以數字 1～4 作答，後續選項以數字或點擊選擇。F5 輪替六格、F9 讀取最新相容快存。主選單可繼續最近相容的紀錄。讀檔頁分手動、快速、章節自動、選項自動。自動記錄在正常停留於章內正文及選項時觸發，快轉、回退及迅速略過可能不留紀錄。

## 製作與歷史版本

| 入口 | 現況與用途 |
| --- | --- |
| [十三章製作底稿](docs/part1-reading.md) | DOS 0.10 序章 72 頁＋第 1–13 章；私人正式候選，未發行。 |
| [《孤島》15 章候選稿](writing/drafts/part1-15/IWT-A_Narrow-Islands.html) | 作者與三組審稿，未接入十三章底稿。下載後離線開啟。 |
| [兩部 30 章連讀審稿](writing/drafts/part2-16-30/IWT-A_Reading-01-30.html) | 承接Ⅰ Islands《孤島》，Ⅱ Ruins《廢墟》為第 16–30 章；未接入十三章底稿。 |
| [30 章章詩與演出](writing/drafts/chapter-poems/README.md) | 審稿線的 60 首章詩、七組色彩各三種 VFX；與舊 13 章的 VFX 分開。 |
| [兩部 30 章生成工具](tools/duet/README.md) | 0.12.1-DUO30 使用 [B03 聲畫](art/b03/README.md)，與十三章底稿及存檔分開。 |
| 15 章隔離工程另案 | C01–C04 已同意獨立排演，尚未核實合併或封包交付；歷史版本另存。見 [交接](HANDOFF.md)。 |
| 0.11 原型／獨立試演 | 歷史開發工具，正式選單已移除。 |
| [製作中心](editor/production.html) | 離線編輯、素材審核及排演，不是正式遊戲。 |

## 十三章製作基準與歷史紀錄

**0.11-study 保留可玩原型，第一部私人正式候選整合核准背景、聲音、W-17 成對圖與程序化演出；未正式發行。** V6 三部曲路徑 `CD /Narrow Islands/Forgotten Ruins/Paradise`，第一部上下冊已同步[五色留痕融合修訂版](docs/part1-reading.md)（序章＋13 章，六處選擇回應），正式第一部依總監 12/30 指示回復 0.10 的 72 個原句、冷白 DOS 與五個明示文字 VFX；依原作投入全部十一種既有 B60／B63 程序 VFX（十種依正篇原文發動，雪保留獨立非正史試演），並接入埃斯特主動影響三位角色的五筆原文證據（末章兩選支互斥）。[逐場配置](docs/part1-vfx-director-map.md) · [補完與反向印記](docs/part1-vfx-completion.md)。有 29 條 v2 核准素材綁定及 W-17 兩條專用成對演出；其餘聲畫與真人審核待完成。見 [私人發行門檻](docs/part1-release.md)。

| 已有內容 | 待完成 |
| --- | --- |
| 第一部 Narrow Islands：序章＋13 章、9 組 A/B 選擇、18 個旗標、6 處條件回應、全篇文字及核准立繪排演 | 依總監核准逐場接入正式 CG、音效、VFX；獨立存讀及本機製作工具已實作，原生驗收見交接；[試讀說明](docs/part1-reading.md) |
| 正式第一部：0.10 版 04-B（72 頁），無色窗扉頁；0.11 原型序章另保留，勿混用 | 正式背景、音效聽審與混音、翻頁聲、配樂 |
| 原型：校園查證、W-17 七格對照、五人留痕、翌晨筆記 | 原型不直接併入正篇；正式 W-17 已另有核准成對演出，後續真人驗收 |
| B62：五人 A03/A04 同組立繪、六人灰階頭像；角色試看與原舊圖缺件保護 | A06 審稿、夜裝、獨立特寫、正式 CG |
| B63：11 種技術模式，10 種依正篇原文演出、雪保留獨立非正史試演 | 新演出真人與原生回歸驗收；[正式配置](docs/part1-vfx-director-map.md) |
| IWT Editor 0.31：離線劇本、角色、分鏡、素材、條件與排演工作台 | 作者核定正式章節、真人試讀及發行審核 |

素材清單現有 **750 項**：已完成 109、待審 637、需修正 2、尚未製作 2。[素材登記表](docs/assets.csv) 中有 81 項標為「引擎」。此欄保留十三章工作台的分類。三十章主線另有 [B03 與 A11 運行副本](docs/repository-guide.md#重複檔案盤點)，核對時請區分審核狀態與實際檔案。

DOS 0.10 核心同步提交 c1620f5 的[整庫](https://github.com/lunagreen705/IWT/actions/runs/52572280312)、[瀏覽器](https://github.com/lunagreen705/IWT/actions/runs/52572301351)、[Windows/Linux 原生與解壓](https://github.com/lunagreen705/IWT/actions/runs/52572291703)及[Windows RC](https://github.com/lunagreen705/IWT/actions/runs/52572295327)均通過。目前基準 b3d83da 的[交接 CI](https://github.com/lunagreen705/IWT/actions/runs/52957979764)通過；最新可核對 Chromium 與 Windows/Linux 原生 QA 為 77d8546，私人 Windows RC 為 67ad739，均非目前 SHA 的實機證據。進度與驗收界線以 [HANDOFF](HANDOFF.md) 為準。

## 開發工具

**零 AI 用量的首選入口：Windows 雙擊 [IWT-Start.cmd](IWT-Start.cmd)，Linux／macOS 執行 `sh IWT-Start.sh`。** [離線製作中心](editor/production.html) 與 [操作手冊](docs/offline-production.md) 集中第一部寫稿、候選素材接收、逐場演出對接、核准媒體、品質檢查、本機私人試玩及備份還原。工具不呼叫模型、不需 GitHub Actions；本機建置需自行備妥開發環境。

- **離線編輯器**：下載完整倉庫，Windows 雙擊 [IWT-Editor.cmd](IWT-Editor.cmd)，Linux／macOS 執行 `sh IWT-Editor.sh`。亦可直接開啟 [workspace.html](editor/workspace.html)，不需登入。操作與建置見[編輯器手冊](editor/README.md)。
- **Ren’Py 正篇**　以 8.6.2 Launcher 開啟完整專案，選「新遊戲」。舊版編輯工具請在獨立副本操作，不要覆寫正篇。

| 操作／入口 | 用途 |
| --- | --- |
| 新遊戲 | 04-B 序章 → Ⅰ 孤島 → Ⅱ 廢墟 |
| 讀取進度 | 手動存檔與快存 |
| 系統設定 | 字速、動態、聲音及顯示 |
| 離開遊戲 | 確認退出 |
| 點擊／空白、L、A、Tab、H、M | 補完／前進、閱讀紀錄、自動、快轉、隱藏介面、靜音；主線序章按 1～4，後續選項依畫面點擊或按數字鍵 |
| PageUp、Esc、F5、F9 | 回退、暫停、快速存讀 |

十三章版歷史紀錄（12/29 23:37）：正式 W-17 以第一部第 5 章的舊圖多出一扇窗為準，現行圖沒有該格；舊試段同為原圖獨有窗，但正式圖紙、座標與演出須獨立審核，不直接套用原型互動。

## 製作文件

[依分工查找文件、資料表與歷史流程](docs/README.md)

- [總監定案 Q1～Q67｜人物、留痕與後日談（劇透）](docs/creative-decisions-q01-q67.md)

| 類別 | 入口 |
| --- | --- |
| A 組劇本／作者與故事 | [正式序章](writing/dos-010-opening.json) · [0.11 原型](writing/opening-04-b.txt) · [舊版分場閱讀](writing/opening.md) · [V6 設定](docs/narrative-v6.md) · [世界與角色](docs/world-and-cast.md) · [埃斯特](docs/protagonist.md) · [人物關係](docs/relationships.md) |
| B 組音畫（舊 A） | [美術規範](docs/art-direction.md) · [角色美術](docs/character-art-standard.md) · [角色差分](docs/character-performance-standard.md) · [事件 CG](docs/cg-art-standard.md) · [背景](docs/backgrounds.md) · [聲音](docs/sound-direction.md) · [音樂](docs/music-direction.md) |
| 原始交件 | [A01/A02/Sprites 總索引](art/source-import.md) · [視聽審查](art/source-preview.html) · [立繪組合工具](art/sprites/index.html) · [PSD 原檔](art/a02/source/) |
| 美術檢視及素材 | [美術圖錄](art/README.md) · [A05 試鏡](art/a05/README.md) · [A06 校色](art/a06/README.md) · [六人對照](art/design/approved/cast-lineup.png) · [素材清單](docs/assets.csv) |
| C 組技術（舊 B） | [開發路線](docs/b-engineering-roadmap.md) · [工程模組](docs/engineering.md) · [第二階段](docs/b-phase2.md) · [技術交付](docs/b-technical-handover.md) · [角色接入](docs/b-character-integration.md) · [VFX 技術庫](docs/b-vfx.md) · [第一部 VFX 逐場配置](docs/part1-vfx-director-map.md) · [完整 VFX 與反向印記](docs/part1-vfx-completion.md) · [48 項驗收矩陣](docs/b-acceptance-matrix.md) |
| 日常開發 | [交接](HANDOFF.md) · [歷史雙組製作計畫](docs/production.md) · [開發規則](AGENTS.md) · [製作與回測](docs/development.md) · [倉庫導覽](docs/repository-guide.md) |
| 獨立互動試演 | [網頁入口](web/index.html) · [六人彩窗](web/cast.html) · [顯色](web/06.html) · [VFX 實驗室](editor/vfx.html) |

總監負責原作與最終審核。現行三組：A 劇本、B 音畫、C 技術；舊 A 音畫＝現 B，舊 B 技術＝現 C。A06、A11、B60 等歷史批次 ID 不改。以 [HANDOFF](HANDOFF.md) 的當前進度、[素材清單](docs/assets.csv) 的審核／使用欄及 [倉庫導覽](docs/repository-guide.md) 的來源規則為準。候選素材、審稿與獨立試演均不等於正式敘事。

提交前執行 `python3 tools/verify.py` 與 `python3 tools/verify.py --base HEAD`，每次提交更新 HANDOFF。原始三份 ZIP 留在檔案庫，倉庫保存選用素材、原件編輯庫與程式；歷史版本和未採用草稿見[保存規則](docs/repository-guide.md)。
