# 《我也想知道》開發交接

我也想知道 · I Wonder, Too（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.11-study

- 更新日期：2026-12-29
- 本版變更：修正 Windows RC 官方 Ren’Py 產包後自動生成的 build_info.json：僅該確切路徑、空 info、可信名稱／版號及合理時間能通過，其他 JSON 與私人資料繼續拒絕。更新 Chromium cue 測試依現行核准素材清單精確核對實檔比例（原測試固定 1/1 已過期）。此修正不改原稿、媒體對接或 UI。依總監指示製作第一部私人發行候選，23:37 W-17 舊圖多格決議、23:39 核准實體成對圖、23:46 核准 19 個非人聲音效＋4 張場景圖；23:51 核准增加拱窗、教室及同一閣樓的三組連戲調光／構圖。保全原件及 SHA-256，29 條指定媒體 cue 用 v2 見證對接，W-17 兩條專用成對顯示獨立處理；DOS 游標、框線、明示轉場、短停留、局部幾何 VFX、慢推依原稿觸發。第一部優先入口、已核准上半身立繪與背景連續構圖、閱讀介面、快轉、大字、隱藏文字、鍵盤選擇與原型分離；新增 Windows 私人發行候選門檻及原生／解壓驗收，絕不自動正式公開發行。原作者 610 blocks／9 組選項／18 flags 保留。詳見[候選發行驗收](docs/part1-release.md)、[素材核准](docs/part1-asset-approval.md)、[程序演出](docs/part1-performance.md)、[對話介面](docs/part1-ui-rc.md)。
- 測試結果：先前 215192e [整庫](https://github.com/lunagreen705/IWT/actions/runs/52548305721)、[Chromium](https://github.com/lunagreen705/IWT/actions/runs/52548320154)、[Windows/Linux 原生](https://github.com/lunagreen705/IWT/actions/runs/52548327228)均通過，057cae 設定文件[交接 CI](https://github.com/lunagreen705/IWT/actions/runs/52554593743)通過。557ca7c 整庫[通過](https://github.com/lunagreen705/IWT/actions/runs/52557820796)；Chromium 32/33，現行素材數量使舊測試錯報；Windows RC 官方 SDK Lint/建置通過但封包稽核拒絕 SDK 標準 build_info（[原驗收](https://github.com/lunagreen705/IWT/actions/runs/52557850429)）。本次修正的合成正負回歸通過；新原生與瀏覽器重驗待 CI。本次局部工作樹已驗作者全文／512 靜態路線、程序化演出與核准 W-17 原件 SHA、29 媒體見證、介面靜態、發行門檻與模擬 SDK 離線 QA；整庫及 Windows/Linux 實際原生與解壓候選待新提交 CI，不能以合成或靜態測試冒充實機。
- 未完成：第一部可全章試玩；29 條可綁媒體 cue、2 條 W-17 專用成對與程序化演出已接入，其他場景、CG、夜裝、獨立特寫、聲音等仍需 A 組補件／最終審稿。候選私人包尚須原生、真人讀完及權利／總監核定，未正式發行。第二部上下冊（14–25 章）已收到，未納入本次第一部執行稿。
- 下一步：完整 CI 回歸與私人 Windows RC 產包，實際驗收原生對話、快轉、W-17 兩路、存讀、混音及缺件報告；由總監核准最終聲畫、全篇實機與確切封包。A 組繼續補正式缺件，B 組保全原件及無 AI 離線流程。

## 雙組並行任務

| 團隊 | 狀態 | 當前任務 | 交付物 | 驗收條件 |
| --- | --- | --- | --- | --- |
| A 創意內容製作部 | 進行中 | [A06 校色審稿](art/a06/README.md)已完成第一輪；續核跨版身份與比例、挑定必要的局部重繪及九張 CG 的敘事價值。04-B 視聽製作。已查 20／38 的織物、54／55 的銀杏與 70 的門縫，對過音效頁次及圖紙座標。`sfx_error09`、`sfx_glass` 與兩張圖紙已入庫，接續聽審與疊圖審查、補翻頁聲。 | [原件合併](art/source-import.md)、[視聽審查](art/source-preview.html)、[A06 對照](art/a06/index.html)、[CG 審稿](art/a06/cg-review.md)、[聽樣與規格](docs/sound-direction.md)、[圖紙與審鏡](docs/art-direction.md)、[事件 CG 規範](docs/cg-art-standard.md)、[長廊試曲](docs/music-direction.md)、[素材清單](docs/assets.csv) | 兩聲各有單一起音與清楚尾音，記錄來源。原圖獨有一窗，六扇共用窗對齊。先驗無配樂版再比較試曲；CG 核對原立繪身份、繪本媒材、連戲及 720p 疊框。 |
| B 遊戲技術開發部 | 進行中 | 第一部私人正式候選、29 條核准聲畫 cue、成對 W-17、程序化演出、閱讀與快轉、發行門檻。 | [發行驗收](docs/part1-release.md)、[介面](docs/part1-ui-rc.md)、[資產工作表](docs/part1-asset-approval.md)、[離線操作手冊](docs/offline-production.md) | 無未核准素材、完整原稿與分支、原生及解壓驗收、總監最終審核。 |

A 組管理創作規範、審核與缺件，B 組維護 [技術規格](docs/engineering.md)、程式及接入路徑。A 可先用原圖與分鏡審查，B 用現有線稿與靜音獨立回測。同步前核對最新 main 與 PR，按 ID 合併清單，兩組進度都留在同次提交的本檔。[歷次交接](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md)

## 第一輪製作範圍

現行 `docs/assets.csv` 為 461 項：已完成 109（81 引擎）、待審 348、需修正 2、尚未製作 2。本輪保全兩張 W-17 及 24 個核准媒體的正式複本、原檔與 16 個外部 ZIP 來源原件。下表保留 419 項時點的歷史範圍，非本版統計；核准與實際引用以 [29 條 v2 見證](writing/part1-bindings.json) 及[缺件工作表](docs/part1-asset-approval.md)為準。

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
