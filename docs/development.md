# 製作與版本說明

## 目錄

| 位置 | 內容 |
| --- | --- |
| [game](../game/) | 04-B、圖紙對照、〈頁邊〉與姊妹表情。1280 × 720，獨立存檔位置。 |
| [writing](../writing/) | 作者提供的三項靈感與融合描述、五個人物方向、前稿、04-B 原稿及開場閱讀版。 |
| [docs](./) | 創作意圖、主角設定、世界與角色、美術規格。 |
| [renpy](../renpy/) | 原始試作逐版解開存放，包含原說明、原碼、原圖與字型，可各自啟動。 |
| [art](../art/) | 場景概念圖、角色試畫、作者指定的兩張 WebP 與全部 PNG 的索引。 |
| [web](../web/) | [試演目錄](../web/index.html)、美術圖錄與各版互動試作，共用倉庫內的美術素材。 |
| [tools](../tools/) | 開場轉換、檔案核對與封存清單使用 Python 3。重繪幾何圖集另見[介面說明](interface.md)。 |

## 每次交付

打開[交接任務表](../HANDOFF.md#雙組並行任務)，看各組已完成的部分和下一步。兩組分頭作業，合併時保留彼此的進度。每次更動都在同一筆提交更新交接，規則見 [AGENTS.md](../AGENTS.md)。

[交接檢查](../tools/check_handoff.py) 核對版號、五個摘要欄位與至少兩組不同的進行中任務。從根目錄執行 `python3 tools/verify.py --base HEAD` 比對尚未提交的修改。若已提交，改填本次變更前的提交。相對基準有改動時，即使版號相同，也要改寫「本版變更」。只跑 `python3 tools/verify.py` 會檢查當前內容，不比對歷史。以 `python3 tools/test_handoff.py` 回測驗證器。

## 歷版原型

| 版號 | 專案 | 內容 |
| --- | --- | --- |
| 0.1 | [Lamplight](../renpy/Lamplight/) | 〈留燈〉六句。教室與宿舍、六表情表、逐字顯示和指定整句變色。 |
| 0.2 | [LamplightCast](../renpy/LamplightCast/) | 在相同台詞上切換原版、回眸、挑眉、銀杏。 |
| 0.3 | [LamplightExpression](../renpy/LamplightExpression/) | 圍巾與抱書兩款，各三種表情。當時按替代方案測試。 |
| 0.4 | [LamplightSisters](../renpy/LamplightSisters/) | 兩人正式拆為同學與妹妹。〈頁邊〉七句，說話者與頭像同步。 |

將 Launcher 的專案目錄指到 renpy 可單獨選取四版。各版內容按原始 ZIP 的路徑與檔案位元組逐項比對，結果記於 [清單](../tools/archive.json)。GitHub 工作目錄使用精簡字型，執行 `python3 tools/fonts.py --restore` 可還原歷版全部原始位元組。詳見[原始字型與授權](../vendor/noto/README.md)。不另重複保存 ZIP 容器。不要把多個版本的 game 目錄覆蓋在一起。

## 姊妹表情試看

主專案沿用 0.5-study 的 03 入口使用獨立的畫面變數，離開時不修改劇情內的表情。兩側點選表情可切換單人，底部可重設兩人或回到目錄。表情圖集與頭像位置統一由 [lamp_ui.rpy](../game/lamp_ui.rpy) 管理。0.6 更新了開場和顯色，表情試看維持獨立。歷史試作保留原貌。

編號 01、02、03 為原有的平常、遮掩、微笑。04、05、06 分別為疑惑、不滿、難過。07、08 為驚訝、沉思。劇本中的 classmate_pose 和 sister_pose 都以 0 起算，例如姊姊疑惑、妹妹沉思對應 3 和 7。

## 0.6 劇本與演出校對

1. 編輯 [04-B 作者原稿](../writing/opening-04-b.txt)。每行一個獨白節拍，行首 `> ` 為終端機顯示，相鄰提示合併為同頁。全形括號內的音畫指示保留在稿件與引擎註解，畫面標記切換場次。切勿把演出提示念成獨白。
2. 修改顯色句時同步更新 [試演資料](../web/ink/cues.js)。執行 `python3 tools/build_opening.py` 產生 [閱讀版](../writing/opening.md) 與 [引擎稿](../game/opening.rpy)。只檢查請加 `--check`。
3. 根目錄執行 `python3 tools/verify.py`，交付前另加 `--base HEAD` 比對交接。檢查涵蓋交接、文字、表情、圖集、字型、封存檔與連結。若調整構圖，另見[點線面與重建方式](interface.md)。
4. 在 Ren’Py 8 Launcher 對根專案執行 Lint。試讀 01 的三行終端提示、代碼 09、最長段落、欣喜與好奇、扉頁和回目錄。重讀純字色模式，再看 02 第七句與 03 雙人表情。核對字型基線、圖層位置、翻頁和回退。歷史版請另選專案。

## 六人主場對照

[六人主場](../web/cast.html) 是獨立的網頁試演。[程式](../web/cast.js) 從[對照圖](../art/dos-cast.svg)依兩欄三列取出六扇窗。若重排向量圖，記得同步更新 `gallery()` 取景位置。姊妹換人比較沿用[〈頁邊〉首兩句](../web/ink/cues.js)，其他演示文字不寫入劇情。

可載入 `@napi-rs/canvas` 時，在根目錄執行 `node tools/test_cast.cjs`。兩種畫幅都要核對綠線留痕、換人、紅框微震、告辭倒數、折線驟停、覆寫與減少動態。本版兩種畫幅的 Canvas 測試已通過，瀏覽器點擊範圍、手機觸控與旋轉後的排版待驗。

## 0.7 姊妹主場試演

- 姊妹試演涵蓋 01 諾拉（我）、02 維拉、03 米拉。04 洛朗、05 基甸與 06 奧蕾莉亞的主場只在六人網頁試演，尚未接入引擎。全員代碼見[六人檔案](world-and-cast.md)。試演目錄的 01～04 是功能編號，表情選單的 01～08 是表情編號。舊程式鍵名 `classmate` 與 `sister` 保留，對應維拉與米拉。
- [網頁試演](../web/07.html) 直接讀取 [0.6 台詞](../web/ink/cues.js) 與 [0.7 資料](../web/stein/cues.js)。主場由讀者選擇。前後翻頁維持主場，姊妹互切維持同句。回到 01 保留獨白頁次，綠線選擇僅供這次比較。G 切換窗紋，T 試看留痕或紅框。減少動態時，正文直接顯示完畢，微震改為靜態亮邊。
- 〈頁邊〉未指定正式主場。Ren’Py 預設沿用原版框線，進入前可從獨立試演目錄右側切換。選擇主場和調整顯色為獨立控制。讀到第七句時應同時保有琥珀色情緒、當前主場和發言人米拉。兩張彩窗草圖與紅框試震只在網頁提供。
- 執行 `python3 tools/verify.py` 會一併檢查 [姊妹設定和素材](../tools/check_stein.py)。可選的像素測試用 `node tools/test_stein.cjs`，需可載入 `@napi-rs/canvas`。再實機核對兩種畫幅、七句、切換和回目錄。

## 0.8 美術試看

完整下載後用瀏覽器開啟[美術圖錄](../web/art.html)。選「姊妹 CG」比較兩版構圖，切換「疊框」與「完整入框」檢查頁邊。選「學院場景」用下拉選單或方向鍵逐張看。圖錄不讀寫存檔。完整原圖、場次和待驗項目見[美術設定](art-direction.md)與[分鏡](backgrounds.md)。

- 在根目錄執行 `python3 tools/check_assets.py`。再以有 `@napi-rs/canvas` 的環境執行 `node tools/test_art.cjs`，解碼 17 張原圖，測試選單、前後切換、第五句與對話窗邊界。另在瀏覽器實看完整入框時的比例和留黑。
- 執行 `node tools/test_stein.cjs web/07-bg01.html`，以放學後的製圖教室回測橫、直畫幅。原教室沿用 `node tools/test_stein.cjs`。兩個入口共用立繪、台詞、人物主場和動效。
- 0.7-bg01 僅提供原圖、鏡位記錄及教室試演。0.8 的場景事件、存檔和打包清單沿用主線。清單「網頁」指專用演出入口，「參考」與「待接入」的圖片也能在圖錄檢視。

## 0.8 桌面版驗收

在倉庫根目錄以 Python 3 執行。把 SDK 路徑改為本機目錄，這一版使用 Ren’Py 8.6.2。只做引擎測試時，第一個指令後可直接執行 `python3 tools/test_engine.py /path/to/renpy-sdk`。

```sh
python3 tools/verify.py
python3 tools/check_assets.py
python3 tools/test_engine.py /path/to/renpy-sdk --audio --screens dist/screens-08 --pc dist
```

- 工具在暫存目錄建立專案，先做 Lint。`--pc` 只打包指定模組、字型和清單中標為「引擎」的素材。核對 ZIP 完整性、兩個啟動檔、模組、素材與授權後才加入暫存測試腳本。測試通過才輸出 ZIP。`--screens` 保存實際畫面。請用新截圖目錄和未使用的 ZIP 路徑，工具不覆寫舊交付。
- [五組流程](../tools/engine_tests.rpy)覆蓋空存檔、取消覆寫、變更設定後讀回代碼 09、四個試演入口、三種姊妹主場、兩種口氣、回退、重試、疊圖與深夜讀檔。結束後另開一個程序，執行[重啟測試](../tools/resume_tests.rpy)，確認第一格回到代碼 09，再從第二格回到深夜。`--audio` 另需有 Vorbis 編碼的 FFmpeg。在第二份暫存專案建立靜音檔，檢查[聲道狀態](../tools/audio_tests.rpy)。正式音量、轉場與混音仍需聽測。
- 解壓 `IWT-0.8-study-pc.zip`，先在未修改的副本執行 `./IWT.sh . lint --error-code`。另取測試副本，把 `tools/engine_tests.rpy` 複製到其 `game/`，使用空白測試存檔目錄，執行 `./IWT.sh . test --report-detailed --nopersist`。程式退出後，在同一份測試副本加入 `tools/resume_tests.rpy` 到 `game/`，執行 `./IWT.sh . test iwt_reopen --report-detailed --nopersist`。Windows 可改用 `IWT.exe`。勿重包測試副本。
- 本輪 Linux 離屏執行通過 Lint、51 項流程檢查、6 項重啟讀檔與 12 項靜音測試檢查。解壓版重跑流程及重啟共 57 項通過。Windows 尚待實機驗收。先在視窗與全螢幕各操作一次，確認關閉可取消，存檔後重開仍可讀回，圖號可輸入，疊圖能點選，正文不被遮擋。
- [試玩流程](play.md#15-分鐘試玩)從 04-B 扉頁接往獨立的一天。記錄初讀到扉頁、成功查圖、結束時的耗時，回收玩家自己注意到的措辭。自動測試的運行時間不可當作遊玩時長。

[技術交接](engineering.md)列出模組順序、驗收方式與開場事件。A 組按事件排分鏡和聲音，B 組按相同事件接入引擎。修改[視聽清單](assets.csv)後可執行 `python3 tools/check_assets.py`，比對 `art/`、`game/art/` 和 `game/audio/` 中的媒體檔。歷史專案另由封存清單核對。

來源包括作者提供的文字和兩份 WebP、開發對話中生成的原創圖像與腳本，以及附授權的 Noto Sans Mono CJK TC。歷史網頁曾比較局部顯色及固定人物色，現版採指定整句顯色。

## 0.9 桌面版驗收

```sh
python3 tools/verify.py
python3 tools/verify.py --base HEAD
python3 tools/test_assets.py
python3 tools/build_catalog.py --check
python3 tools/test_engine.py /path/to/renpy-sdk --audio --screens dist/screens-09 --pc dist
```

沿用 8.6.2。暫存專案分開存檔，原始碼、測試素材與測試案例不放進 PC 包。先過 Lint、建包與 ZIP 清單，再測正式流程、兩槽重開、[閱讀與存檔](../tools/reader_tests.rpy)、[選單和疊圖](../tools/display_tests.rpy)、[八鏡試看](../tools/camera_tests.rpy)、[實際視窗](../tools/resize_probe.rpy)。可選 `--audio` 只用 FFmpeg 產生的靜音 OGG 驗聲道，`--pc` 會解壓到另一目錄，從成品啟動器重跑 Lint、五組流程和重開測試。全部通過才複製 ZIP。

- **兼容性**　以 0.8 版在空白測試目錄執行 `engine_tests.rpy`，保留第一格第 08 頁和第二格深夜舊翼。新版本在同一測試目錄執行 `resume_tests.rpy`，確認事件、圖號、修訂紀錄及未留下的路線。不可用玩家原檔跑回測。自動存檔落在開場 08、20、38、54、68、章扉及試段三個時段，快速通過或回退時略過。
- **節奏**　從新遊戲開始，分別走留下與先去機房。結束後選「試玩紀錄」，看扉頁、成功查圖、結束三個累計時間。直接進檢索不會補出扉頁耗時。計時保留在本局，讀檔接續，不上傳。記下初讀者是否主動發現措辭和綠線，過早收圖另列。
- **平台**　Linux 離屏畫面實測 896 × 504 及 672 × 504，再切至全螢幕並回視窗。Windows 仍需實機核對中文輸入法、視窗縮放與全螢幕操作、關閉確認、真正退出重啟、兩路疊圖。真人盲測及正式聲音留待有條件時執行。

### 0.9 驗收紀錄

Ren’Py 8.6.2，Linux 離屏。首次完整 SDK 119 項、解壓版 57 項通過。主流程之後加入存檔選單與輸入狀態的檢查。另測 0.8 兩格 6 項，讀取前後原檔 SHA-256 相同。另開一般程序確認視窗兩種比例、1024 × 768 全螢幕與還原。試玩時長須取自真人測試。

[Windows 自動驗收](../.github/workflows/desktop.yml)從 `qa/windows-study` 或手動啟動，在 Windows 2025 驗證 SDK 雜湊、引擎流程和解壓後的 `IWT.exe`。只讀倉庫，不上傳桌面包、存檔或畫面。初次成品回測回傳錯誤，Windows 啟動器沒有將詳細輸出送到終端。已改讀 Ren’Py 測試報告並核對通過標記。[第二輪](https://github.com/lunagreen705/IWT/actions/runs/52250483209)在相同遊戲程式通過 SDK 107 項與成品 57 項，兩種視窗及全螢幕往返符合預期。之後在 Linux 與 Windows 同樣發現第 08 頁取消覆寫後偶發停滯，測試現在等待儲存頁打開、確認返回，再把指標移到正文空白處。另在回退改選後等候自動存檔點，直接核對圖號欄的輸入內容。

Linux 最終回測通過 SDK 124 項（主流程 56、重啟 6、閱讀與控制 40、八鏡 10、靜音 12）和解壓版 62 項。Windows 不執行另需 FFmpeg 的靜音組。

[Windows 2025 最終自動驗收](https://github.com/lunagreen705/IWT/actions/runs/52251556519)使用相同遊戲與測試程式，通過 SDK 112 項（56 + 6 + 40 + 10）、兩種實際視窗尺寸、全螢幕往返及解壓版重啟共 62 項。開發包不隨倉庫發行，GitHub 僅保留程式、流程和交接。
