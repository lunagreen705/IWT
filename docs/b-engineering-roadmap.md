# B 組｜遊戲技術開發部 Game Engineering

[雙組分工](production.md) · [現有 B1～B17](engineering.md) · [遊戲編輯器](../editor/README.md) · [交接](../HANDOFF.md)

## 組織與目標

- A 組｜創意內容製作部（Creative Production）負責美術、分鏡與聲音的創作、規格及送審。
- B 組｜遊戲技術開發部（Game Engineering）負責編輯器、程式、演出接入、測試、建置與發行準備。
- 總監｜原作、編劇、遊戲總監及最終審核。總監決定正式劇本、角色造型、關鍵分支、結局與發布，不由工具自動生成正篇。

**劇本優先。** 編輯工具應讓作者更專注於劇情；留痕與彩窗服務人物塑造，檢索、圖紙及日程僅在劇情需要時出現，不以探索或解謎的數量為完成指標。沿用 Ren’Py 8.6.2 及 B1～B17，不另造遊戲引擎。原稿、核准美術、審稿樣本、正式接入檔及生成物各自有明確邊界。

## 八大類 48 項

「優先／中期／後期」表示投入順序；「已有」指現有可驗證的功能基礎，不代表正式發行完成；「部分」表示已有局部能力或原型；「待做」不宣稱有實作。分類名稱是責任範圍，不要求現行程式重建為 48 個資料夾。

