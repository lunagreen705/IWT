# 《我也想知道》開發交接

我也想知道 · I Wonder, Too（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.11-study

- 更新日期：2026-12-29
- 本版變更：22:15 已完成第一部文字／立繪排演雙平台及回歸驗收，回填最新私人試玩包；本次僅修正交接摘要與文件，遊戲程式、素材和作者文本不變。上一提交：第一部文字／立繪排演補上6次原稿明示、已核准A03/A04同組基礎立繪及2次hide；未知發言人不加人物名，埃斯特第一人稱頭像保留。原稿音畫指示[逐項備忘](docs/part1-cues.tsv)215條，待匹配A組核准素材，不將待審圖或夜裝換成成品。上一提交：新增第一部 Narrow Islands 完整文字試讀（序章＋13章，610 blocks，9組 A/B，18 flags）；保留原型、舊04-B、原始素材及作者未核准演出，依[試讀說明](docs/part1-reading.md)維持 A04 核准頭像與靜音暗底。第5章 W-17「舊圖多」與既有V6待作者核對，原句未改。上一輪：埃斯特改名完整驗收回填，三工作流全數通過；原 148 個來源檔與資產路徑保持原樣。此提交僅交接文件。更名後重建由 trace_art.rpy 產生的 glass-geometry.js 來源雜湊，32 組繪圖幾何及原圖不變。20:14 總監正式將 01 改名埃斯特・魏斯（Esther Weiss），同步人物資料、劇情規範、遊戲顯示／DOS 代碼 E.WEISS、編輯器、審稿頁及回歸測試；保留技術 ID `nora`、圖片路徑、原始入庫附件、存檔目錄與主線原稿。舊稿角色標籤仍可匯入，新稿顯示新名。依總監 20:05 最新設定，確認埃斯特也能主動染色其他人物；只同步人物、關係、V6、介面及 VFX 規範。B63 無色雙向提示維持現有技術，不聲稱反向染色旗標、色彩與觸發已實作，未修改原稿、素材、遊戲程式或上一輪 A01/A02/Sprites 入庫。依總監指示合併 A01/A02/Sprites 原附件 148 個原檔（逐位元核對）：A01 13 組 OGG/WAV、六套場景特效、三視圖／細節／色票／光影；A02 原 12 份十層 PSD、三組音效、六套主場框、五人彩窗、W-17 圖紙、標題及背景；原版 Sprites 完整 108 格組合及匯出工具；九張 CG 原 PNG。新增[視聽審查](art/source-preview.html)及[合併來源清單](art/source-import.md)。既有需求 17 個從未交轉為待審，另新增 117 個媒體列。沒有覆寫 A05/A06、B 組技術、最新版 04-B 或改正式白名單；全部是原件入庫及待接入，非已核准發行。保留最新倉庫導覽、原始三 ZIP 保存及 B 組工作。12/29 19:07 總監最新序章已逐字接入（87 行原文、72 頁、六事件、八鏡、三行扉頁題字）。A06 是 70 格神韻校色及九張 CG 的審稿庫（原檔保留）；B61～B63 差分、A03/A04 原型角色與 11 種純程式 VFX 已驗收。完整歷次變更保存於[整理前交接快照](https://github.com/lunagreen705/IWT/blob/770258839a0f9138d144a11d7b55b2eed5c221ae/HANDOFF.md)，不再逐次堆疊於本頁。
- 測試結果：22:15 第一部文字／立繪排演（e5e26fa）靜態512路線、A/B 兩條完整原生路線、6次立繪與站位斷言、隔離編輯器及雙平台解壓包均通過：[整庫](https://github.com/lunagreen705/IWT/actions/runs/52536744486)、[Chromium](https://github.com/lunagreen705/IWT/actions/runs/52536770312)、[Windows/Linux](https://github.com/lunagreen705/IWT/actions/runs/52536763534)。[Windows 私人包](https://github.com/lunagreen705/IWT/actions/runs/52536763534/artifacts/18150953838)（2027-01-05 22:14 台北有效）／[Linux 私人包](https://github.com/lunagreen705/IWT/actions/runs/52536763534/artifacts/18151736664)（2027-01-05 22:12 台北有效），非正式發行。基線三工作流亦已完成。此次提交僅回填驗收文件，未改作者原稿／程式／素材。上一提交：第一部生成稿核對與512組靜態路線、旗標、視角測試通過；本地無完整 Git 工作樹／Ren’Py SDK，整庫及新增兩條原生A/B路線待CI；桌面包白名單已納入兩個第一部引擎模組。上一輪：首輪整庫及雙平台靜態檢查因玻璃幾何生成稿仍指向更名前注釋雜湊未通過；已重建並實測全部 32 組幾何一致；[整庫](https://github.com/lunagreen705/IWT/actions/runs/52520374854)、[離線 Chromium](https://github.com/lunagreen705/IWT/actions/runs/52520385224)、[Windows/Linux 原生與隔離排演](https://github.com/lunagreen705/IWT/actions/runs/52520379774) 重測均通過。[Windows 私人包](https://github.com/lunagreen705/IWT/actions/runs/52520379774/artifacts/18145540082)／[Linux 私人包](https://github.com/lunagreen705/IWT/actions/runs/52520379774/artifacts/18144407720) 至 2027-01-05 晚間有效。本次更名本機核對現行文字、來源 148 原件未被改動、兩種舊名與新名匯入均對應同一 ID；生成稿核對與八組 Node 編輯器回歸已通過。整庫、Windows/Linux 與 Chromium 已通過。本次只更新設定與交接，無程式或素材變更；整庫交接檢查由 GitHub 工作流執行。本機 148 個來源與 ZIP SHA-256 一致；12 PSD 真實通道解碼共 120 層、預設可見性、108 格 RGBA 遮罩重組與原圖一致；16 組 WAV／OGG 格式及長度、六套場景圖集、六套主場圖集、五人彩窗、W-17 5204 個差異像素（限第 05 格含外框）均核對。視聽頁 Node 模擬驗證 16 音檔配對、293 格取樣、50 個真實路徑；134 個本次變更的媒體列檔頭／尺寸通過，原 55 引擎列與六鏡原清單不變。新增標準庫來源雜湊檢查納入整庫。未在本機跑實際 Chromium 或 Ren’Py，本機無完整 Git 工作樹，整庫驗收交由 GitHub 工作流。新版 04-B [整庫 CI](https://github.com/lunagreen705/IWT/actions/runs/52508099469)、[Chromium](https://github.com/lunagreen705/IWT/actions/runs/52508127517)、[Windows/Linux 原生與隔離排演](https://github.com/lunagreen705/IWT/actions/runs/52508122978) 全過；[Windows 包](https://github.com/lunagreen705/IWT/actions/runs/52508122978/artifacts/18140680443)／[Linux 包](https://github.com/lunagreen705/IWT/actions/runs/52508122978/artifacts/18138199254) 有效至 2027-01-05 晚間。B61 [94 格四景瀏覽器回歸](https://github.com/lunagreen705/IWT/actions/runs/52480744754)、[B62/B63 雙平台原生](https://github.com/lunagreen705/IWT/actions/runs/52479456194) 已通過。
- 未完成：第一部正文已接入文字試讀；正式聲畫逐場接入、夜裝、獨立特寫（總監另定）、事件 CG／背景審稿與實機及正式音效已有原件待審，混音與正式接入尚待核准；遠處翻頁與配樂未製作。A06 的跨版本比例、頭形與墨線差異尚需視覺核對，9 張 CG 候選需總監核定。V6 中段事件、02～05 去向、W-17 遺物與 06 保護方法未定，不擅自補寫。
- 下一步：B 已驗收第一部文字／立繪排演及逐場演出清單，待 A 核定素材；A 依 [A06 校色審稿](art/a06/README.md) 選片與試聽已入庫序章聲景，核對圖紙、特效與缺件；B 完成本次倉庫整理與整庫資料核對，維持 0.11-study 私人試玩，待總監核定 W-17 與 A 核准交付逐場接入。B58 的[通用編輯器](https://github.com/lunagreen705/Universal-Game-Editor)屬獨立專案，兩個遊戲的既有工具不搬遷。

## 雙組並行任務

| 團隊 | 狀態 | 當前任務 | 交付物 | 驗收條件 |
| --- | --- | --- | --- | --- |
| A 創意內容製作部 | 進行中 | [A06 校色審稿](art/a06/README.md)已完成第一輪；續核跨版身份與比例、挑定必要的局部重繪及九張 CG 的敘事價值。04-B 視聽製作。已查 20／38 的織物、54／55 的銀杏與 70 的門縫，對過音效頁次及圖紙座標。`sfx_error09`、`sfx_glass` 與兩張圖紙已入庫，接續聽審與疊圖審查、補翻頁聲。 | [原件合併](art/source-import.md)、[視聽審查](art/source-preview.html)、[A06 對照](art/a06/index.html)、[CG 審稿](art/a06/cg-review.md)、[聽樣與規格](docs/sound-direction.md)、[圖紙與審鏡](docs/art-direction.md)、[事件 CG 規範](docs/cg-art-standard.md)、[長廊試曲](docs/music-direction.md)、[素材清單](docs/assets.csv) | 兩聲各有單一起音與清楚尾音，記錄來源。原圖獨有一窗，六扇共用窗對齊。先驗無配樂版再比較試曲；CG 核對原立繪身份、繪本媒材、連戲及 720p 疊框。 |
| B 遊戲技術開發部 | 進行中 | 倉庫導覽、原始附件保存索引與現行素材／引擎狀態同步；B60–B63 及最新 04-B 雙平台已驗收，維持正式接入準備。 | [倉庫導覽](docs/repository-guide.md)、[第二階段工程](docs/b-phase2.md)、[編輯器手冊](editor/README.md) | 不搬移或刪除依賴檔、三份原始 ZIP 保留；清單路徑與文件一致。第一部文字／立繪排演已雙平台驗收；B 持續逐場演出核對，正式夜裝與特寫待總監及 A 組交付。 |

A 組管理創作規範、審核與缺件，B 組維護 [技術規格](docs/engineering.md)、程式及接入路徑。A 可先用原圖與分鏡審查，B 用現有線稿與靜音獨立回測。同步前核對最新 main 與 PR，按 ID 合併清單，兩組進度都留在同次提交的本檔。[歷次交接](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md)

## 第一輪製作範圍

以下 419 項為倉庫現行 `docs/assets.csv`；已完成不等於已接入。待審合計 332（A06 81、A05 116、早期三姿 1、本次原件 134）。

| 清單狀態 | 本輪判讀 | 後續處理 |
| --- | --- | --- |
| 已完成 83 | 55 個引擎素材（含 B62 的 45 個來源 PNG 位元一致接入）、1 個網頁素材、17 個參考檔與 10 張待接入圖（含舊六人基礎立繪），限其目前用途。 | 背景仍須選稿。正式發行前核對權利，保留兩張作者 WebP 為參考。打包依「使用」欄。 |
| 待審 81 | [A06](art/a06/README.md) 校色審稿庫 | 70 個透明 PNG（17 完整＋53 差分）、9 張 WebP CG 候選、2 張 JPG 對照；不接入引擎。 |
| 待審 116 | [A05](art/a05/README.md) 分層試鏡素材 | 94 格狀態與輔助頭像共 116 個 PNG，非引擎圖集。 |
| 待審 1 | 埃斯特舊三姿參考 `ref_nora_01` | 平常、看鑰匙、插袋微笑。與已定稿 `spr_nora_01` 分開，僅保留歷史參考。 |
| 需修正 2 | `bg_04b_room`、`bg_corridor` 的酒紅織物重複。 | 建議機室改灰書袋、長椅保留原狀；原圖均保留。 |
| 待審 134 | [原件合併](art/source-import.md)：17 個原未製作需求到稿，117 個媒體列新增。 | 音效 OGG、圖紙、字標及主視覺待接入；PSD、圖層及其他原稿參考。 |
| 尚未製作 2 | `sfx_page` 遠處翻頁、`bgm_old_wing` 候選配樂。 | 保留缺件靜音策略；正式 V6 差分另按場次開單。 |

- **聲音**　先驗 `sfx_error09` 和 `sfx_glass`。長廊甲案保留鍋爐與遠處翻頁，乙案只加 `bgm_old_wing`。第 54 頁撤去所有循環，55 若換圖不重播。68 遠鐘與銅膠囊分道，70 不重觸發。設定頁依實際可載入音檔顯示靜音狀態。
- **畫面**　現況第 68 頁回用長廊。A 組提案回到蒙塵拱窗，第 70 頁再轉門縫。試片比較主線 30% 與八鏡各自的不透明度，避免重複壓暗。提示文字完成後單色游標閃動，減少動態時保留靜態底線。
- **試段**　深夜先出現帶或不帶留痕的選項，選擇留下才可疊圖。兩路不靠聲音提示正確窗位，先收起圖紙也能結束。試用圖號不推定開場禁用字元。[創作規範](docs/art-direction.md)記錄 1114 × 300 工作台與七格點選位置。

## 美術交接

- **A01／A02／Sprites**　[原始素材索引](art/source-import.md)、[Sprites](art/sprites/index.html) 與 12 份 PSD 可供歷史差分修改，原始 ZIP 仍留檔案庫；不取代 A05/A06 或 A03/A04 原型。

- **A06 美術統一**　[半身對照試鏡](art/a06/index.html)預設原版與校正版，也可對照 A03。色彩與墨線已有第一輪修整，不等於重畫五官或角色定稿；[CG 候選](art/a06/cg-review.md)適用保留構圖及局部材質審查。

- **六人定稿**　[同框對照](art/design/approved/cast-lineup.png)與[原圖目錄](art/design/approved/)是正式造型來源；同圖幅與腳底只比較風格；總監 10:12 已另定身高與頭身原值，見[詳細角色美術規範](docs/character-art-standard.md)。衍生差分另存，不覆寫原始母圖；B62 依總監指示接入 A03/A04 同組至現行原型，舊八表情圖集保留為缺件保護。V6 正篇使用五名互動角色立繪、埃斯特灰階頭像及 CG、06 日夜雙造型。

- **看圖**　下載完整倉庫，開啟[互動圖錄](web/art.html)檢視道具與十四張背景。道具畫風為歐陸古典博物圖鑑 50%、復古工業技術插畫 30%、日系懷舊手繪 20%。
- **場景與版本**　獨立 0.7-bg01 的原圖在 [backdrops](game/art/backdrops/)。六張供 04-B，另有八張場景備選。舊試作的開場腳本不併入遊戲。0.11 主線仍使用暗底、無色窗紋及原教室。保留[六事件與八次換景對照](docs/backgrounds.md)，尤其是 `op05_return` 目前回用長廊，試作則先回拱窗再看門縫。換圖時保留原有存檔頁次，避免重送聲音事件。

## 試玩交接

- **正常進度**　「新遊戲 → 04-B → 第一章扉頁 → 進入試玩」。沿用 0.8 的 `IWT-Archive-08`，辨識手動存檔後回到對應頁次或試段節點。F5 快存、F9 快讀，三種存檔各六格。L 看紀錄、A 自動、Tab 快轉已讀、H 隱藏。設定獨立於劇情，讀檔不會把字速和顯色方式改回去。
- **對照兩條路**　「獨立試演 → 檢索／圖紙對照」不寫進度。先選「等一下」，重玩時選「先去機房」。不翻卡片時，兩次都能查到兩版圖紙，只有前者聽過維拉的「再一分鐘就好」，夜裡框底留下綠線。`W-17` 是試用圖號。
- **直接看留痕**　「獨立試演 → 留痕／借閱卡背面」。只讀回想不染色。跟著做一次，再選「翻看借閱卡」可疊加。這一幕按最後一次主動模仿換措辭，五人的窗格各保留一份。看圖或收起圖紙都可選「翌晨／翻開筆記」。要存檔，從「新遊戲」進入深夜再翻卡。
- **交付範圍**　B 組另交 0.11 桌面 ZIP，倉庫保留原始碼與建置工具。試段展示玩法，保留作者決定第一章的空間。配樂、環境和音效以暫存靜音檔驗觸發、讀檔與停止，正式混音仍需聽測。
- **0.11 基準**　W-17 已支援五人留痕。326 種排列、1,630 次變更與畫面核對通過，Linux 已讀回 0.10 手動舊檔，回想快存與翌晨讀回另驗 20 項。真人初讀和指定重玩分開記錄，初讀不提示留痕或窗格答案。
- **B 組歷次驗收**　0.8-study 已修復關閉確認與四次「好奇」的排版。Ren’Py 8.6.2 Linux 離屏 Lint、五組流程、重啟讀檔與靜音聲道測試通過。PC 包解壓後 Linux 版回測 57 項通過，0.9 補 Windows 自動驗收。新遊戲完成後可查看扉頁、查圖及結束的時間，機器測試不計入真人成績。

後續文字校對保留[六種試句](docs/play.md#同一個選擇)與[舊翼知情表](docs/relationships.md#熄燈後的舊翼)。檢查維拉的口氣與洛朗在重讀時才聽得出的伏筆。

## 0.10 延續功能

- **主場與口氣**　「獨立試演 → 六人主場與口氣」。按 1～6 切換，T 觸發，R 清除。完整倉庫從既有彩窗 SVG 顯示六窗。PC 包僅以現有無色窗示意，不夾帶審稿圖。W-17 試段已支援五人。06 的橙紫痕跡保留，強制替換玩家選項只供主場示範。
- **學院與時段**　選定白天、黃昏或深夜直接測 W-17。輸入圖號或借閱索引圖名。「本局線索」保留尚未送出的查詢，回退時跟著本局還原。其他地點沒有自編的新事件。
- **排演與回顧**　04-B 可按頁試讀，先看單次聲音是否應觸發。只有主線走完開場或試段才開啟重讀。回顧只記本機完成狀態，正式 CG 與音樂不以候選圖或測試音檔代替。兩種試玩收尾不算正式結局。
- **0.10 基準**　B9～B14 的 [Windows 驗收](https://github.com/lunagreen705/IWT/actions/runs/52252850435) SDK 170、成品 70，Linux SDK 187、成品 70，詳見[試演與回顧](docs/development.md#010-試演與回顧)。
- **舊版基準**　0.9 完成 B4 桌面自動測試和 B5～B8。[Windows](https://github.com/lunagreen705/IWT/actions/runs/52251556519) SDK 112、成品 62，Linux SDK 124、成品 62，均通過。詳見[驗收紀錄](docs/development.md#09-桌面版驗收)。

## 接手先讀

- **人物**　[六人檔案](docs/world-and-cast.md) · [人物關係](docs/relationships.md) · [埃斯特](docs/protagonist.md) · [史坦因姊妹](docs/stein.md)。01 埃斯特與 02 維拉同讀檔案檢索與系統編目科。03 米拉的學籍仍是提案。04 洛朗記得埃斯特遺忘的往事。05 基甸與維拉另有私交。06 奧蕾莉亞無條件地愛埃斯特，橙紫覆寫與對決等暗線仍是提案。
- **開場**　[04-B 原稿](writing/opening-04-b.txt) 為 12/29 19:07 最新交付；五段畫面、87 行可讀正文、三行尾頁題字逐字保留，依節拍合成 72 次閱讀，六事件與八鏡不移位。保留「快到連自己都來備忘」等原句，不擅改。[舊稿](writing/drafts/opening-05.md) 的朋友未指定為五人之一。
- **介面**　[六人試演](web/cast.html) 按 1～6 選主場，T 看轉折，R 重設。覆寫示例未列入劇本。[主場、留痕與情緒](docs/interface.md) 各自控制；[好奇、欣喜顯色](web/06.html)沿用 04-B 原稿。
- **素材**　[圖錄](art/README.md) 有姊妹各八格表情，程式索引 0～7 對應畫面 01～08。四版早期 Ren’Py 專案、web/00～03 與早期讀者概念圖已移出現行工作樹；[固定 Git 快照](https://github.com/lunagreen705/IWT/tree/1494fce7387a2dc367c2dd8861c357328771592a)保留可復原版本。[原始附件保存索引](docs/repository-guide.md#原始附件) 記錄 IWT-A01.zip、IWT-A02.zip 與 IWT-Sprites.zip 均保留於檔案庫，不進 Git 工作樹。IWT-Expressions.pdf、IWT-0.5.zip 是舊附件。IWT-Writer.zip、IWT-Story.docx 未合併。整合前核對 game/story/ 與 local/ 同名副本，避免帶入私人稿或覆蓋 04-B。

## 驗收與交付

1. 先核對 [main](https://github.com/lunagreen705/IWT/tree/main)、最新提交與未合併 PR。見 [README](README.md)、[開發規則](AGENTS.md)、[製作說明](docs/development.md)。
2. 交付前跑 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`。提交後改用這批變更之前的提交作基準。檢查交接可另跑 `python3 tools/test_handoff.py`。推送後核對主分支、短碼和交接內容。
3. 開場修改後用 `python3 tools/build_opening.py` 重建[閱讀版](writing/opening.md)和[引擎稿](game/opening.rpy)，加 `--check` 校對。顯色句同步到 [cues.js](web/ink/cues.js)。
4. 修改素材執行 `python3 tools/check_assets.py`，重建 `python3 tools/build_catalog.py` 並用 `--check` 核對。可載入 `@napi-rs/canvas` 時，用 `node tools/test_cast.cjs` 回測六人主場橫直版，另跑 `node tools/test_art.cjs` 檢查道具及背景圖錄。
5. [桌面版驗收](docs/development.md#011-五人留痕)列出引擎、靜音聲道、截圖與打包指令。實機再核對主場與字色、退出確認、讀回和遮字。
