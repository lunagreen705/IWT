# IWT Editor 0.7｜離線劇本與遊戲製作工作台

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
- 「私人測試包」僅接受新版隔離排演報告、無預覽素材、每個已登記素材的 SHA-256 相符、無多餘素材及腳本，並要求新輸出位置。包名 `IWTRehearsal-0.5-rehearsal-pc.zip`，保留原生 .rpyc，排除草稿源碼、內部報告、測試與存檔。打包不等於發布。
- 工具全程離線，需作者電腦已安裝 Python（含 Tkinter）、Node 及 Ren’Py SDK。若不能開 GUI，可繼續直接開啟各 HTML，使用 CLI 建置。

驗收：Graph Node／Chromium、Studio 命令及打包政策測試、F3 原生試演回歸通過；使用官方 SDK 生成私人測試 PC ZIP、驗 ZIP 及 Windows/Linux 啟動檔、排除源碼和報告、Linux 解壓後 Lint 通過。尚未在有實體桌面的 Windows 電腦開啟 Tkinter 或執行 Windows 成品；不是正式 IWT 的發行版。

## B23 角色資產、差分及美術規格

從劇本、素材或 Studio 進入 `characters.html`；選完整 IWT 倉庫資料夾，再按「IWT 六人預設」。只引用清單中基礎立繪 ID，不會重建母圖或設定未由作者核定的身高。

- 每人有基礎立繪、代碼、可選設定身高、畫面高度、腳底修正及頭像裁切，另可記錄三視圖、服裝／五官細節、標準色票、表情差分、姿勢、服裝及光影參考。
- 可指定既有來源素材 ID，不必把單張立繪、表情圖集和三視圖混為一物。裁切以原圖像素設定，支持等分圖集格、局部透明 PNG 匯出。取色選取畫布實際有色像素；光影使用原圖透明度上的疊色試看。
- 匯出角色規格 JSON 只保存 ID、裁切座標、色票、備註及配置；匯出 B19 構圖可傳入角色基礎圖、腳底修正與顯示高度。局部 PNG 是審稿衍生檔，不自動列入素材清單。B24 已支援差分與個別頭像配置從角色 JSON 傳到 B19、B20 及隔離 Ren’Py 排演；正式母圖換入與差分選稿仍由總監核准。
- 測試：現行 60 項清單及六人母圖 ID、合版格裁切、色票、光影資料、構圖輸出。離線 Chromium 實際載入六張經 Git hash 核對原圖，測試諾拉 380×380 頭像裁切及保留未定身高，以及合成圖集格、透明 PNG、JSON 往返與取色。

## B24 角色配置接入原生演出

- B23 的表情／姿勢／服裝參考可各自指定來源裁切與選用頭像；預設頭像可由特定差分覆寫。基礎立繪不會被修改。同一角色只在選定配置時改變差分。
- B19「載入角色規格」可選角色及基礎／差分，支援引用舊圖集指定格作單張演出（不直接將整張圖集當立繪）。構圖 JSON 除原有座標外可含 character、variant、crop 和 portrait；舊 JSON 仍可載入。
- B20 依當頁說話角色與構圖中的角色 ID 顯示灰階頭像；匯出時間軸保留相同素材 ID 和裁切座標。隔離 Ren’Py builder 對 RGBA／不透明 RGB PNG 量測裁切後 alpha 範圍，沿用既有腳底錨點，原生對話顯示指定頭像。索引／tRNS 等不支援格式會明示跳過，不自動改圖。
- Native 預設核准素材規則保持，待接入的新基礎／差分須明確 private preview 且不許打包。角色資料及構圖可調整，不會讓候選自動變成正式。
- 實測既有維拉舊圖集的第三格 512×1024、原圖頭像框 355×355，自角色規格進入 B19／B20，並由 Ren’Py 8.6.2 原生畫面顯示立繪與灰階頭像。這是舊圖集技術驗收，**非新版正式差分選定**。試驗目錄只有相關圖，正式字型缺件警告仍保留，完整倉庫建置才會複製正式字型。另以合成驗收圖驗證差分頭像、RGBA 裁切、JSON、無網路及原生存讀回歸。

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
- `python3 tools/verify.py`：沿用整倉庫交接與原稿驗證。完成真正接入後，另跑 Ren’Py Lint 和桌面測試。

[八大類開發路線](../docs/b-engineering-roadmap.md) · [目前交接](../HANDOFF.md)