| ID | 分類／模組 | 優先度 | 當前進度及接續 |
| --- | --- | --- | --- |
| E01 | Editor / script-editor | 優先 | 部分；B18 草稿工作台，台詞、場次、選項、JSON、草稿 RPY 匯出。正式原稿匯入與 IWT 演出欄位待做。 |
| E02 | Editor / scene-editor | 優先 | 部分；B19 已有背景選擇、1280×720 構圖、腳底及安全區；正式 stage.rpy 鏡位待綁定。 |
| E03 | Editor / character-editor | 優先 | 部分；B19 可見高度與腳底，B23 三視圖、細節、色票、表情、姿勢、服裝、頭像、光影及裁切配置。B24 差分／服裝／姿勢配置及個別頭像可接 B19／B20／原生隔離試演，正式素材待核定。 |
| E04 | Editor / asset-browser | 優先 | 部分；B19 直接讀取 assets.csv，依類別、審核、用途篩選並標示缺件；不另建立資產真相來源。 |
| E05 | Editor / timeline | 中期 | 部分；B20 頁錨點、毫秒 cue、構圖／運鏡／淡接與四聲道；B21 已可編譯隔離原生排演，正式主線待核准。 |
| E06 | Editor / node-editor | 中期 | 已有 B22 視覺分支圖、拖曳、節點／連線編輯、條件顯示與狀態路線檢查；正式分支待作者核定。 |
| C01 | Core / story | 優先 | 已有；B1/B2、build_opening.py、opening.rpy；擴編劇本資料。 |
| C02 | Core / events | 優先 | 已有；stage.rpy、audio.rpy、inquiry.rpy；正式事件待作者核定。 |
| C03 | Core / variables | 優先 | 已有；state.rpy 及本局狀態，B21 獨立布林／整數旗標編輯與原生存讀回退驗收；正式合併待做。 |
| C04 | Core / branches | 優先 | 部分；W-17 固定試段及 B21 條件、效果和原生 Ren’Py 邏輯試演，正式章節待核定。 |
| C05 | Core / save-system | 優先 | 已有；B1/B7 archive.rpy，版本及平台相容需續驗。 |
| C06 | Core / rollback | 優先 | 已有；B1/B5/B15 回退同步留痕與線索，接入新故事重驗。 |
| D01 | Direction / camera | 優先 | 部分；B6 stage.rpy 八鏡試看；B20 鏡頭中心、比例、時間與減少動態；B21 原生隔離 ATL 推拉平移，B25 鏡頭震動與減少動態已接隔離原生排演；正式主線待核。 |
| D02 | Direction / composition | 優先 | 部分；既有姊妹縮放及站位；B19 六人同腳底等可見高，B21 原生試演可重建 alpha 腳底與圖層，正式比例待核。 |
| D03 | Direction / transitions | 中期 | 部分；B20 淡接秒數試看、B21 隔離原生淡接；B25 隔離原生淡至黑與擦除；專用圖片遮罩及其他劇情特效視需要擴充。 |
| D04 | Direction / animation | 中期 | 部分；既有差分、顯色及動態，依故事補動作。 |
| D05 | Direction / lighting | 中期 | 部分；明暗底圖、主場／顯色、B23 角色剪影透明疊色及試色規格，正式場景與照明接入待做。 |
| D06 | Direction / effects | 後期 | 部分；ink.rpy、trace_art.rpy 既有顯色；B25 程式化雨、雪、膠片顆粒、低對比視覺異常及減少動態接入隔離排演，正式專屬演出待劇本。 |
| G01 | Gameplay / traces | 優先 | 已有；B15 五人多重留痕，B21 獨立邏輯可指定模仿效果，正式人物節點待核定。 |
| G02 | Gameplay / stained-glass | 優先 | 已有；cast.rpy、trace_art.rpy，主場覆寫只供示範。 |
| G03 | Gameplay / dialogue-tone | 優先 | 已有；B10/B15，B21 選項口氣依最近匹配留痕，去向不變，正式接入待核定。 |
| G04 | Gameplay / terminal | 優先 | 已有；開場 DOS、B12 檢索，按劇情擴充。 |
| G05 | Gameplay / investigation | 中期 | 已有；W-17 圖紙對照及既有線索，非正式通用解謎系統。 |
| G06 | Gameplay / schedule | 中期 | 部分；B11 三區、九處、三時段，非每日必跑循環。 |
| U01 | UI/UX / main-menu | 中期 | 已有；menu.rpy，正式主視覺待 A 組。 |
| U02 | UI/UX / dialogue-ui | 優先 | 已有；lamp_ui.rpy；B24 隔離對話 UI 可讀角色／差分頭像配置，六人正式圖與主線對話構圖待核定。 |
| U03 | UI/UX / backlog | 中期 | 已有；B5 閱讀紀錄及快捷鍵。 |
| U04 | UI/UX / settings | 中期 | 已有；字速、顯色、減少動態、三路音量。 |
| U05 | UI/UX / gallery | 後期 | 部分；B14 memories.rpy，正式 CG、音樂與章節待核定。 |
| U06 | UI/UX / accessibility | 中期 | 部分；減少動態、快捷鍵及字速，鍵盤與實機可讀性待續驗。 |
| A01 | Audio / bgm | 中期 | 已有播放控制及 B20 獨立聲道 cue；正式原創配樂未接入。 |
| A02 | Audio / ambience | 中期 | 已有環境聲道與循環、B20 前頁循環還原；正式環境音未接入。 |
| A03 | Audio / sfx | 中期 | 已有單次事件及重播防護；B20 前頁單次音效不補播；正式音檔待 A 組。 |
| A04 | Audio / mixer | 中期 | 已有三路音量與聲道；正式混音及聽測待做。 |
| A05 | Audio / audio-sync | 優先 | 已有 B16 逐頁聲道與六事件；B20 八鏡及七次單次音效排演副本，B21 可編譯隔離試演，正式音畫待核准。 |
| A06 | Audio / dynamic-audio | 後期 | 部分；按頁與事件播放，依正式劇情決定動態策略。 |
| T01 | Tools / asset-validator | 優先 | 已有 check_assets.py、build_catalog.py、test_assets.py。 |
| T02 | Tools / script-validator | 優先 | 部分；verify.py、build_opening.py 和 B18 資料檢查；正式腳本 Lint 不可省。 |
| T03 | Tools / route-validator | 優先 | 部分；B21 有限狀態探索最多一萬狀態，檢查條件死路／不可達／無收尾路徑，正式全路線待原稿。 |
| T04 | Tools / sprite-viewer | 優先 | 部分；B19 單張立繪及六人同框，B23 頭像／圖集格裁切、差分來源及透明 PNG 預覽，B24 支援指定圖集格及原生灰階頭像，舊維拉圖集驗收；新版正式差分待審。 |
| T05 | Tools / debugger | 優先 | 部分；B22 圖形路線檢查、原生 F3 旗標／留痕／頁次／聲道／cue 除錯；正式引擎除錯適配待核准。 |
| T06 | Tools / localization | 後期 | 待做；保留繁中源稿，未決定翻譯範圍。 |
| Q01 | QA/Release / automated-tests | 優先 | 已有 B4～B17 回測及 B18～B21 純邏輯與離線 Chromium；B21 獨立 SDK Lint、條件、音畫 cue、存讀／回退、跨程序讀回及 04-B 72 頁試演。 |
| Q02 | QA/Release / visual-tests | 中期 | 已有 sheet_pixels、resize_probe、Canvas 比對；新圖需重驗。 |
| Q03 | QA/Release / performance | 中期 | 部分；現有桌面驗收，完整場景資產效能基準待做。 |
| Q04 | QA/Release / compatibility | 中期 | 部分；Linux／Windows、解壓測試、縮放；最新實機及中文輸入待驗。 |
| Q05 | QA/Release / build | 優先 | 已有 desktop.yml、test_engine.py；B21 新建隔離 Ren’Py 專案，B22 Studio 一站式工具與私人 PC ZIP、解壓 Linux Lint 通過；正式建包尚未完成。 |
| Q06 | QA/Release / release | 後期 | 部分；Git、交接、版本及試玩包制度；正式發布由總監審核。 |

