# 《我也想知道》開發交接

我也想知道 · I Wonder, Too（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.11-study

- 更新日期：2026-12-29
- 本版變更：最新 04-B 序章驗收回填；原稿、引擎、編輯器與既有事件錨點實機通過，私人測試包已更新。僅更新本交接紀錄。12/29 19:07 總監最新序章原稿逐字接入；87 行正文按原行序合為 72 閱讀頁，新增三段句點節拍、更新終端短訊與獨白、保留六次事件及八鏡／存檔座標，第一章扉頁增加原稿三行題字，重建閱讀稿及離線編輯器排演參照。未新增美術或音檔，未改第一章其餘劇情。A06 第一輪美術統一完成：A01/A02 的 70 格指定神韻按 A03 角色固有色及墨線做非生成式修整（17 張完整姿勢＋53 塊差分）；A03/A04 24 格不改。新增九張既有 CG 校色候選、原修對照與獨立試鏡，共 81 個待審／參考媒體。零新生圖，保留原始比例、人物動作、透明輪廓、舊原檔與遊戲接入。見 [A06 交件](art/a06/README.md)及[CG 審稿](art/a06/cg-review.md)。B61–B63 完成雙平台與真實瀏覽器驗收交付，僅更新驗收紀錄及私人包連結；B61 瀏覽器像素讀回驗收修正：獨立 Chromium 測試程序允許本地檔同源讀回，不改實際 A05 頁面或網路權限。B61 實際 A05 試鏡快速切換、重設及 94 格四景 QA；B62 依總監 16:01 正式原型接入五人 21 身體、六人 24 頭像（45 個原 PNG 位元一致；諾拉僅頭像、A01/A02 保留不混搭），既有白天維拉／雙人試演等改為 A03/A04 同組，未有對應差分用本組母圖；新增原生角色試看。B63 依 16:04 指示追加諾拉無色觀測／互相影響、奧蕾莉亞橙色向外／紫色向內四種純程式 cue；不改任何劇情狀態、無新圖。B62 僅變動引擎接入及資源索引、B61 試鏡 UI，原 A05 PNG、原作與 V6 正式未完成章節均保存。總監確認事件 CG 延續原人物繪本畫風，已制定[事件 CG 詳細製作規範](docs/cg-art-standard.md)與共用提示、低成本分鏡、六人表演、交件及審稿標準；連結至既有美術規範和圖錄。只更新文件，未產生新圖、未接入正篇、未增加 V6 張數配額。B60 追加敘事 VFX：紙塵、無色窗光、已取得留痕的幾何回響；時間軸和獨立試看片，保留原四特效、不用新圖、不修改正式劇本、game/、art/ 或 A05。新增三種效果點線面低對比與靜態設定，原生只讀實際留痕。A05 補齊素材清單 116 個檔案（待審／參考），僅供試鏡。A05 依總監指定封存 39 格 A01 表情、6 個招牌動作、25 格 A02 特姿、A03 六張繪本母圖及 A04 新增 18 格。僅供[六人試鏡](art/a05/README.md)，未變更遊戲或 B 組。B59 一鍵離線啟動及 Windows／Linux 原生建置已驗收，啟動 Windows cmd／Linux macOS sh、離線環境診斷及一鍵私人 QA（預檢＋建置＋Lint＋核對包），不安裝、不下載、不覆寫正式倉庫。B57 排演原生特效減載（膠片／異常按原刻度重畫，粒子種子與同刻度數值重用），保留原幾何。B56 長劇本路線索引及稀疏頁檢核，不改劇情狀態。B55 原生隔離排演可攜 JSON 進度匯出及作者核對後恢復新版頁面，禁止恢復私人排演打包。B54 Editor 0.31 穩定場次／頁面 ID、作者試讀路線與狀態重放；原生存檔 ABI v4 僅相同生成程式與素材共用命名空間。B53 私人差分技術檢核及 B52 敘事檢核已交付；[神韻優先的角色差分提案](docs/character-performance-standard.md)已依總監選號另存 A05；此回合 A03/A04 接入現行 0.11 原型、正式 V6 正文不變，A01/A02 仍為審稿。
- 測試結果：本次新版原稿與 Ren’Py／編輯器逐句比對、72 頁／六事件／八鏡錨點、生成物一致性本機通過；[整庫交接](https://github.com/lunagreen705/IWT/actions/runs/52508099469)、[離線 Chromium](https://github.com/lunagreen705/IWT/actions/runs/52508127517)、[Windows/Linux 原生與隔離排演](https://github.com/lunagreen705/IWT/actions/runs/52508122978) 全部通過；[Windows 私人試玩包](https://github.com/lunagreen705/IWT/actions/runs/52508122978/artifacts/18140680443)、[Linux 私人試玩包](https://github.com/lunagreen705/IWT/actions/runs/52508122978/artifacts/18138199254) 的有效期限至 2027-01-05 晚間（台灣時間）。A06 本機 70 格解碼與原透明輪廓逐格驗證、17/53 親本及差分邊界、81 個新增媒體的解碼和清單檢核通過；Node 模擬 Canvas 936 組操作、164 個實際素材路徑通過。此輪本機 Chromium 執行檔缺失，未作真瀏覽器與原生驗收；未取得完整 Git 工作樹，整庫與基準驗證交 GitHub 交接工作流。B61 初次完整 Chromium 測試在 file:// Canvas 像素讀回受同源限制，非圖片無法呈現；測試專用 Chromium 參數修正後重跑全數通過，仍維持 offline 與零網路要求。B61–B63 主分支整庫交接已通過。B60 [整庫](https://github.com/lunagreen705/IWT/actions/runs/52477565497)／[全 Chromium](https://github.com/lunagreen705/IWT/actions/runs/52477582291) 通過，[Windows／Linux 原生完整驗收](https://github.com/lunagreen705/IWT/actions/runs/52477586820) 皆通過。B63 本機 1824 組跨端幾何及兩個真 Chromium 試看頁通過。B61 [真實 Chromium 29/29](https://github.com/lunagreen705/IWT/actions/runs/52480744754)（94 格、376 景別及 116 原圖引用，零網路及瀏覽器錯誤）；B62 45 個來源 PNG 位元一致、21 身體與 24 頭像、缺件回退和實際畫面／腳底，以及 B63 11 種 VFX、取得留痕限制、存讀、回退與關閉皆在 [Windows/Linux SDK、成品建包](https://github.com/lunagreen705/IWT/actions/runs/52479456194) 通過。[交接驗收](https://github.com/lunagreen705/IWT/actions/runs/52480741976) 通過。本輪核對新增規範與 V6 人物、既有素材、連結及交接欄位。因無完整本機 Git 工作樹，整倉 verify.py 兩種模式未能本機執行，含基準提交的驗證交由 GitHub 版本交接工作流。A05 [遠端交接](https://github.com/lunagreen705/IWT/actions/runs/52474564991) 已通過；B60 本機 Node 七模式與 32 子集合通過、原生／瀏覽器 1,632 組幾何值與舊四效果回歸通過；本機真 Chromium 時間軸及獨立試看片（PNG 匯出、手機寬度、零網路）通過；B60 遠端完整驗收已通過（見本段前方連結）。首次遠端檢查指出清單缺漏，補列後單獨檢查 A05 的 CSV 欄位、路徑、PNG 尺寸及 CRC。A05 94 格 RGBA 逐格比對通過。Node 模擬畫布核對 470 組呼叫，未做瀏覽器實機及 Ren’Py 驗收。未取得完整本機 Git 工作樹，整倉 verify.py 兩種模式未能本機執行，含基準提交的驗證由遠端交接工作流執行。B50 雙平台、B51 [原生四層對話](https://github.com/lunagreen705/IWT/actions/runs/52433271623)、B52 [交接](https://github.com/lunagreen705/IWT/actions/runs/52433822478)／[Chromium](https://github.com/lunagreen705/IWT/actions/runs/52433836833)、B53 [整庫真母圖](https://github.com/lunagreen705/IWT/actions/runs/52434195256) 通過。B54 [整庫](https://github.com/lunagreen705/IWT/actions/runs/52434826515)／[Chromium](https://github.com/lunagreen705/IWT/actions/runs/52434841375) 通過，[原生跨相容版本存讀](https://github.com/lunagreen705/IWT/actions/runs/52434846725) 通過；B55 [整庫](https://github.com/lunagreen705/IWT/actions/runs/52435215895)／[Chromium](https://github.com/lunagreen705/IWT/actions/runs/52435228741) 通過，[原生進度匯出與改稿恢復](https://github.com/lunagreen705/IWT/actions/runs/52436731194) 通過。B56 [整庫](https://github.com/lunagreen705/IWT/actions/runs/52435404441)／[Chromium](https://github.com/lunagreen705/IWT/actions/runs/52435495177) 通過。B57 原始幾何逐樣本回歸及[雙平台原生](https://github.com/lunagreen705/IWT/actions/runs/52436731194) 通過。上一筆僅驗收狀態的交接 CI 因未重寫「本版變更」而阻擋，本版已修訂該欄。B59 本機 Linux wrapper、SDK 優先、預檢與安全門檻通過；首輪遠端整庫與 Linux 原生通過；Windows 在暫存路徑同一性斷言失敗，已改用 canonical path，修正後 [整庫 CI](https://github.com/lunagreen705/IWT/actions/runs/52443714690) 與 [Windows／Linux 原生測試及私人建置](https://github.com/lunagreen705/IWT/actions/runs/52443717937) 均通過。
- 未完成：正式獨立特寫由總監另定；事件 CG 正式分鏡／選稿與實機疊框驗收，畫風規範已定。A06 已校色及既有墨線，跨版頭形、臉形、描線、夜裝足部仍須視覺核對與必要的局部重繪（夜裝只允許半身及近景）；9 張 CG 候選身份與連戲、真人主觀審鏡未核准。V6 三部曲的中段事件、02～05 去向、W-17 具體遺物與 06 保護手法、逐場正文、正式素材及實機。04-B 已接總監最新版，原稿用字保留；正式開場背景／音檔及聽感驗收待交。
- 下一步：B61–B63 自動交付驗收已通過，保持 0.11-study 及 V6 故事不改；交導演審查效果觸發位置，不自行接正式場次。A 依[詳細角色美術規範](docs/character-art-standard.md)審查 A06 原版與校正版、A03 母圖對照，確定每人最後 8–12 格；未核准不進遊戲；依[事件 CG 規範](docs/cg-art-standard.md)先做低成本分鏡並保留首尾鏡像製作預算；B54～B57 驗收完成；B59 雙平台重驗通過；第二階段可獨立技術項目已驗收，總監已交序章更新，後續正篇正文仍待交；A 核准素材與真人試讀後進行正式接入。B58 已依總監指示成立[獨立私有通用編輯器專案](https://github.com/lunagreen705/Universal-Game-Editor)，不修改兩個舊專案。B50 雙平台驗收已通過。

## 雙組並行任務

| 團隊 | 狀態 | 當前任務 | 交付物 | 驗收條件 |
| --- | --- | --- | --- | --- |
| A 創意內容製作部 | 進行中 | [A06 校色審稿](art/a06/README.md)已完成第一輪；續核跨版身份與比例、挑定必要的局部重繪及九張 CG 的敘事價值。04-B 視聽製作。已查 20／38 的織物、54／55 的銀杏與 70 的門縫，對過音效頁次及圖紙座標。接續製作 `sfx_error09`、`sfx_glass` 與兩張圖紙。 | [A06 對照](art/a06/index.html)、[CG 審稿](art/a06/cg-review.md)、[聽樣與規格](docs/sound-direction.md)、[圖紙與審鏡](docs/art-direction.md)、[事件 CG 規範](docs/cg-art-standard.md)、[長廊試曲](docs/music-direction.md)、[素材清單](docs/assets.csv) | 兩聲各有單一起音與清楚尾音，記錄來源。原圖獨有一窗，六扇共用窗對齊。先驗無配樂版再比較試曲；CG 核對原立繪身份、繪本媒材、連戲及 720p 疊框。 |
| B 遊戲技術開發部 | 進行中 | B60–B63 同組角色原型、差分實機、VFX 自動驗收通過；等待 A 正式正文、夜裝、獨立特寫與總監試讀。 B51、B52、B53 遠端驗收完成；B54～B57 雙平台或適用遠端驗收完成；B58 已另建獨立專案；B59 整庫與雙平台原生驗收完成。可獨立技術項目完成，後續待總監及 A 組交付內容再接入；保持接入準備。 | [第二階段工程](docs/b-phase2.md)、[編輯器手冊](editor/README.md) | 作者明確確認指紋、素材與差異，未核准不接入，隔離 Lint 非正式發行。 |

A 組管理創作規範、審核與缺件，B 組維護 [技術規格](docs/engineering.md)、程式及接入路徑。A 可先用原圖與分鏡審查，B 用現有線稿與靜音獨立回測。同步前核對最新 main 與 PR，按 ID 合併清單，兩組進度都留在同次提交的本檔。[歷次交接](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md)

## 第一輪製作範圍

以下數量是倉庫現行 `docs/assets.csv`；已完成不等於已接入。

| 清單狀態 | 本輪判讀 | 後續處理 |
| --- | --- | --- |
| 已完成 83 | 55 個引擎素材（含 B62 的 45 個來源 PNG 位元一致接入）、1 個網頁素材、17 個參考檔與 10 張待接入圖（含舊六人基礎立繪），限其目前用途。 | 背景仍須選稿。正式發行前核對權利，保留兩張作者 WebP 為參考。打包依「使用」欄。 |
| 待審 81 | [A06](art/a06/README.md) 校色審稿庫 | 70 個透明 PNG（17 完整＋53 差分）、9 張 WebP CG 候選、2 張 JPG 對照；不接入引擎。 |
| 待審 116 | [A05](art/a05/README.md) 分層試鏡素材 | 94 格狀態與輔助頭像共 116 個 PNG，非引擎圖集。 |
| 待審 1 | 諾拉舊三姿參考 `ref_nora_01` | 平常、看鑰匙、插袋微笑。與已定稿 `spr_nora_01` 分開，僅保留歷史參考。 |
| 需修正 2 | `bg_04b_room`、`bg_corridor` 的酒紅織物重複。 | 建議機室改灰書袋、長椅保留原狀；原圖均保留。 |
| 尚未製作 19 | P0 含開場 9 件環境與音效、2 張正式圖紙提案。P1 有 1 首候選配樂與 3 件試段聲音。P2 有 2 件介面音、標誌與主視覺。五名互動人物差分及諾拉頭像／CG 另依 V6 正式場次開單。 | 這些是需求及備選。實際交付前路徑留空，沒有新增遊戲事件。兩張圖紙未採用前沿用程式線稿。 |

- **聲音**　先驗 `sfx_error09` 和 `sfx_glass`。長廊甲案保留鍋爐與遠處翻頁，乙案只加 `bgm_old_wing`。第 54 頁撤去所有循環，55 若換圖不重播。68 遠鐘與銅膠囊分道，70 不重觸發。設定頁依實際可載入音檔顯示靜音狀態。
- **畫面**　現況第 68 頁回用長廊。A 組提案回到蒙塵拱窗，第 70 頁再轉門縫。試片比較主線 30% 與八鏡各自的不透明度，避免重複壓暗。提示文字完成後單色游標閃動，減少動態時保留靜態底線。
- **試段**　深夜先出現帶或不帶留痕的選項，選擇留下才可疊圖。兩路不靠聲音提示正確窗位，先收起圖紙也能結束。試用圖號不推定開場禁用字元。[創作規範](docs/art-direction.md)記錄 1114 × 300 工作台與七格點選位置。

## 美術交接

- **A06 美術統一**　[半身對照試鏡](art/a06/index.html)預設原版與校正版，也可對照 A03。色彩與墨線已有第一輪修整，不等於重畫五官或角色定稿；[CG 候選](art/a06/cg-review.md)適用保留構圖及局部材質審查。

- **六人定稿**　[同框對照](art/design/approved/cast-lineup.png)與[原圖目錄](art/design/approved/)是正式造型來源；同圖幅與腳底只比較風格；總監 10:12 已另定身高與頭身原值，見[詳細角色美術規範](docs/character-art-standard.md)。衍生差分另存，不覆寫原始母圖；B62 依總監指示接入 A03/A04 同組至現行原型，舊八表情圖集保留為缺件保護。V6 正篇使用五名互動角色立繪、諾拉灰階頭像及 CG、06 日夜雙造型。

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

- **人物**　[六人檔案](docs/world-and-cast.md) · [人物關係](docs/relationships.md) · [諾拉](docs/protagonist.md) · [史坦因姊妹](docs/stein.md)。01 諾拉與 02 維拉同讀檔案檢索與系統編目科。03 米拉的學籍仍是提案。04 洛朗記得諾拉遺忘的往事。05 基甸與維拉另有私交。06 奧蕾莉亞無條件地愛諾拉，橙紫覆寫與對決等暗線仍是提案。
- **開場**　[04-B 原稿](writing/opening-04-b.txt) 為 12/29 19:07 最新交付；五段畫面、87 行可讀正文、三行尾頁題字逐字保留，依節拍合成 72 次閱讀，六事件與八鏡不移位。保留「快到連自己都來備忘」等原句，不擅改。[舊稿](writing/drafts/opening-05.md) 的朋友未指定為五人之一。
- **介面**　[六人試演](web/cast.html) 按 1～6 選主場，T 看轉折，R 重設。覆寫示例未列入劇本。[主場、留痕與情緒](docs/interface.md) 各自控制；[好奇、欣喜顯色](web/06.html)沿用 04-B 原稿。
- **素材**　[圖錄](art/README.md) 有姊妹各八格表情，程式索引 0～7 對應畫面 01～08。四版早期 Ren’Py 專案、web/00～03 與早期讀者概念圖已移出現行工作樹；[固定 Git 快照](https://github.com/lunagreen705/IWT/tree/1494fce7387a2dc367c2dd8861c357328771592a)保留可復原版本。IWT-Expressions.pdf、IWT-Sprites.zip、IWT-0.5.zip 是舊附件。IWT-Writer.zip、IWT-Story.docx 未合併。整合前核對 game/story/ 與 local/ 同名副本，避免帶入私人稿或覆蓋 04-B。

## 驗收與交付

1. 先核對 [main](https://github.com/lunagreen705/IWT/tree/main)、最新提交與未合併 PR。見 [README](README.md)、[開發規則](AGENTS.md)、[製作說明](docs/development.md)。
2. 交付前跑 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`。提交後改用這批變更之前的提交作基準。檢查交接可另跑 `python3 tools/test_handoff.py`。推送後核對主分支、短碼和交接內容。
3. 開場修改後用 `python3 tools/build_opening.py` 重建[閱讀版](writing/opening.md)和[引擎稿](game/opening.rpy)，加 `--check` 校對。顯色句同步到 [cues.js](web/ink/cues.js)。
4. 修改素材執行 `python3 tools/check_assets.py`，重建 `python3 tools/build_catalog.py` 並用 `--check` 核對。可載入 `@napi-rs/canvas` 時，用 `node tools/test_cast.cjs` 回測六人主場橫直版，另跑 `node tools/test_art.cjs` 檢查道具及背景圖錄。
5. [桌面版驗收](docs/development.md#011-五人留痕)列出引擎、靜音聲道、截圖與打包指令。實機再核對主場與字色、退出確認、讀回和遮字。
