# IWT Editor 0.31｜離線劇本與遊戲製作工作台

這是 B 組的離線編輯器原型，**不是正式劇本的取代品，也不是完整 Ren’Py IDE**。

## B18 劇本草稿工作台

1. 下載完整倉庫或此目錄，保留 `index.html`、`style.css`、`core.js`、`app.js` 同一層。直接在桌面瀏覽器開啟 `index.html`；不用伺服器、登入或網路。
2. 新增場次、台詞，選擇角色／旁白；以唯一英文 ID 管理去向。可設定直達下一場、選項分支或收尾。
3. 「從入口試讀」讀完台詞、選擇去向。這是草稿閱讀預覽，不代表正式遊戲構圖或播放演出。
4. 「匯出草稿」產生 JSON（可再次載入）。未完成草稿也可儲存；瀏覽器不自動覆蓋既有檔案。
5. 自動檢查出現錯誤時不可匯出 Ren’Py；不可達與無法收尾循環列為警告。輸出是獨立、可審核的 `iwt_editor_draft.rpy`。不會修改 `game/` 或 `writing/`。

## B19 素材與構圖工作台

從劇本工作台點「素材與構圖工作台」，或直接開啟 `assets.html`。選擇完整 IWT 倉庫資料夾（用支援資料夾選取的 Chrome／Edge 等桌面瀏覽器）。只能讀取所選資料夾內的 `docs/assets.csv` 及選擇的圖片，不上傳或寫回檔案。

- 素材庫依 ID、類別、審核、用途及文字篩選，顯示路徑、規格、備註和缺檔狀態；引擎是否可用仍以清單為準。
- 選擇背景或單張透明角色 PNG，放入 1280×720 預覽。合版表情圖集只供瀏覽，不作單張角色。
- 自動量測 alpha ≥ 24 的可見範圍，使用最低 2% 區域計算腳底中線；以可見高度等比例縮放，不修改原圖。可手動調整腳底 X/Y、畫面像素高度、來源圖腳底偏移及圖層順序；支援拖曳。對話安全區 188 px 可開關。
- 六人同框採相同可見高度與同腳底基準，便於檢查畫風與比例；不是總監核定身高，也不使用預覽數值覆寫設定。
- 構圖 JSON 只存素材 ID、畫面位置、腳底、可見高度、偏移及順序，不存本機路徑或圖檔。可載入並修改；PNG 預覽為 1280×720、標註 DRAFT，供總監審視。
- 候選、參考與定稿待接入圖片可見，但不得直接當正式引擎素材；缺失的本機檔案或清單 ID 會阻止輸出預覽。正式接入另循 A/B 組流程。

`asset-core.js` 是獨立資料與構圖計算模組；IWT 專屬六人預設留在介面層，日後其他遊戲可沿用清單與座標介面。B19 構圖 JSON 尚未與 B18 劇本 JSON 或引擎演出綁定；B20 已提供兩種草稿的匯入與頁次演出預覽；B21 已提供獨立邏輯及完整音畫試演專案；正式主線接入仍待。

## B20 分鏡與時間軸

從劇本或素材工作台進入 `timeline.html`。先選擇相同的專案資料夾，再匯入 B18 劇本 JSON、B19 構圖 JSON，或按「載入 04-B 排演副本」使用從現有原稿和引擎 cue 表自動生成的參照。所有操作都留在草稿，並非修改正式 04-B。

- 每句台詞有獨立 cue 清單，以開始毫秒與列順序決定演出。可選構圖和背景透明度、鏡頭中心與倍率及時間、淡接、配樂／環境／單次／細節四聲道的播放、停止、循環及音量。
- 「播放本頁」依序試看；上一／下一頁只靜態預覽，換頁會停止舊動畫與音效，重新播放時只還原同場前頁的持續鏡頭／構圖／循環聲道，不回放單次音效。減少動態可直接顯示目標狀態。
- Cue 綁定場次 ID、行索引及原句摘錄（角色和完整文字）。匯入修訂稿後，錯位／改寫的 cue 不會悄悄搬到另一句，可逐項重新綁定；待製作聲音維持靜音。
- 04-B 副本保留 72 頁原文、8 個候選鏡位和 6 次事件，包含第 54 頁清空循環及第 55 頁只換鏡，並保持 68 頁兩個獨立單次聲道。頁內相對時間及瀏覽器淡接是試看資料，不等同 Ren’Py 的正式 ATL。
- 保存時間軸 JSON 包含劇本副本、構圖資料與 cue；匯入 B18/B19 不需要重新輸入。無外部服務，未核准素材仍只供審稿。

生成既有 04-B 排演參照：`python3 tools/build_editor_opening.py`，檢查：`--check`。只讀取 `writing/opening-04-b.txt` 和原有生成稿／引擎聲畫表，不重寫作者文件。後續修改 04-B 原稿、stage.rpy 或 audio.rpy 應同步重建。

## B21 劇情條件與留痕（第一階段：邏輯試演）

開啟 `story.html`，匯入 B20 時間軸保存檔。編輯資料是獨立的 `IWT-story-logic.json`，保有 B20 劇本、構圖與 cue 副本，不會變更原作者文件。

- 旗標支援布林與限定範圍整數；旗標重新命名保留規則引用。增減會限制在設定範圍，不用任意程式碼。
- 台詞可指定效果；選項可設多條「全部成立」條件、選後效果與角色口氣版本。五人模仿保留最近一次順序，同一人不重複累積。口氣選用最近符合的留痕，選項語意／去向不變。
- 試讀顯示旗標和五人痕跡，能回退到上一步快照；正式玩家介面不應顯示這些除錯數值。修改劇本後逐項重綁失效錨點。
- 路線檢查探索最多 10,000 個場次與旗標／留痕狀態組合，提示無可用選項、不可達場次及無收尾路徑。達上限會明示未走完，不宣稱完整覆蓋。
- 匯出「邏輯試演 RPY」使用 `iwt_logic_entry` 及隔離命名的旗標／留痕、原生 Ren’Py 條件和選單。檢查出現錯誤或可達無選項死路會阻止匯出。CLI：`node tools/compile_story.cjs IWT-story-logic.json output-draft.rpy`，不覆寫既有檔案或正式 game/。
- 這第一階段的 RPY 是**邏輯試演，不含 B20 音畫 cue、不接 IWT 正式對話 UI、不自動加入主線**；使用者需先在獨立 Ren’Py 試演專案測試。音畫 cue 仍完整保存在 JSON；若要試玩音畫和邏輯，請使用下方隔離試演建置工具。

驗收：官方 SHA-256 核對的 Ren’Py 8.6.2 SDK 已在獨立非正篇測試專案通過 Lint、原生條件選單與口氣、旗標／留痕、回退、存檔及重新起程序讀回 20 項斷言；不代表正式 IWT 遊戲重新建包。

## B21 第二階段：建置可玩的隔離 Ren’Py 排演專案

在完整倉庫根目錄執行（需本機 Python 3、Node.js、Ren’Py 8.6.2；不需要網路或 AI）：

```sh
python tools/build_rehearsal.py IWT-story-logic.json NewRehearsal
```

- `NewRehearsal` 必須是尚未存在的新資料夾，而且不可放入正式 `game/` 或 `art/`。在 Ren’Py Launcher 選擇新專案即可啟動；不與正式 IWT 的存檔位置或入口共用。
- 產生原生分支、留痕、條件、逐頁 cue、鏡頭、淡接和四聲道；沿用現有 IwtTraceFrame 彩框圖形、1280×720 構圖與 188 px 對話區。正式字型及授權檔存在時一併複製。腳底位置由標準庫 PNG alpha 解碼計算，與 B19 的畫布定位使用相同門檻及規則。
- 預設僅複製清單中「已完成／引擎」且檔案存在的素材。缺件以暗底／靜音延續；`rehearsal-report.json` 記載來源雜湊和缺件。若明確要私下審稿，可加 `--preview-assets`，候選及待接入素材會標註 preview_only；此排演不得當發行包。
- 快速翻頁時，未執行的構圖、鏡頭目標和循環聲道仍會延續，不補播單次音效。Native 存檔是台詞互動節點，讀回／回退還原本頁持續狀態的目標，而非強制重播單次音效或重現中間動畫幀。
- 這仍是獨立排演，不自動寫入正式遊戲；尚需總監核定劇本、美術、聲音與正式接入，再驗原有 B1～B17 存讀。

