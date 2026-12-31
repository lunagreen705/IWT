# 我也想知道

**I Wonder, Too · IWT**　／　繁體中文純寫實心理群像視覺小說　／　Ren’Py 8.6.2　／　0.11-study

> 我想當那個開頭的人。
>
> 不過，如果哪天剛好被我撞見了。
>
> 我也很樂意搬張椅子坐到旁邊，當那第二個點頭的人。

埃斯特・魏斯在國立高等工業預科學院的 04-B 終端敲進三個禁用字元。距離鎖門還有十分鐘，她朝舊校舍的燈光迎了過去。

[V6 故事設定（含劇透）](docs/narrative-v6.md) · [正式第一部 DOS 0.10 序章](writing/dos-010-opening.json) · [保留的 0.11 序章](writing/opening.md) · [六位人物](docs/world-and-cast.md) · [製作交接](HANDOFF.md) · [倉庫導覽與原始附件保存](docs/repository-guide.md)

![雨後的寄宿學院](art/concept/campus.png)

## 目前版本

**0.11-study 保留可玩原型，第一部私人正式候選整合核准背景、聲音、W-17 成對圖與程序化演出；未正式發行。** V6 三部曲路徑 `CD /Narrow Islands/Forgotten Ruins/Paradise`，第一部上下冊已同步[五色留痕融合修訂版](docs/part1-reading.md)（序章＋13 章，六處選擇回應），正式第一部依總監 12/30 指示回復 0.10 的 72 個原句、冷白 DOS 與五個明示文字 VFX；依原作投入全部十一種既有 B60／B63 程序 VFX（十種依正篇原文發動，雪保留獨立非正史試演），並接入埃斯特主動影響三位角色的五筆原文證據（末章兩選支互斥）。[逐場配置](docs/part1-vfx-director-map.md) · [補完與反向印記](docs/part1-vfx-completion.md)。有 29 條 v2 核准素材綁定及 W-17 兩條專用成對演出；其餘聲畫與真人審核待完成。見 [私人發行門檻](docs/part1-release.md)。

| 已有內容 | 待完成 |
| --- | --- |
| 第一部 Narrow Islands：14 章、9 組 A/B 選項與旗標、切換視角、全篇文字及6次原稿明示基礎立繪排演 | 依總監核准逐場接入正式 CG、音效、VFX；獨立存讀及本機製作工具已實作，原生驗收見交接；[試讀說明](docs/part1-reading.md) |
| 正式第一部：0.10 版 04-B（72 頁），無色窗扉頁；0.11 原型序章另保留，勿混用 | 正式背景、音效聽審與混音、翻頁聲、配樂 |
| 原型：校園查證、W-17 七格對照、五人留痕、翌晨筆記 | 正式 V6 正篇事件、W-17 正式圖紙與劇本接入 |
| B62：五人 A03/A04 同組立繪、六人灰階頭像；角色試看與原舊圖缺件保護 | A06 審稿、夜裝、獨立特寫、正式 CG |
| B63：11 種技術模式，第一部依原作已使用 7 種（4 環境、3 精神單拍） | 雪、異常、留痕回響、無色觀測留待適合原稿；[正式配置](docs/part1-vfx-director-map.md) |
| IWT Editor 0.31：離線劇本、角色、分鏡、素材、條件與排演工作台 | 作者核定正式章節、真人試讀及發行審核 |

素材清單現有 **575 項**：已完成 109、待審 462、需修正 2、尚未製作 2。實際引擎使用 81 項。已完成不代表核准進入正式遊戲；以 [assets.csv](docs/assets.csv) 的使用欄為準。

