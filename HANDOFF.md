# 《我也想知道》開發交接

I Wonder, Too　／　寫了兩遍的我 · I Write Twice（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.8-study

- 更新日期：2026-12-28
- 本版變更：主選單並列雙標題，新增六格手動存檔、設定和四個獨立試演入口。04-B 接入六個音畫事件，扉頁可進入圖紙檢索與維拉留痕試段。修復關閉視窗的確認畫面與四次「好奇」的排字中斷。作者原稿未改。
- 測試結果：Ren’Py 8.6.2 Linux 離屏執行通過 Lint、五組流程、重啟讀檔與靜音聲道測試。PC 包完成完整性檢查，解壓後 Linux 版重跑流程與重啟共 57 項通過。開場 74 行、交接、視聽清單及兩組橫直版 Canvas 測試通過。
- 未完成：正式背景、運鏡、音樂與音效待 A 組交付，當前以暗底、透明窗紋和靜音試玩。Windows 已打包，未實機驗收。手機觸控及真人盲測未跑，15 分鐘仍為目標。正式第一章與初遇次序未定。
- 下一步：A 組按 04-B 事件核對分鏡、原創配樂與音效。B 組續做 B4 跨平台測試與試玩計時，優先驗證 Windows 重啟後讀檔、視窗縮放及疊圖操作。

## 雙組並行任務

| 團隊 | 狀態 | 當前任務 | 交付物 | 驗收條件 |
| --- | --- | --- | --- | --- |
| A 創意內容製作 | 進行中 | 接續[圖錄](art/README.md)、[介面設計](docs/interface.md)與[試玩分段](docs/play.md#15-分鐘試玩)，依 04-B 事件逐項審圖、排配樂與音效。 | `docs/art-direction.md`、`docs/music-direction.md`、`docs/sound-direction.md` 及[視聽清單](docs/assets.csv) | 區分完成、需修正與未製作。每場有畫面、音樂進退或留白、環境音及單次音效。拱窗初現透明，只響一次玻璃聲。 |
| B 遊戲開發與技術 | 進行中 | B4 桌面驗收。已完成 Linux 流程與獨立打包，接續驗證視窗比例、Windows 啟動及兩條試玩路線。 | [打包與回測](tools/test_engine.py)、[平台驗收紀錄](docs/development.md#08-桌面版驗收)及 `game/` 修正 | 退出重開可讀回原頁，圖號能重試，兩路都能疊圖。回退後口氣與綠線同步復原。分別記錄初讀、查圖和完成時間。 |

兩組可獨立推進。A 按[共用事件表](docs/engineering.md#開場共用事件表)更新創作規範和清單，B 以現有畫面和靜音回測，接入後才回填清單的引擎路徑。合併前逐項保留對方進度，每次更動都在同一筆提交更新本檔。[歷次交接](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md)

## 試玩交接

- **正常進度**　「新遊戲 → 04-B → 第一章扉頁 → 進入試玩」。手動存檔位置 `IWT-Archive-08`，與歷版分開。設定獨立於劇情，讀檔不會把字速和顯色方式改回去。
- **對照兩條路**　「獨立試演 → 檢索／圖紙對照」不寫進度。第一輪選「等一下」，重玩時選「先去機房」。兩次都能查到兩版圖紙，只有聽完維拉那句話的諾拉會在深夜說「再一分鐘就好」，框底也會留下綠線。`W-17` 為臨時圖號，不指定開場禁用字元。
- **交付範圍**　桌面 ZIP 另附，倉庫保留原始碼與建置工具。試段展示玩法，保留作者決定第一章的空間。配樂、環境和音效僅測觸發、讀檔與停止，正式混音仍需聽測。

後續文字校對保留[六種試句](docs/play.md#同一個選擇)與[舊翼知情表](docs/relationships.md#熄燈後的舊翼)。檢查維拉的口氣與洛朗在重讀時才聽得出的伏筆。

## 接手先讀

- **人物**　[六人檔案](docs/world-and-cast.md) · [人物關係](docs/relationships.md) · [諾拉](docs/protagonist.md) · [史坦因姊妹](docs/stein.md)。01 諾拉與 02 維拉同讀檔案檢索與系統編目科。03 米拉的學籍仍是提案。04 洛朗記得諾拉遺忘的往事。05 基甸與維拉另有私交。06 奧蕾莉亞無條件地愛諾拉，橙紫覆寫與對決等暗線仍是提案。
- **開場**　[04-B 原稿](writing/opening-04-b.txt) 含五段畫面、四行終端文字和 70 段獨白，合併連續提示後共 72 次閱讀。保留「快到連自己都來備忘」等原句，疑點交作者決定。[舊稿](writing/drafts/opening-05.md) 的朋友未指定為五人之一。
- **介面**　[六人試演](web/cast.html) 按 1～6 選主場，T 看轉折，R 重設。覆寫示例未列入劇本。[主場、留痕與情緒](docs/interface.md) 各自控制。〈頁邊〉獨立於主線。02 的綠線與 03 的紅框都能配第七句的琥珀字，七句全程不自動微震。[0.7 互動版](web/07.html) · [28 秒短片](art/stein.mp4) · [0.6 顯色](web/06.html) · [顯色短片](art/point-line-plane.mp4)。
- **素材**　[圖錄](art/README.md) 有姊妹各八格表情，程式索引 0～7 對應畫面 01～08。四版早期 Ren’Py 專案與歷史網頁分開保存。IWT-Expressions.pdf、IWT-Sprites.zip、IWT-0.5.zip 是舊附件。IWT-Writer.zip、IWT-Story.docx 未合併。整合前核對 game/story/ 與 local/ 同名副本，避免帶入私人稿或覆蓋 04-B。

## 驗收與交付

1. 先核對 [main](https://github.com/lunagreen705/IWT/tree/main)、最新提交與未合併 PR。見 [README](README.md)、[開發規則](AGENTS.md)、[製作說明](docs/development.md)。
2. 交付前跑 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`。提交後改用這批變更之前的提交作基準。檢查交接可另跑 `python3 tools/test_handoff.py`。推送後核對主分支、短碼和交接內容。
3. 開場修改後用 `python3 tools/build_opening.py` 重建[閱讀版](writing/opening.md)和[引擎稿](game/opening.rpy)，加 `--check` 校對。顯色句同步到 [cues.js](web/ink/cues.js)。
4. 修改素材執行 `python3 tools/check_assets.py`。可載入 `@napi-rs/canvas` 時，用 `node tools/test_cast.cjs` 和 `node tools/test_stein.cjs` 回測橫直版。
5. [桌面版驗收](docs/development.md#08-桌面版驗收)列出引擎、靜音聲道、截圖與打包指令。實機再核對第七句的主場與字色、退出確認、讀回和遮字。
