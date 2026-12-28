# 我也想知道

**I Wonder, Too · IWT**　／　繁體中文電波系心理視覺小說　／　Ren’Py 8.6.2　／　0.11-study

> 我想當那個開頭的人。
>
> 不過，如果哪天剛好被我撞見了。
>
> 我也很樂意搬張椅子坐到旁邊，當那第二個點頭的人。

國立高等工業預科學院的教務終端請「我」填報預計去向。我刪掉「按期升學」，敲進三個禁用字元。機器立刻給了我一個比指導教授誠實得多的回答。

距離鎖門還有十分鐘。我想往舊校舍去。

[讀 04-B 開場](writing/opening.md) · [六人檔案](docs/world-and-cast.md) · [人物關係](docs/relationships.md) · [DOS 介面與彩窗](docs/interface.md)

![雨後的寄宿學院](art/concept/campus.png)

## 目前進度

**0.11-study 是可玩、靜音的原型，不是正式第一章或發行版。** 下個里程碑為 0.12 視聽試玩版；[HANDOFF](HANDOFF.md) 為當前進度與 A／B 組任務的唯一交接入口。

| 已可用 | 仍待製作或驗收 |
| --- | --- |
| 04-B 72 頁、六事件、八鏡獨立試看、第一章扉頁 | 正式開場背景接入、正式第一章、初遇與結局 |
| 白天索引、黃昏檢索、W-17 深夜七格比對、五人留痕與翌晨筆記 | 真人 15 分鐘初讀與指定重玩；完整學院事件 |
| 兩平台桌面存讀、閱讀工具、六人主場比較、回顧與排演 | 最新取景的完整建包、實機螢幕、中文輸入法 |
| 六人正式基礎立繪已定稿；姊妹各八表情、拉遠取景（維拉 84%、米拉 79%） | 六人新圖頭像、對位、差分與正式接入；事件 CG |
| B16 聲道逐頁、讀檔與快轉回測；B17 測試圖成對／缺件回測 | 正式音效與混音、W-17 正式圖紙校樣、授權核對 |

素材清單目前 60 項：38 項在其用途內完成、1 項待審、2 項需修正、19 項尚未製作；10 項核准引擎素材實際隨遊戲打包。[素材清單](docs/assets.csv)區分參考、候選與正式接入。