DOS 0.10 核心同步提交 c1620f5 的[整庫](https://github.com/lunagreen705/IWT/actions/runs/52572280312)、[瀏覽器](https://github.com/lunagreen705/IWT/actions/runs/52572301351)、[Windows/Linux 原生與解壓](https://github.com/lunagreen705/IWT/actions/runs/52572291703)及[Windows RC](https://github.com/lunagreen705/IWT/actions/runs/52572295327)均通過。加入新 VFX 的版本須獨立回歸，進度以 [HANDOFF](HANDOFF.md) 為準。

## 快速開始

**零 AI 用量的首選入口：Windows 雙擊 [IWT-Start.cmd](IWT-Start.cmd)，Linux／macOS 執行 `sh IWT-Start.sh`。** [離線製作中心](editor/production.html) 與 [操作手冊](docs/offline-production.md) 集中第一部寫稿、候選素材接收、逐場演出對接、核准媒體、品質檢查、本機私人試玩及備份還原。工具不呼叫模型、不需 GitHub Actions；本機建置需自行備妥開發環境。

- **離線編輯器**：下載完整倉庫，Windows 雙擊 [IWT-Editor.cmd](IWT-Editor.cmd)，Linux／macOS 執行 `sh IWT-Editor.sh`。亦可直接開啟 [workspace.html](editor/workspace.html)，不需登入。操作與建置見[編輯器手冊](editor/README.md)。
- **Ren’Py 原型**：用 Ren’Py 8.6.2 Launcher 開啟完整專案資料夾，啟動 IWT。原始碼可用八鏡候選圖；私人 QA 包僅包括核准引擎素材。
- **最新私人試玩包**：以當次完整 Windows RC 驗收及總監收到的實際封包為準。未完成新演出驗收前不引用已淘汰的下載包；開啟 `IWT.exe` 後選擇第一部 DOS 0.10。

| 操作／入口 | 用途 |
| --- | --- |
| 第一部試讀 / Narrow Islands | 正式第一部：DOS 0.10 開場 → 第 1–13 章 |
| 新遊戲 | 保留既有 0.11 原型：04-B → 第一章扉頁 → 獨立玩法試段 |
| 獨立試演 | 開場、八鏡、角色立繪、六人主場、留痕、圖紙等 |
| 點擊／空白、L、A、Tab、H、M | 補完／前進、閱讀紀錄、自動、快轉、隱藏介面、靜音；選項 A/B 或 1/2 |
| PageUp、Esc、F5、F9 | 回退、暫停、快速存讀 |

12/29 23:37 總監拍板：正式 W-17 以第一部第 5 章的舊圖多出一扇窗為準，現行圖沒有該格；舊試段同為原圖獨有窗，但正式圖紙、座標與演出須獨立審核，不直接套用原型互動。

## 製作文件

- [總監定案 Q1～Q67｜人物、留痕與後日談（劇透）](docs/creative-decisions-q01-q67.md)

| 類別 | 入口 |
| --- | --- |
| 作者與故事 | [原稿](writing/opening-04-b.txt) · [分場閱讀](writing/opening.md) · [V6 設定](docs/narrative-v6.md) · [世界與角色](docs/world-and-cast.md) · [埃斯特](docs/protagonist.md) · [人物關係](docs/relationships.md) |
| A 組創意內容 | [美術規範](docs/art-direction.md) · [角色美術](docs/character-art-standard.md) · [角色差分](docs/character-performance-standard.md) · [事件 CG](docs/cg-art-standard.md) · [背景](docs/backgrounds.md) · [聲音](docs/sound-direction.md) · [音樂](docs/music-direction.md) |
| 原始交件 | [A01/A02/Sprites 總索引](art/source-import.md) · [視聽審查](art/source-preview.html) · [立繪組合工具](art/sprites/index.html) · [PSD 原檔](art/a02/source/) |
| 美術檢視及素材 | [美術圖錄](art/README.md) · [A05 試鏡](art/a05/README.md) · [A06 校色](art/a06/README.md) · [六人對照](art/design/approved/cast-lineup.png) · [素材清單](docs/assets.csv) |
| B 組技術開發 | [開發路線](docs/b-engineering-roadmap.md) · [工程模組](docs/engineering.md) · [第二階段](docs/b-phase2.md) · [技術交付](docs/b-technical-handover.md) · [角色接入](docs/b-character-integration.md) · [VFX 技術庫](docs/b-vfx.md) · [第一部 VFX 逐場配置](docs/part1-vfx-director-map.md) · [完整 VFX 與反向印記](docs/part1-vfx-completion.md) · [48 項驗收矩陣](docs/b-acceptance-matrix.md) |
| 日常開發 | [交接](HANDOFF.md) · [雙組製作計畫](docs/production.md) · [開發規則](AGENTS.md) · [製作與回測](docs/development.md) · [倉庫導覽](docs/repository-guide.md) |
| 獨立互動試演 | [網頁入口](web/index.html) · [六人彩窗](web/cast.html) · [顯色](web/06.html) · [VFX 實驗室](editor/vfx.html) |

總監負責原作、編劇和最終審核。A 組製作內容、B 組維護引擎和工具。請勿把候選素材或技術試段當成正式敘事。

提交前執行 `python3 tools/verify.py` 與 `python3 tools/verify.py --base HEAD`，每次提交更新 HANDOFF。原始三份 ZIP 留在檔案庫，倉庫保存選用素材、原件編輯庫與程式；歷史版本和未採用草稿見[保存規則](docs/repository-guide.md)。