本機驗收命令：`python tools/test_directed_rehearsal.py <SDK>`、`python tools/test_directed_opening.py <SDK>`。測試包含標準庫 alpha 定位、候選排除、無覆寫、Ren’Py Lint、延遲 cue、快讀、讀回防重播、回退、跨程序讀檔及 72 頁實際 04-B 靜音排演。

## B22 視覺節點、除錯與離線 Studio

- `graph.html` 載入 B21 邏輯 JSON，以 SVG 顯示入口、直連、選項與條件連線，可拖曳、自動排列、增刪場次、修改去向與入口；重新命名會同步場次引用、cue、條件及原始錨點。其他內容變更保留失效錨點供人工重綁。圖形位置獨立存於 `graphLayout`，不影響引擎。
- 原生隔離排演按 F3 開啟除錯：頁次、旗標、留痕、構圖、鏡頭、循環、已送 cue、近 12 筆事件，關閉後繼續閱讀。這是開發工具，不屬於正式玩家介面。
- 在整個倉庫根目錄執行 `python tools/studio.py` 開啟 Python Tkinter 工作台，各編輯器入口、劇情 JSON、專案新路徑、Ren’Py SDK、建置排演、Lint、試玩、回歸與私人 QA 打包均集中在同一處。也可用 `python tools/studio.py --open graph` 只開指定頁面。
- 「私人測試包」僅接受新版隔離排演報告、無預覽素材、每個已登記素材的 SHA-256 相符、無多餘素材及腳本，並要求新輸出位置。包名 `IWTRehearsal-<版號>-pc.zip`（B22 驗收版為 0.5-rehearsal），保留原生 .rpyc，排除草稿源碼、內部報告、測試與存檔。打包不等於發布。
- 工具全程離線，需作者電腦已安裝 Python（含 Tkinter）、Node 及 Ren’Py SDK。若不能開 GUI，可繼續直接開啟各 HTML，使用 CLI 建置。

驗收：Graph Node／Chromium、Studio 命令及打包政策測試、F3 原生試演回歸通過；使用官方 SDK 生成私人測試 PC ZIP、驗 ZIP 及 Windows/Linux 啟動檔、排除源碼和報告、Linux 解壓後 Lint 通過。尚未在有實體桌面的 Windows 電腦開啟 Tkinter 或執行 Windows 成品；不是正式 IWT 的發行版。

## B23 角色資產、差分及美術規格

從劇本、素材或 Studio 進入 `characters.html`；選完整 IWT 倉庫資料夾，再按「IWT 六人預設」。只引用清單中基礎立繪 ID，不會重建母圖或設定未由作者核定的身高。

- 每人有基礎立繪、代碼、可選設定身高、畫面高度、腳底修正及頭像裁切，另可記錄三視圖、服裝／五官細節、標準色票、表情差分、姿勢、服裝及光影參考。
- 可指定既有來源素材 ID，不必把單張立繪、表情圖集和三視圖混為一物。裁切以原圖像素設定，支持等分圖集格、局部透明 PNG 匯出。取色選取畫布實際有色像素；光影使用原圖透明度上的疊色試看。
- 匯出角色規格 JSON 只保存 ID、裁切座標、色票、備註及配置；匯出 B19 構圖可傳入角色基礎圖、腳底修正與顯示高度。局部 PNG 是審稿衍生檔，不自動列入素材清單。B24 已支援差分與個別頭像配置從角色 JSON 傳到 B19、B20 及隔離 Ren’Py 排演；正式母圖換入與差分選稿仍由總監核准。
- 測試：現行 60 項清單及六人母圖 ID、合版格裁切、色票、光影資料、構圖輸出。離線 Chromium 實際載入六張經 Git hash 核對原圖，測試埃斯特 380×380 頭像裁切及保留未定身高，以及合成圖集格、透明 PNG、JSON 往返與取色。

## B24 角色配置接入原生演出

- B23 的表情／姿勢／服裝參考可各自指定來源裁切與選用頭像；預設頭像可由特定差分覆寫。基礎立繪不會被修改。同一角色只在選定配置時改變差分。
- B19「載入角色規格」可選角色及基礎／差分，支援引用舊圖集指定格作單張演出（不直接將整張圖集當立繪）。構圖 JSON 除原有座標外可含 character、variant、crop 和 portrait；舊 JSON 仍可載入。
- B20 依當頁說話角色與構圖中的角色 ID 顯示灰階頭像；匯出時間軸保留相同素材 ID 和裁切座標。隔離 Ren’Py builder 對 RGBA／不透明 RGB PNG 量測裁切後 alpha 範圍，沿用既有腳底錨點，原生對話顯示指定頭像。索引／tRNS 等不支援格式會明示跳過，不自動改圖。
- Native 預設核准素材規則保持，待接入的新基礎／差分須明確 private preview 且不許打包。角色資料及構圖可調整，不會讓候選自動變成正式。
- 實測既有維拉舊圖集的第三格 512×1024、原圖頭像框 355×355，自角色規格進入 B19／B20，並由 Ren’Py 8.6.2 原生畫面顯示立繪與灰階頭像。這是舊圖集技術驗收，**非新版正式差分選定**。試驗目錄只有相關圖，正式字型缺件警告仍保留，完整倉庫建置才會複製正式字型。另以合成驗收圖驗證差分頭像、RGBA 裁切、JSON、無網路及原生存讀回歸。

## B25 電影化鏡頭、轉場與程式化 VFX

分鏡工作台擴充三種 cue，會隨原有 B20 時間軸保存及由 B21 隔離排演 builder 編譯：

- 鏡頭震動：0–35 px、0–3000 ms，預設輕微震動；不是攝影機位置永久變更。讀回／快速閱讀／減少動態不重播震動。
- 轉場：淡接、淡至黑再進、擦除三種；舊 JSON 未指定模式仍沿用淡接。瀏覽器與 Ren’Py 的淡接／擦除為各自的預覽／原生實作，若鏡頭移動與震動重疊會提示分段安排。
- 程式化特效：雨、雪、細微膠片顆粒、低對比視覺異常、紙塵浮游、無色窗光、已取得留痕的幾何回響與關閉。由確定性 seed 生成，強度 0–1，沒有外部音樂或圖檔、不使用快速全畫面閃爍；減少動態改為靜態，離場／關閉後不殘留。前頁效果可還原為持續狀態。

驗收：Node VFX 與 cue 資料測試、Chromium 離線延時震動、三種轉場／效果、停止及減少動態，原生 SDK 延時 cue、震動、淡接／擦除、特效還原、存讀回退以及四種 VFX 實畫測試。真實舊維拉來源做排演畫面測試，非正式場景或美術核定。B26 已擴充人物動作、呼吸、景深、角色及場景光影。

## B26 人物動作、呼吸、景深與光影

- 分鏡「人物動作」指定角色配置 ID（由 B23／B24 傳入構圖），依母圖腳底配置做相對 X/Y 位移、0.5–1.8 倍縮放、透明度、0–10000 ms 緩動；可開啟極輕微四秒呼吸。角色切換構圖會清除前一構圖的位移和個人光影，避免錯套；未綁定角色的雜圖不被當成人物。
- 「光影／景深」支持場景色罩、角色局部乘色、背景 0–12 px 模糊。只改演出顯示，不改任何角色或背景母圖，對話頭像保持既有灰階。
- B20 以同一個腳底錨點做動畫，B21 native ATL 對等執行。減少動態停止呼吸／緩動並呈現目標位置；讀回持續的是該頁目標，不重演途中的動態。相互競逐的鏡頭、動作或新構圖可能中止尚未完成的動畫，建議作者依鏡頭需求分段。
- 建議眨眼應使用 A 組核可的閉眼／半閉眼差分，不用程式變形眼睛；B28 已提供作者指定閉眼差分的自動切換；需同尺寸同姿勢素材。
- 驗收：Node 腳底、光影、呼吸及狀態測試，離線 Chromium 實際移動和局部／場景色罩、模糊與減少動態，Ren’Py 原生 motion／lighting cue、F3、存讀和回退；以既有維拉舊圖集實際右移、放大、局部冷色及減少動態驗證。非正式劇情、美術或身高定案。