## 實際里程碑

| 階段 | 交付目標 | 驗收門檻 |
| --- | --- | --- |
| B18｜劇本草稿編輯器 | 離線瀏覽器、編輯場次／台詞／去向、閱讀預覽、JSON 儲存與載入、獨立草稿 RPY。 | 同一份草稿往返不丟失；重新命名時更新引用；缺失去向阻止匯出；循環提示；無網路呼叫。 |
| B19｜素材與角色（0.2 原型已實作） | 讀取既有 assets.csv，選擇場景、人物、表情及腳底，保持母圖、差分與素材審核分離。 | 六人不變形，素材 ID 可追溯，未核准檔只供編輯器預覽。 |
| B20｜構圖與演出（0.3 排演原型已實作） | 1280×720 預覽、站位與畫面遮擋、鏡頭和聲音 cue。 | 以 04-B 對照頁次、六事件及八鏡；維持閱讀節奏及靜音回退。 |
| B21｜劇本接入（隔離原生演出與邏輯已驗） | 原稿與場次資料的合約，加入分支條件、留痕及對話 UI，編譯時保留正式原稿。 | 選項的語意獨立於措辭；不覆寫舊檔；Ren’Py Lint、回退及存讀測試。 |
| B22｜除錯與完整工作流（0.5 隔離工作流程已實作） | 視覺分支、告警、素材缺失、測試／建置入口。 | 同一份總監核准劇本可離線試玩、打包；輸出可審查、可重現。 |

投入原則：編輯器 35%、核心 20%、工具 15%、專屬玩法 15%、電影化演出 10%、其他 5%。各階段不是硬性時程；遊戲劇本與核准素材的實際需求優先於擴充平台。

## B23 之後：逐項補齊八大類

B22 不是「48 項全部完成」的宣告。B23 角色規格、差分來源與頭像裁切已實作，B24 已接隔離原生差分、服裝及姿勢配置與頭像。B25 鏡頭震動、淡至黑／擦除、低對比 VFX 已完成隔離試演。接著完善場景與鏡頭完整演出（震動、轉場、動作、光影、VFX）、正式音畫及動態音訊、UI／無障礙／回顧、文案與多語系、效能、Windows／Linux 成品和正式發布前驗收。維持所有原稿及藝術審核，正式章節、素材及發行決策等待總監。每輪將實作與待驗收分開標註。