前次完整 SDK 驗收：Linux 854 項、Windows 513 項；兩平台解壓版各 161 項。這是 B16/B17 基準，不代表後續所有變更都已重跑。最新的逐次驗收見[製作與版本說明](docs/development.md#本輪桌面驗收)。2026-12-28 移除早期工作樹後，[GitHub 交接與全倉庫檢查](https://github.com/lunagreen705/IWT/actions/runs/52326024660)通過。

## B 組｜離線製作工具

[B 組八大類 48 項開發路線](docs/b-engineering-roadmap.md) · [IWT Editor 0.9](editor/README.md)。下載完整倉庫後開啟 `editor/index.html`，可編輯場次、台詞和分支、離線試讀、匯出 JSON 與獨立 Ren’Py 草稿；不會覆寫作者原稿或接入正式遊戲。B19 新增素材庫及 1280×720 構圖工作台，選取完整專案資料夾即可篩選清單、加入背景及角色、調整腳底與比例，匯出構圖 JSON 和 PNG 預覽。B20 加入頁次分鏡與演出 cue（匯入劇本及構圖、運鏡、淡接、四聲道、音畫試看），並從既有 04-B 原稿與引擎表產生可編輯排演副本。B21 第一階段提供旗標、條件、效果、五人留痕和語氣、狀態路線探索及獨立邏輯 RPY；已通過 Ren’Py SDK 原生條件與存讀／回退驗收。B21 第二階段可由 `python tools/build_rehearsal.py IWT-story-logic.json NewRehearsal` 建立隔離可玩 Ren’Py 音畫排演；預設不帶待接入素材，正式主線仍未變更。B22 已新增視覺分支節點、F3 原生除錯及 `python tools/studio.py` 一站式離線工作台；私人 QA 測試包不含候選素材和草稿源碼。B23 新增角色規格與差分工作台（三視圖、細節、色票、表情、姿勢、服裝、光影、頭像／圖集裁切、B19 構圖輸出），不改藝術母圖。B24 角色規格可直接在構圖選擇差分、服裝或姿勢和頭像，支援圖集裁切進入 B20 以及原生 Ren’Py 排演；無核准變更不接正式主線。B25 將震動、淡接／黑場／擦除及雨雪、膠片顆粒與低對比視覺異常加入時間軸／隔離 Ren’Py 排演，支援減少動態。B26 新增人物移動、縮放、透明、微呼吸及角色／場景光影、背景景深，原生排演以腳底錨點運作。

## 如何試玩

- 原始碼：使用 Ren’Py 8.6.2 Launcher，把完整倉庫放在專案目錄，啟動 **IWT**。候選背景供獨立「八鏡試看」，不隨 PC 包發行。
- 若已取得另交的桌面試玩 ZIP，Windows 以 `IWT.exe`、Linux 以 `./IWT.sh` 啟動。已有桌面包不等同當前 Git 提交，建置方式見[製作說明](docs/development.md)。
- **新遊戲**：從 04-B 到第一章扉頁，選進入試玩；手動、快速、自動存檔各六格。
- **直接查圖**：獨立試演 → 檢索／圖紙對照。白天等維拉或先去機房，黃昏可輸入圖號、圖名或帶入索引。深夜選留下或收圖；疊圖後點出原圖獨有窗格。
- **五人留痕**：獨立試演 → 留痕／借閱卡背面。先模仿米拉再模仿洛朗，諾拉的「留下」語氣轉為敬語，兩色同時留在框線；只讀回想不改語氣。兩路都可翻開翌晨筆記。
- **其他獨立試演**：開場獨白、八種表情、學院與時段、04-B 排演台、六人主場與口氣，以及原始碼專用八鏡。獨立試演不寫主線進度。

| 操作 | 用途 |
| --- | --- |
| 點擊／空白鍵 | 完成本句或前進 |
| L、A、Tab、H | 閱讀紀錄、自動翻頁、快轉已讀、隱藏介面 |
| PageUp、Esc | 回退、暫停 |
| F5、F9 | 主線快速存讀 |
| 系統設定 | 字速、純字色或點線面、減少動態、三路音量 |

## 美術與試演

- [美術圖錄](art/README.md)：[六人正式基礎立繪同框](art/design/approved/cast-lineup.png)、各角定稿原圖、姊妹既有八表情、道具與[14 張背景](docs/backgrounds.md)。正式原圖在 `art/design/approved/`，未接入遊戲。
- [互動網頁目錄](web/index.html)：下載完整倉庫後在瀏覽器開啟。可看[美術圖錄](web/art.html)、[六人彩窗](web/cast.html)、[顯色](web/06.html)。GitHub HTML 檔案頁只顯示原始碼。

## 製作入口

| 目的 | 文件 |
| --- | --- |
| 現在在做什麼 | [交接](HANDOFF.md) · [雙組製作計畫](docs/production.md) |
| 玩法、世界、人物 | [玩法](docs/play.md) · [學院與六人](docs/world-and-cast.md) · [關係](docs/relationships.md) |
| 創作原稿 | [主角](docs/protagonist.md) · [片名與創作](docs/creative.md) · [04-B 原稿](writing/opening-04-b.txt) · [分場閱讀版](writing/opening.md) |
| 美術與聲音 | [美術規格](docs/art-direction.md) · [背景](docs/backgrounds.md) · [介面](docs/interface.md) · [音樂](docs/music-direction.md) · [聲音](docs/sound-direction.md) · [素材清單](docs/assets.csv) |
| 工程及回測 | [模組](docs/engineering.md) · [驗收](docs/development.md) · [開發規則](AGENTS.md) |

提交前執行 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`；更新對應文件與 HANDOFF。正式建包另依[引擎回測](docs/development.md#b16-與-b17-同版回測)。[字型保存與授權](vendor/noto/README.md)保留現行及還原來源。

[創作舊稿](writing/drafts/)仍保存，不自動取代正式原稿。0.1～0.4 舊遊戲與早期網頁已移出現行工作樹，需時可從[固定 Git 快照](https://github.com/lunagreen705/IWT/tree/1494fce7387a2dc367c2dd8861c357328771592a)復原。正式劇情、初遇及結局由作者決定。