## B27 動態音訊與混音 cue

時間軸聲音 cue 現可為四聲道指定播放、停止、音量漸變；可配置 0–10 秒淡入／前音淡出／漸變時間。舊 JSON 未填欄位仍採原先即時行為。瀏覽器可同時淡出前一軌並淡入下一軌；原生 Ren’Py 使用本身聲道淡出淡入與音量漸變，不硬性模擬成完全相同的演算法。重複要求相同循環不重新開啟。快速翻頁及讀回只恢復循環聲道與目標音量，單次音效不補播；缺檔靜音。

04-B 排演副本同步現有引擎 0.32 秒聲道淡接規則，第 54 頁仍即時抽空，55 頁不新增聲音事件。此處不生成配樂或音效，不改 A 組素材；原創正式聽感與混音仍待交件。

驗收：Node 新舊資料、漸變範圍與前頁聲道音量回復，Chromium 使用靜音 PCM 測試漸變、同循環重用、換軌淡出淡入及停止，Ren’Py SDK 原生音量漸變、存讀及回退通過。自動眨眼的作者差分來源由 B28 支持。

## B28 自動眨眼配置（需作者差分）

角色工作台的基礎／表情／姿勢／服裝規格可以單獨指定「眨眼來源」與裁切，設定 1000–15000 ms 週期和 60–500 ms 閉眼長度。閉眼圖必須是同姿勢、同畫布與同裁切尺寸的作者差分；沒有來源就完全不眨眼。變更服裝或姿勢不會錯用基礎圖的閉眼幀。

- 角色 JSON、B19 構圖 JSON、B20 圖層及隔離 Ren’Py build 均保留眨眼素材 ID、裁切與時間；尺寸不符的眨眼幀不產生任意變形。
- 原生以 DynamicDisplayable 在兩個已有圖片之間切換，沿用角色相同腳底、運動及光影。減少動態只保留睜眼幀，頭像仍使用作者指定的灰階來源。
- 預設 native builder 不複製待接入或候選閉眼素材；缺件時維持主圖。只有私下預覽模式可看候選，不允許打包。
- 合成測試格驗收了瀏覽器定時切換與減少動態、輸出 JSON、圖格尺寸檢查；Ren’Py SDK 原生切換函式與隔離排演回退／讀檔通過。尚無 A 組閉眼差分入庫，**技術能力完成不等於角色眨眼美術交件**。

## 輸出限制

- 生成物使用 `iwt_editor_entry` 入口及 `iwt_ed_` 前綴。不替換正式 `start`，只在總監核准後另行接入。以 Ren’Py Lint 與實際試玩確認後，才可用作故事製作。
- JSON schema=1：`title`、`entry`、`scenes`；每場 `id`、`title`、`lines`（speaker/text）、`choices`（text/target）、`next`。沒有選項且未填下一場即 `return`。
- 劇本工作台只輸出獨立普通 Character 台詞及 menu/jump，尚未整合 IWT 專用 DOS 對話 UI、原稿格式、場景圖、差分、動作、音效、條件、留痕或存讀。不要把草稿當成正式章節；不會自動生成劇情。
- 自動檢查並非完整流程證明：圖上無收尾的循環可以是作者有意安排。警告需由總監審核。文本轉義不等於引擎 Lint。

## 驗收

2026-12-29：B18、B19、B20、B21 Node 及 Chromium 離線煙霧測試通過；B20 另測 04-B 54／55 不重送音效、延遲 cue、畫布、靜音音訊測試檔、JSON 往返與重綁定，並實際載入六人原圖。另核對六張原圖 Git blob 後，以現行 60 項清單載入六人、拖曳並輸出 1280×720 PNG。測試只使用六張原圖的本機試驗目錄，未驗證完整素材庫、Windows 實體螢幕或 Ren’Py 接入。

- `node tools/test_editor.cjs`：無外部依賴的資料檢查、轉義、分支、匯出及 JSON 往返回歸。
- `node tools/test_asset_editor.cjs`：核對現行素材清單、CSV、相對路徑、審核邊界、alpha 腳底定位、構圖 JSON。
- `python tools/test_asset_editor_browser.py`：選用的 B19 資料夾、圖層、PNG 匯出及重新載入測試（需要 Chromium／Playwright）。
- `python tools/test_editor_browser.py`：選用的 Chromium/Playwright 離線瀏覽器煙霧測試；需先準備可用的 Chromium，必要時用 `CHROMIUM_PATH` 指定執行檔。
- `node tools/test_timeline_editor.cjs`：頁錨點、同時序、循環還原、現行 04-B 八鏡／聲音事件核對。
- `python tools/test_timeline_browser.py`：選用 Chromium／Playwright 測試 04-B、匯入、播放、時間、畫布、聲音 cue、JSON 和重新綁定。
- `node tools/test_story_editor.cjs`：有限狀態、旗標／留痕、口氣、死路、不變更目標及 RPY 生成測試。
- `python tools/test_story_browser.py`：選用的條件編輯、試讀回退、路線、JSON／RPY 輸出與缺引用測試。
- `python tools/test_story_engine.py <RenPy SDK 目錄>`：使用獨立測試專案 Lint、原生路線、回退、存讀及跨程序讀檔；不包入正式遊戲。
- `python tools/test_directed_rehearsal.py [SDK]`：隔離建置、候選排除、alpha 位置，新專案原生音畫／存讀回退測試。
- `python tools/test_directed_opening.py <SDK>`：以 04-B 原文、八鏡 cue 和現行清單建立隔離排演驗收。
- `node tools/test_graph_editor.cjs`、`python tools/test_graph_browser.py`：節點、條件、拖曳、重新命名同步引用、缺失連線測試。
- `python tools/test_studio.py`：離線建置/試玩命令、安全打包與素材雜湊驗證。
- `node tools/test_character_editor.cjs`、`python tools/test_character_browser.py`：角色規格、圖集格裁切、色票、光影、透明 PNG 與 B19 設定 handoff。
- `python tools/test_character_pipeline.py`：B23 角色規格 → B19 圖集格 → B20 角色頭像瀏覽器驗收，`test_directed_rehearsal.py` 同步驗 Ren’Py 裁切與頭像。
- `node tools/test_visual_editor.cjs`、`python tools/test_visual_browser.py`：四種低對比效果、震動、轉場相容／順序、減少動態及關閉；Ren’Py 另走 directed rehearsal 測試。
- `python tools/test_motion_browser.py`：人物緩動、腳底、局部與場景光影、背景景深及靜態減動態驗收；SDK 原生動作用 directed rehearsal 測試。
- `node tools/test_audio_editor.cjs`、`python tools/test_audio_browser.py`：聲音漸變、循環重用、換軌及停止；僅靜音技術測試檔。
- `python3 tools/verify.py`：沿用整倉庫交接與原稿驗證。完成真正接入後，另跑 Ren’Py Lint 和桌面測試。

## B29｜隔離排演介面及閱讀無障礙

- 啟動原生排演會進入主選單，保留私人測試標籤。對話框可開閱讀歷史、自動閱讀、選單、快存快讀及減少動態。
- 六格原生存讀顯示縮圖、時間及場次／頁次，覆寫及讀取確認採 Ren’Py 原生動作。預覽候選與僅核准素材的排演使用不同存檔目錄；新版 UI 使用 v3，保留舊版目錄且不混用正式遊戲。
- 設定提供字速、自動翻頁、較大文字、減少動態、系統朗讀、音量及靜音。快捷鍵 L 紀錄、A 自動、H 隱藏、F5/F9 快存讀、PageUp 回退、F3 除錯。
- 回顧僅顯示已讀頁面與曾遇到的核准引擎事件圖／原創配樂，不改遊戲旗標，不解鎖未遇資料。候選圖與聲音即使私下排演也不進核准回顧。回顧聲道獨立於遊戲聲音。
- 使用 `python tools/test_rehearsal_ui.py <RenPy SDK 目錄>` 驗證主選單、歷史、設定、六格存檔、覆寫確認與回顧；使用測試圖與靜音音檔。正式 UI 美術、繁中字型實機與鍵盤／系統朗讀易用性仍待完整實機驗收。

## B30｜多語系翻譯校對

從劇本工作台的「翻譯校對」或 `python tools/studio.py --open localization` 進入。載入已驗證的作者劇情邏輯 JSON，選目標語系、建立翻譯表，手動翻譯作品名、場次、角色顯示名、台詞、選項與每位留痕的語氣版本。每條保留場次 ID／索引、角色或去向的上下文及完整原文；任何過期、缺漏或重複來源會拒絕匯入。匯出 JSON 可交譯者／再載入，不需要網路或模型。

- 匯出的是獨立 `IWT-語系-story-logic.json`，未翻項須明確勾選保留原文。套用時只改文案及其頁錨點，維持場次與角色 ID、條件、效果、旗標、留痕、分支去向、鏡頭、時間與素材。
- 再用 `python tools/build_rehearsal.py <譯文 JSON> <新排演目錄>` 建譯文版，語系與草稿內容各自有存檔識別；翻譯內容不回寫正式原稿。角色顯示名與回顧文字讀取譯本。
- Node 校驗原稿不變、分支狀態等價、失效翻譯拒絕及實際 04-B 共 72 頁翻譯表；Chromium 離線編輯／往返，Ren’Py 原生語氣選項與聲畫、角色、旗標及存檔測試。
- 正式 UI 系統文案翻譯、遊戲內即時切語系、長譯文畫面與實機字型、譯文內容尚待核定。目前只有各語系獨立排演，不聲稱已翻譯 04-B。

`node tools/test_localization.cjs`、`python tools/test_localization_browser.py`（需 Chromium/Playwright）、`python tools/test_localization_engine.py <RenPy SDK 目錄>`。

## B31｜長文視覺、效能與私人驗收包

- 隔離原生排演對話框依長度／大字模式調整高度，原生捲動可查看超長台詞到底；換頁回到頂端，長選項亦可完整捲動。保留留痕圖形原始形狀，將原底部圖形條帶移至對話板上方，不壓正文。正式遊戲 UI 不覆寫。
- PNG alpha 平面按來源解碼，單次建置最多快取 64 MiB，避免圖集不同裁切重複解壓；腳底錨點、透明範圍及尺寸一致。六張正式基礎圖與既有 scarf 三格本機實測 3.45 秒 → 1.61 秒，九個結果與舊版完全相同，為單次本機基準而非通用速度保證。
- `node tools/benchmark_editor.cjs` 以 120 場次、4,800 頁、960 個規則測試驗證、路線、翻譯及 RPY。測試資料非正式劇本。
- `python tools/test_alpha_cache.py --real-source .` 驗證真實核准圖與圖集裁切、LRU 上限；`python tools/test_rehearsal_visual.py <SDK> [--screens 新目錄]` 驗長文、大字、實際捲動範圍與長選項。
- `python tools/test_rehearsal_package.py <SDK> --pc 新目錄` 將 04-B 作者原稿的演出副本建為私人包，排除候選、開發資料及 RPY 源碼，解壓後以原生執行檔重跑 Lint 與頁次驗收。候選音畫不補造，未核准即缺件提示。
- `qa/windows-study` 分支觸發雙平台原型／隔離排演 QA。工作流通過後，GitHub Actions 提供限期私人驗收 ZIP（不是正式發布）；正式角色、CG、聲音、總監批准及實機真人仍待完成。

## B32｜統一工作區

開啟 `editor/workspace.html` 或 `python tools/studio.py --open workspace`。可載入現有劇情邏輯 JSON、真正 04-B 排演副本或全新工作區，從工作區視窗切換劇本、角色、素材構圖、時間軸、條件留痕、分支節點和翻譯校對。每個工具收到同一份資料的對應部分；完成後按「將目前工具資料帶回工作區」。未帶回的修改不會改到共同資料，切換前會提示。

- 一份 `IWT-workspace.json` 保存劇情邏輯（唯一劇本文字／方向資料）、角色規格、構圖草稿，以及各目標語系翻譯表。刻意不將真正圖片、聲音或素材審核資料複製到工作區。資料夾仍可在相應工具唯讀載入。
- 構圖草稿以新 ID 加入時間軸，不覆寫既有構圖，不自動增加事件。劇本變更時保留原條件及 cue 錨點，失效連結在檢查中顯示，必須作者確認後才在相應工具重新綁定。
- 「匯出可建置劇情」沿用原生排演 builder，阻擋資料錯誤、無選項死路及達路線探索上限；工作區本身不會覆寫正式遊戲。待翻譯資料仍可保存並顯示過期提醒。
- Node 與 Chromium 已測跨工具資料流、不可靜默重綁、既有構圖不覆寫、多個譯表及工作區／建置出口往返、無外部請求。各工具維持可獨立運作。跨不同作品共用模式可沿用此合約，另一遊戲的專屬資料不會被自動合併。

`node tools/test_workspace.cjs`、`python tools/test_workspace_browser.py`（Chromium/Playwright）。

## B33｜編劇手稿匯入與匯出

劇本工作台（亦可從統一工作區開啟）新增「手稿匯入」。可貼上文字或選擇 TXT/MD；純文字將空行之間段落作為各頁旁白，保留段內文字，不擅自判斷角色、Markdown 標題、選項或改寫作品。「檢查手稿」先顯示場數、頁數、選項及首段，明確按「採用獨立草稿」才取代工作中的副本。工作區仍須帶回資料，失效演出／條件依原規則拒絕建置。

「手稿匯出」保存可人工修改的 IWT 結構手稿格式，完整保存正常 LF 台詞、角色 ID、場次、選項、接續和入口；CRLF 作換行標準化。例子（非正篇）：

```text
@iwt-manuscript 1
@title "手稿示例"
@entry start

@scene start "第一場"
@line narrator
示例旁白。
@end
@line nora
示例台詞。
@end
@choice ending
繼續。
@end
@end-scene

@scene ending "收尾"
@line narrator
示例結束。
@end
@end-scene
```

角色代碼沿用 narrator/nora/vera/mila/laurent/gideon/aurelia；不分支的場次可用 `@next scene_id`。正文若以 @ 開頭，加上一個 @ 即可保留；缺少結尾、未知角色、重複場次、無效跳轉或選項後追加台詞會阻擋匯入。輸入格式只處理稿件，不執行任意腳本。實際 04-B 72 頁結構手稿往返比對，Node 及 Chromium 匯入／預覽／拒絕／匯出通過；正式原稿未改。

`node tools/test_manuscript.cjs`、`python tools/test_manuscript_browser.py`（Chromium/Playwright）。

## B34｜劇本驅動的專屬互動

在「劇情條件與留痕」選定有選項的場次，於「劇情互動樣式」切換一般分支、DOS 命令、檔案檢索、時段／地點。只更動呈現，沿用原選項、條件、效果、台詞語氣及路徑；不新增必跑日程或自動生成謎題。面板標題最多 60 字、提示最多 400 字，任務資訊由作者提供。

- DOS 為純本機虛構擬態，非真實電腦終端。每個可用選項可設定最多八種 ASCII 命令代碼，不執行任意指令；條件不成立的選項即使輸入正確代碼也不觸發，未知命令不改旗標。始終可展開選項文字作閱讀替代，避免解謎阻礙劇本。
- 檔案及時段選項使用獨立標題／提示與原選項，長提示及長選項可捲動。圖紙或證物圖像仍需核准接入，不會憑空補造。改選項後核對錨點；只有未改動的同索引原文／去向保留命令，其他需重新確認。
- Node 驗證、路線、改名／翻譯及條件命中；Chromium 作者配置、無效命令、有效命令、回退與直接文字選擇；Ren’Py 專屬三種呈現、命令匹配、條件、效果、回退 16 項通過。邏輯-only RPY 保留原選項分支，完整互動呈現需隔離原生排演。
- 本版維持正式原型原主線及正式玩法檔不變，屬作者可配置的演出適配層。

`node tools/test_interaction.cjs`、`python tools/test_interaction_browser.py`（Chromium/Playwright）、`python tools/test_interaction_engine.py <RenPy SDK 目錄>`。

## B35｜證物與同畫布對照

在劇情條件工作台的「文件／證物檢索」指定一或兩個素材 ID、證物標題及備註；唯讀載入倉庫資料夾即可從清單選擇道具或事件圖，預覽原圖及審核狀態。資料與素材 ID 留在同一劇情資料，不生成或改畫圖紙。

- 原生排演可開「查看證物」暫時檢視，並排原圖與可捲動備註，不改旗標、語氣或任何選項。兩張圖皆可載入且實際點陣尺寸相同才顯示疊圖功能，第二張透明度可調；不同尺寸、缺件或不適用的圖像不自動拉伸校對，維持並排／缺件提示。
- 正式隔離排演只複製已完成且引擎用途的素材；候選只允許明確私下預覽且禁止包裝。檢視不代表判定窗格差異，既有正式 W-17 程式線稿及點選區仍不改。
- 證物文字可納入 B30 譯表，素材 ID 不會變。Node、Chromium 唯讀檢視和原生 40 項（缺候選、私下預覽、核准同畫布、不同尺寸）均通過；測試為技術用 PNG，並非 A 組正式兩張圖紙。

`node tools/test_evidence.cjs`、`python tools/test_evidence_browser.py`（Chromium／Playwright）、`python tools/test_evidence_engine.py <RenPy SDK 目錄>`。

## B36｜原彩窗染色演出

時間軸可加入「彩窗」 cue，安排顯示／隱藏、位置、原比例縮放和透明度，完整保持 400×460 彩窗在舞台範圍內。原卡使用清單中 `window_card`（原 400×460 透明 PNG），與正式 `IwtGlass` 的五人留痕圖形同位置疊合。原生隔離排演讀取當時真實留痕，下一句、存讀和回退按狀態更新；cue 不創造新的留痕。

- 瀏覽器從唯讀素材目錄預覽原卡，勾選五人的「彩窗試看留痕」可比較各種樣式，但不會寫回劇情或演出 JSON。若原卡缺件、非透明或錯尺寸，不生成替代彩窗。
- `tools/build_glass_geometry.py` 按原 `game/trace_art.rpy` 的 `IwtGlass` 錄製繪製操作並產生 `editor/glass-geometry.js`，含來源摘要；32 種留痕組合及取得順序與原始操作一致。此為原幾何的程式化預覽，不繪製新素材。
- 原卡 Git blob `bea26e42cdbb4a73da65a165451c2ecad06d318e` 已用 Chromium 實際像素與 Ren’Py 原生顯示、兩人染色、隱藏、讀回／回退確認；未核准時不複製、不顯示。
- 正式遊戲／原留痕機制本身未改，正式何時顯色由總監劇本決定。

`python tools/build_glass_geometry.py --check`、`node tools/test_glass.cjs`、`python tools/test_glass_browser.py`（Chromium/Playwright）、`python tools/test_glass_engine.py <RenPy SDK 目錄>`。

## B37｜一鍵預檢與可驗收建置

Studio 選擇劇情 JSON、新排演資料夾及 Ren’Py SDK，按「預檢＋建置＋Lint」即可完成原稿格式、有限狀態、檔案／審核及 SHA-256、原稿不變校驗、隔離建置及 Ren’Py Lint。報告另存為新排演目錄旁的 `目錄名-workflow.json`，不會覆寫既有報告、原稿或正式素材。

等效 CLI：`python tools/rehearsal_workflow.py IWT-story-logic.json NewRehearsal --sdk <RenPy SDK 目錄>`。只要預檢可加 `--audit-only`（無 SDK）。若作者選擇私人測試包，額外指定全新目錄 `--package-dir NewPrivateQA`，會核對封包內腳本、素材路徑及 SHA-256、字型／授權檔、無開發資料；候選預覽不可打包。條件死路、路徑探索達一萬上限、核准文件缺失或原稿／素材中途更動時阻擋建置或打包。尚未核准的素材仍可明示缺件，不等同正式完成，報告的正式發行核定永遠為 false。

Python 預檢／封包完整性、安全拒絕、原生隔離建置 Lint 與技術測試 PC ZIP 已驗。真正 04-B 及正式原型桌面 QA 沿用獨立工作流；不以僅 Lint 當作全遊戲測試。 [48 項驗收矩陣](../docs/b-acceptance-matrix.md)。

`python tools/test_workflow.py [RenPy SDK 目錄]`。

## B38｜作者遮罩轉場

在時間軸先指定構圖變更，再以轉場 cue 選「作者遮罩」。素材 ID 必須是清單「動效」類的 1280×720 非交錯 8-bit 不透明灰階／RGB／RGBA PNG（控制紅色通道，建議灰階），正向白色先顯露新畫面、反向黑色先顯露，可選 1～256 的 2 次冪柔邊長度。遮罩不得含透明像素。不生成正式遮罩，A 組提供與核准來源。

Chromium 對原畫面實際像素做對照，按 Ren’Py ImageDissolve 的時間及 ramp 混合；Ren’Py 排演使用原生 ImageDissolve。預覽或正式排演缺件／未核准素材以普通淡接代替，避免假造遮罩。候選明確私人預覽且不得包裝；減少動態、快轉／讀檔及回退遵循原轉場規則而不重播。B37 預檢辨識遮罩素材 hash。測試採合成技術色塊，非正式事件演出。

`node tools/test_mask.cjs`、`python tools/test_mask_browser.py`（Chromium/Playwright）、`python tools/test_mask_engine.py <RenPy SDK 目錄>`。實際瀏覽器中途白／黑顏色及反向驗收、原生核准／候選 fallback／減動態 8 項通過。

## B39｜四聲道獨立混音

隔離排演使用四個獨立 mixer：music 配樂、iwt_ambience 環境、sfx 事件、iwt_detail 細節。設定可調總音量與各聲道、逐一靜音或全部靜音；靜音保留之前玩家增益，循環不因靜音重新啟動。若為舊隔離版本，首次把先前共用音效增益及靜音帶入環境／細節，之後設定彼此獨立。正式遊戲設定未更動。

瀏覽器時間軸試看片有總音量與四個臨時聲道增益，乘在原作者 cue 音量上；可在漸變／播放時即時調整，不覆寫作者 cue 或觸發重播，也不儲存到劇情檔。原生玩家設定由 Ren’Py 管理，讀檔及回退不會覆蓋玩家音量；劇情自行控制的聲道目標與 fade 仍依原稿恢復。

Chromium 真實音訊物件四路增益、零音量／恢復、JSON 不變及原 B27 循環重用／漸變回歸；Ren’Py 原生四路、總音量、獨立靜音、舊增益、cue 與讀回 16 項通過。均使用靜音 PCM 技術檔，沒有生成正式配樂。

`python tools/test_mixer_browser.py`（Chromium/Playwright）、`python tools/test_mixer_engine.py <RenPy SDK 目錄>`。

## B40｜同場旗標／留痕條件式演出

在「劇情條件與留痕」選擇帶有演出 cue 的台詞頁面，「同頁演出條件」可設定布林／整數旗標比較及五人留痕有無；全部條件成立才執行既有 cue。可讓同一頁循環音量、配樂、畫面或彩窗依角色狀態改變，不需複製整段劇本，也不讓 cue 寫入旗標或分支。

- 條件保存 cue ID、場次、頁錨點、時間、類型與完整資料；改寫／移頁／變更 cue 後須明確核對重綁，不能套用過期條件。場次重新命名及作者譯本保留對應錨點，同一條件不改敘事路線。
- 讀原生台詞前套用當頁劇情效果，cue 觸發時檢查當局狀態。未成立的 cue 記為已處理但不執行，快轉／存讀／回退按原狀態及防 one-shot 規則回復。
- 統一工作區將劇情條件傳給時間軸的獨立試看，單獨時間軸亦可載入劇情邏輯 JSON。手動選旗標及試看留痕模擬一組狀態，非實際玩家前頁路線歷史；只匯出方向資料，不回寫玩家狀態。未帶條件的 standalone direction 按全部 cue 試看。條件工作台的閱讀試演顯示當頁實際條件執行／略過。
- Node 旗標／留痕、精確 cue 錨點、前頁篩選、改名／翻譯與路線不變；Chromium 實際 Audio 條件靜音／播放、工作區及原生 false one-shot、循環目標、存讀回退 11 項通過。音訊均為靜音技術測試，正式聲音由 A 組。

`node tools/test_cue_conditions.cjs`、`python tools/test_cue_conditions_browser.py`（Chromium/Playwright）、`python tools/test_cue_conditions_engine.py <RenPy SDK 目錄>`。

## B41｜真實六人私人效能量測

`python tools/profile_rehearsal.py <RenPy SDK 目錄> [--source 倉庫] [--output 新報告.json]`，或 Studio「六人效能量測」。選取六位已定稿的基礎立繪來源，保持核准與待接入之用途邊界，僅建立暫存私人預覽、不打包；正式教室背景、原彩窗在清單與檔案均可用時帶入。固定六人同場、微呼吸、雨、背景模糊、顯色及有／無減動態，使用兩秒短窗量測兩種狀態。

報告明列 renderer／GPU 名稱、實際物理窗大小、1280×720 虛擬大小、回呼次數與每秒回呼、中位／P95 間隔、累積程序峰值 RSS、建置時間、使用的六圖 SHA-256 與審核用途（非遊戲成品 FPS）。本機軟體 llvmpipe、實際 922×519 物理窗、六真圖與原彩窗、缺本機正式教室：活躍約 43.95 render callbacks/s（P95 46.07ms）；減動態約 60.97/s（P95 27.29ms）。這是一輪受控暫存壓力基準，不能保證最終成品或玩家硬體速度；程序峰值為累積值，不可當每模式獨立記憶體。

完整雙平台 CI 會使用真正倉庫的背景、字型、六人與原彩窗，並只保存技術報告 JSON；原型及正式核准素材的私人 04-B 測試包照原工作流建置，私人六人候選排演從不包裝。

## B42｜已定稿六人共用底稿與正式接入準備

統一工作區「加入六人基礎配置」與角色工具「加入核准基礎配置」從 `docs/assets.csv` 六個已完成基礎 ID 生成角色規格，保留使用者既有角色不覆寫；未核准的角色不指定基礎素材，未核定身高、頭像、差分、閉眼、色票與樣式不填假資料。生成檔為 `editor/approved-profiles.js`，由 `python tools/build_editor_profiles.py --check` 核對相關六個清單列；源圖不複製也不改核准。

`python tools/asset_adoption_audit.py [--profiles 角色 JSON] [--output 新報告.json]` 或 Studio「正式接入盤點」以實際 PNG、alpha 錨點、SHA-256、現行用途與建議路徑確認交件。所有正式路徑僅建議；基礎圖定稿不作為八表情差分、引擎接入及正式演出核准。見 [正式接入交件單](../docs/asset-adoption-checklist.md)。Node、實際六圖、Chromium 原圖預覽及作者備註保留測試已通過。

## B43｜離線瀏覽器完整回歸

開發驗收可用 Studio「瀏覽器全回測」或 `python tools/browser_suite.py --report 新報告.json`。此工具自動列出／執行所有 `test_*_browser.py` 及角色差分串接測試，一項失敗仍完成其他獨立測試，最後給逐項結果、耗時與非零退出碼。可用 `--list` 檢視、`--only test_workspace_browser test_cue_conditions_browser` 指定名稱。實際 20 組於離線 Chromium 本機全部成功，以實際核准六圖／原彩窗或明確技術用圖、純靜音檔測試。

瀏覽器開發驗證依賴固定 Playwright（`python -m pip install -r tools/requirements-browser.txt`，`python -m playwright install chromium`）。若已安裝可指定 `CHROMIUM_PATH`。編輯器日常離線使用不需 Python、Playwright 或外部網路。GitHub 的 `qa/browser-study` 專用分支／手動工作流執行全部瀏覽器試驗並保存回歸 JSON，不觸發正式發行。

## B44｜效能優先模式

原生隔離排演設定新增「效能優先」。預設關閉，由玩家明確選擇；與減少動態獨立。開啟時使用原 cue 的最終站位、縮放、色彩與透明度，停用昂貴背景模糊、持續呼吸／眨眼、震動及動態轉場，特效保留靜態樣式，不改作者 cue、故事旗標、留痕、配樂計時、原圖或存讀。關閉即恢復原渲染目標。瀏覽器時間軸也有對應試看開關，不保存到方向 JSON。

B41 完整軟體 renderer QA 真六圖加正式教室與原卡在 CI 壓力情境約 12.6～13.7 render callbacks/s，不能當成品 FPS。B44 本機使用原正式教室（Git blob `975abfd83c71e56063ad687cd6609ec347c161d0`）、六真圖與原卡，llvmpipe 物理 922×519、虛擬 1280×720；同一輪量測活躍 35.76 回呼/s、減動態 50.11/s、效能優先 61.19/s，P95 間隔 68.04 → 23.98 ms（活躍對效能優先）。約 71% 本機回呼率改善，非顯示 FPS、硬體通用基準或正式成品承諾。另驗原生模式切換 10 項、Chrome 實際模糊像素恢復、匯出資料不變。

`python tools/test_performance_browser.py`、`python tools/test_performance_engine.py <RenPy SDK 目錄>`、原 `python tools/profile_rehearsal.py <SDK>` 現在報告三種模式。正式演出和使用者硬體實測仍待總監與正式素材。

[八大類開發路線](../docs/b-engineering-roadmap.md) · [目前交接](../HANDOFF.md)

## B48｜工作區自動帶回與本機復原

統一工作區會在編輯工具變動後自動收回資料，另有短間隔補收；切換工具、匯出工作區、匯出建置副本前先收回目前工具的已確認欄位。劇本場次標題及台詞輸入即更新；其他尚未確認的暫時欄位（例如未完成的數字或 ID）須先離開欄位，尚未採用的手稿預覽並非工作區資料。手動帶回仍可使用，工具無回應或格式不合法時不切換，也不覆寫既有有效草稿。

本機復原有獨立歷史選單及「建立快照」按鈕。以本機 file:// 開啟時使用同一檔案路徑的瀏覽器 localStorage 原子日誌（最多 12 份，容量不足縮減舊快照）；HTTP 本機服務則用 IndexedDB。頁面重新開啟後選擇快照並確認復原，不自動覆蓋空白或已載入工作區。遇容量不足、停用儲存或資料損壞會明示，舊日誌保留；仍可手動匯出 JSON。復原不是 Git 備份，不跨瀏覽器、清除網站資料或不同檔案位置；瀏覽器儲存亦非加密保險箱。定期匯出才是長期可靠備份。

新增測試 `node tools/test_workspace_recovery.cjs`（份數、去重、原子容量失敗及損壞保護）與 `python tools/test_workspace_recovery_browser.py`（七工具中未手按帶回的切換、重載復原、舊版選擇、立即匯出及無儲存退回）。不改正式劇本、藝術資產、Ren’Py 執行碼或現行 0.11-study 原型。

## B49｜Word DOCX 正文與 V6 標記匯入

於「劇本」→「手稿匯入」→選擇本機 DOCX（最高 20 MiB；正文解壓 8 MiB），不需 Word API、帳號、外掛或網路。讀取內部 WordprocessingML 正文，保留段落順序、可見正文、定位字元及手動換行；表格依列轉為定位字元文字，頁首頁尾、註腳、影像、部分非純文字結構不匯入並提示。宏、加密、異常 ZIP、CRC 錯誤、XML 外部實體拒絕。Word 修訂保留插入及移入的可見文字、不含刪除字，並提示核對。

預設「純文字段落」，不猜人物。作者可另外選「V6 明確標記」：例如以下是**非正篇技術範例**，每段間空一行：

```text
CH01_SC01｜技術範例

埃斯特（內心）：原文［顯色：暖橙］

（動作）保留舞台備忘

奧蕾莉亞

回應。

下一場：CH01_SC02

CH01_SC02｜次場

維拉：另一句。
```

明確場次 ID 轉小寫，只有明寫「下一場」才連接；具名角色前綴及獨立角色標記可辨識。未定義發言者維持原文旁白；【玩家選項】和未定去向文字保留待人工設定，不推測路線。主場、顯色、抽空聲音、CG、音效標記與舞台段落成為 `manuscriptImport.notes` 待核對備忘，不直接轉成 cue、台詞或遊戲規則。備忘含匯入時場次／段落／預計頁位置和原文，編輯後需再定位。核對預覽後才採用，原始 Word 不更動。

草稿／工作區 JSON 保存備忘，可另外「匯出舞台備忘」成 `IWT-manuscript-review.json`；舊結構手稿文字輸出不含備忘，會提示。尚未確認的手稿預覽不是已採用工作區。Node 明確標記測試、Chromium 真 DOCX deflate/無壓縮、表格、修訂、CRC／宏／DTD 拒絕及原稿雜湊保留已本機通過。

## B50｜章節審閱、明確核准與隔離接入

在 `python tools/studio.py` 點「章節審閱與核准」。選候選劇情 JSON、上次已核准的基準 JSON（新章需明確勾選全新章節）、**倉庫外的全新審閱資料夾**。工具複製候選、基準，產生完整 JSON unified diff、審閱摘要與 SHA-256 指紋，綁定現行正式程式、原稿、V6 文件、素材清單及候選引用檔。原型獨立排演可忽略候選素材，但正式候選審閱不允許未核准、未接入、缺檔、不可達或不可收束的路線。舞台備忘和警告須人工核對。

作者檢查完整差異後，自己輸入該審閱完整指紋，明確核准候選與確認提示；核准不是電子簽章、不是發行核准，也不自動改寫原稿或遊戲。選 SDK 及倉庫外全新排演資料夾，執行「建立核准隔離排演＋Lint」，再核對整個審閱的來源指紋；任何來源、素材、差異、候選或正式工作樹改動即停止並重新建立審閱。成功才留下 `integration-candidate.json`，供技術組按核准場次接入，不會出現自動覆寫正式 `game/`。

CLI：

```bash
python tools/chapter_review.py prepare chapter.json ../review-ch01 --baseline old-ch01.json
# 首次創建的章節可改用 --new-chapter，不假設舊版。
python tools/chapter_review.py check ../review-ch01
python tools/chapter_review.py approve ../review-ch01 --confirm <完整review_digest>
# 若有提示，完整核對後才能加 --ack-warnings。
python tools/chapter_review.py stage ../review-ch01 ../approved-ch01 --sdk /path/to/renpy-sdk
```

本機審閱包內含原文、差異及作者操作記錄，應保持私人，不提交候選資料。B50 增加純 Python 及雙平台原生 Lint 測試，測試文件使用技術假資料。

## 總監角色比例基準（2026-12-29）

新加入六人配置由 [character-proportions.json](../docs/character-proportions.json) 讀取核定 cm 與兩欄頭身原值（欄義尚待命名）；以 168 cm＝440 px 等比設定初始可見高度，原始 PNG 不縮放、不覆寫。既有工作區可在離開角色／構圖工具後按「套用總監身高／頭身」，確認後僅更新六人身高及兩欄原值，保留圖片 ID、差分、筆記、既有預覽高度與構圖。查看[完整角色美術規範](../docs/character-art-standard.md)。

## B51｜四層對話排演（0.29）

在演出時間軸選一頁，新增「四層對話」指令；設定主場角色或延續，及本句六位色碼（空白＝白色）。此 cue 限 0 ms。發言人及 DOS 代碼仍由台詞決定；主場在同場延續但換場重置；句色每頁重新決定；長期留痕只由劇情旗標／留痕規則更新。既有 04-B 沒有新 cue 時維持預設。隔離引擎包含六人的靜態簡化框型、游標、灰階頭像與獨立留痕；動態專屬造型與正式章節演出不在此批修改範圍。

本機 Node `node tools/test_dialogue_layers.cjs` 及 Chromium `python tools/test_dialogue_layers_browser.py` 驗證；`python tools/test_dialogue_layers_engine.py <SDK>` 檢查真正 Ren’Py 翻頁、存讀、回退和留痕。正式遊戲 `game/` 不變。

## B52｜敘事連貫性檢核（0.30）

在劇情條件工具選場次或台詞，新增「敘事檢核」。填作者提醒（例如劇本明示的知情時機），分類僅作索引；指定進場、台詞效果前／後、台詞完畢選項前或結局（也可適用全部終點）。用既有旗標或留痕資料定義適用條件及至少一個必須成立的條件，全部採 AND 判斷。台詞效果後對應正式引擎顯示該句時的狀態。旗標由作者設定的效果更新，不由檢核自行寫入。規則不限特定角色；不猜測正文、人物知情或伏筆。

檢查全部可達狀態（上限 10,000）會列出符合適用條件的次數、失敗次數、第一條最短見證路線（場次 ID、選項順序、旗標、留痕），並標示尚未觸發；達上限時不表示完整通過。可在「固定終點（可不指定）」明確選擇唯一結局場，任何其他可達結局或該場未能抵達均阻止接入；未指定則不預設唯一終點。每個規則可設定阻止接入或只提醒，嚴重失敗阻擋工作區的可建置匯出、原生隔離編譯及 B50 接入預檢。草稿仍能修改／試讀。台詞重寫後舊錨點必須明確重綁；場次改名與作者翻譯依現有機制同步。

驗收：`node tools/test_continuity.cjs`、`python tools/test_continuity_browser.py`，不含正篇故事假設；機器報告不含台詞正文。

## B53｜私人差分技術驗收

Studio「私人差分驗收」或 `python tools/sprite_review_gui.py` 選倉庫外的候選資料夾，逐張選角色、用途（expression 局部表情、pose 姿勢、outfit 換裝、portrait 頭像）、PNG 與角色表演意圖。檢核只讀候選與 `spr_<角色>_01` 已批准母圖。檢查 PNG CRC、透明有效區、畫布、腳底座標與局部輪廓差、母圖及候選 SHA-256、重複內容。局部表情需同畫布及嚴格腳底對齊；姿勢及換裝可另行配置；頭像不比較腳底。沒有生成時母圖指紋只能證明對照了現行母圖，不能證明衍生自它。

批次 CLI：`python tools/sprite_variant_review.py 外部候選資料夾 manifest.json --output 倉庫及候選資料夾之外的新報告.json`。清單結構如下，實際圖片、檔名及意圖由作者填寫：

```json
{"kind":"iwt-sprite-review-v1","entries":[{"id":"candidate_vera_1","role":"vera","kind":"expression","path":"example.png","intent":"待作者填寫角色神韻","motherSha256":"由作者填寫原母圖實際 SHA-256；未知時移除此欄"}]}
```

只產生可供作者審查的文字 JSON，絕不新增、改圖、移圖、上傳、覆寫清單或認定正式接入。機器通過只代表技術條件，不代表角色神韻、臉部、比例、衣裝與紙墨畫風符合規範；請先參考[角色差分與表演提案](../docs/character-performance-standard.md)，再由總監核准。驗收：`python tools/test_sprite_variant_review.py`；完整倉庫時另以已存在的母圖私人複本確認重複提示。

## B54｜穩定識別碼與可攜進度（0.31）

劇本編輯器「保留場次／頁面穩定 ID」只為缺少 ID 的場次和頁面分配隨機識別碼，既有值不變；移動、編輯、場次改名、圖節點新增、手稿 `@scene-key`／`@line` 交換和作者翻譯保留它。新版有穩定 ID 的 cue／台詞規則在 ID 不符時明確報失效，不因兩句相同文字而默默套用。舊 JSON 仍可閱讀，純舊稿和未保留 ID 的 Word 重匯入不假裝有穩定關聯。

劇情條件試讀在正文頁按「保存可攜進度」，只輸出 JSON：場次及頁的穩定 ID、選過的原始選項／接續場、旗標、留痕。新版本打開「核對並恢復進度」會從入口重放原路線、核對選項唯一與可達、每頁實際效果、旗標與留痕完全相同才恢復。場次改名、頁移動、同 ID 文本變更需明確確認；缺失、歧義、狀態不同一律阻擋。原生遊戲的 .save 檔不被讀取、反序列化或複製。CLI `node tools/checkpoint_inspect.cjs 新版故事.json 可攜進度.json` 可獨立核對。

排演原生存檔 ABI v4 的相容指紋從實際生成的所有腳本、字型和媒體內容計算：例如僅 JSON 排版不同的同一份劇本共用命名空間，而改動正文／演出／引擎／原圖，或把正式核准排演切換成私人候選排演，就會隔離存檔。舊 v3 原生存檔保留在原處，本版不嘗試盲目搬移或打開外部 pickle。跨內容改版的原生可攜進度匯入／匯出是後續項目。

本機 `node tools/test_checkpoints.cjs`、`python tools/test_checkpoints_browser.py`、`python tools/test_save_compat.py`，完整原生驗收另向最後一個指令提供 Ren’Py SDK。

## B55｜原生可攜進度：跨內容的私人恢復排演

在隔離 Ren’Py 排演讀到正文頁，開啟排演選單「匯出可攜進度」；會把跨版本 JSON 儲存在本次原生存檔目錄，通知顯示本機位置。記錄當前頁面識別碼、實際選項及場次接續、旗標和留痕；不讀寫其他遊戲的存檔。

使用 B54 的 `node tools/checkpoint_inspect.cjs 新版故事.json 可攜進度.json` 核對後，執行：

```text
python tools/build_rehearsal.py 新版故事.json 全新恢復排演目錄 --resume-checkpoint 可攜進度.json
```

若穩定 ID 對應文字、順序或場次名稱已變更，請先審閱，再明確加 `--accept-revised-page`。效果或路線與舊進度不符、缺失、歧義一律不建置。新排演從經驗證的頁面開始；在背景重放先前的旗標效果、留痕及 cue 最終狀態，抑制一次音效與瞬時演出，當前頁同樣恢復穩定狀態而非精確毫秒；不恢復舊版本逐格畫面、回退歷史或任意 native pickle。恢復專案標為 resume-only，Studio 私人 QA 打包拒絕，正式遊戲不變。

測試 `python tools/test_native_checkpoint.py [Ren’Py SDK]` 分別驗證修訂確認、不可打包、生成重放程式與真正 SDK 匯出／恢復。

## B56｜長劇本路線驗證效能

驗證時一次索引場次、明確台詞效果、選項規則和作者檢核錨點；不再逐個掃描無效果、無狀態檢核的頁面，也不反覆對完整規則表尋找。邏輯效果順序、前／後頁檢核、旗標留痕、路線可達性和重現路徑不變。合成 18,000 頁、1,200 效果、120 狀態在同一機器單次測量 309.9 ms → 79.9 ms，僅作本次工程比較，不是其他電腦速度或整個遊戲 FPS。回歸 `node tools/test_route_performance.cjs`，不設可能受機器影響的時間硬門檻。

## B63｜程式化角色演出

在 [VFX 試看片](vfx.html)／時間軸追加埃斯特無色觀測與互相影響、奧蕾莉亞橙色向外與紫色向內四種純程式 cue；共 7 種通用＋4 種角色變體。由作者指定位點、不新增狀態、不自動染色。[技術規格與演出邊界](../docs/b-vfx.md)。

## B60｜敘事 VFX 試看片

新增三種無圖檔效果，原四種保留；開啟 [VFX 試看片](vfx.html) 對照七種灰盒效果、強度和留痕，預設靜態，可匯出非正篇 PNG。時間軸下拉可選；精神層回響只顯示已取得留痕。[完整技術規格](../docs/b-vfx.md)。

## B57｜排演原生特效減載

雨雪保留既有 24Hz 更新。膠片顆粒原設計每秒 8 個離散畫面，異常特效每秒 2 個離散畫面，排演只在原時間刻度改變時要求刷新；若其他動畫引發重畫，重用同刻度的數值幾何。粒子隨機種子預算一次；減動態沿用原來靜態畫面。不快取 Ren’Py render surface，不改色彩、粒子數、位置公式及作者 cue，正式遊戲未改。提交本機逐樣本舊幾何完全一致測試 `python tools/test_fx_geometry.py`，原生四模式 `python tools/test_fx_engine.py <SDK>` 已通過 [Windows／Linux 驗收](https://github.com/lunagreen705/IWT/actions/runs/52436731194)。不把更新請求減少當成畫面 FPS 提升。

## B59｜一鍵離線啟動與私人建置

解壓完整倉庫後，Windows 雙擊 `IWT-Editor.cmd`，Linux/macOS 可執行 `sh IWT-Editor.sh`；預設開啟統一工作區。瀏覽器編輯不需網路、帳號、Node 或 SDK，即使缺 Python 仍可直接開啟 `editor/workspace.html`。命令列的診斷及建置需要 Python 3.11+，建置另需 Node.js 18+ 與作者自己安裝的 Ren’Py SDK（既有 QA 使用 8.6.2）。

Windows（Linux/macOS 改為 `sh IWT-Editor.sh`）：

```text
IWT-Editor.cmd --diagnostics
IWT-Editor.cmd --studio --sdk "D:\Games\renpy-8.6.2-sdk"
IWT-Editor.cmd --build "D:\Work\IWT-story-logic.json" --output "D:\Work\IWT-Rehearsal" --audit-only
IWT-Editor.cmd --build "D:\Work\IWT-story-logic.json" --output "D:\Work\IWT-Rehearsal" --sdk "D:\Games\renpy-8.6.2-sdk" --package-dir "D:\Work\IWT-Private-QA"
```

SDK 選擇優先：明確指定 `--sdk`、環境變數 `IWT_RENPY_SDK`，再查倉庫內或同層的 `renpy-8.6.2-sdk`／`renpy-sdk`。工具只核對選定啟動檔，不自動下載、不安裝、不掃描使用者其他目錄，版本與實機能力由原生 Lint 確認。Studio 可先按「離線環境診斷」，指定作者匯出的邏輯 JSON、倉庫外新排演與包目錄，按「一鍵私人 QA」並確認，依序預檢、建置、Lint、打包及核對 ZIP。候選預覽與私人恢復排演不可打包。報告及輸出不覆寫，沒有公開發行或改動正式遊戲。

本機測試 `python tools/test_local_launcher.py` 核對系統啟動腳本、SDK 選擇、原檔不動、實際預檢及拒絕覆寫；`python tools/test_workflow.py <SDK>` 在原生 Windows／Linux CI 驗證命令列一鍵建置、Lint 與安全包。[最新整庫 CI](https://github.com/lunagreen705/IWT/actions/runs/52443714690) 及 [Windows／Linux 原生一鍵建置](https://github.com/lunagreen705/IWT/actions/runs/52443717937) 全通過。macOS shell 啟動相容設計，未有 macOS 原生實機測試。
