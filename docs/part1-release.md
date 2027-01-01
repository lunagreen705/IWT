# 第一部正式發行前檢查｜私人候選／不發布

> **十三章歷史副本**　請在獨立副本執行本頁步驟。三十章主線請參閱 [DUO30 操作手冊](../tools/duet/README.md)。

《我也想知道》第一部 Narrow Islands 的 Windows x64 私人候選製作，沿用原 [第一部離線原生驗收](part1-offline.md) 與既有 Ren’Py PC 跨平台包政策。**目前的 0.11-study 試玩包及原型維持原狀。** 此工具不修改作者正文、素材核准狀態、主選單或原型版本，不上傳，不建立公開 Release，不以 A 組候選充作成品。新輸出一律在完整倉庫外、使用尚不存在的資料夾。

## 本機離線操作

先完成 Python 3.11+、完整 IWT 倉庫、合法 Ren’Py 8.6.2 SDK；如要精確固定工具鏈，先從官方下載 CI 使用的 `renpy-8.6.2-sdk.tar.bz2`，核對 SHA-256：

`7a687929dc1db3672c92f2f2d950629ea0651dd72677d2e2fd1b59bfdbec7406`

工具不自行下載。固定 SDK 壓縮檔方案需要帶 `tarfile.data_filter` 的近期 Python 3.11+，由工具在新暫存資料夾解出同一檔案再用；如 SDK 已解壓，也可做私人建置，但缺少固定原始工具鏈見證，不會被標為所有發行門檻通過。

~~~powershell
# 現況：不用 SDK、網路或模型；列缺件及人工審核範圍。
python tools/part1_release.py inspect --output "D:\IWT-驗收\發布盤點01"

# Windows x64：私人候選正式驗收流程，從已取得的固定 SDK 壓縮檔。
python tools/part1_release.py build --sdk-archive "D:\sdk\renpy-8.6.2-sdk.tar.bz2" --output "D:\IWT-驗收\私人候選01"

# 或用已安裝 SDK，仍須原生與解壓驗收；沒有固定工具鏈證據。
python tools/part1_release.py build --sdk "D:\renpy-8.6.2-sdk" --output "D:\IWT-驗收\私人候選02"
~~~

成功的私人 ZIP 位於新輸出資料夾的 `native-qa` 內，並保存原生驗收 JSON、每步紀錄及供總監視審的 UI/UX/W-17 截圖，不改成「正式發行」包名。包的 SHA-256、大小、Windows AMD64 runtime 與原生報告／各路線紀錄的 SHA 列在外部 `IWT-Part1-release-readiness.json`，不塞入玩家包。原資料夾要保留，供總監審核此**確切**封包。

完成初次合格私人建置後，總監用輸出 `IWT-Part1-review-template.json` 的副本逐項記錄親自確認的審核人與證據。預設全項 false，不可填虛構審核。若某條支援的演出 cue 本來就應暗底或靜音，必須在 `intentional_cue_exceptions` 中逐筆以報告的 cue ID 填 `{"approved":true,"reviewer":"實際審核人","evidence":"實際確認的理由及來源"}`；不能以一句通過蓋過整章。每次修改正文、效果、核准圖音、相關設定或工具，來源摘要改變後舊人工審核會失效。不得將候選的素材對照表當成已審發行依據。

~~~powershell
# 同一 ZIP 做人工審核後，重新檢查；不再執行舊媒體或上傳。
python tools/part1_release.py inspect --native-report "D:\IWT-驗收\私人候選01\native-qa\IWT-第一部驗收.json" --prior-readiness "D:\IWT-驗收\私人候選01\IWT-Part1-release-readiness.json" --review "D:\IWT-驗收\總監已審.json" --output "D:\IWT-驗收\發布複核02" --require-ready
~~~

`--prior-readiness` 只能取回同一份來源、ZIP、原生紀錄、使用固定 SDK 壓縮檔的先前本機見證。JSON／日誌為同一受信任工作樹中的本機證據，不是第三方數位簽章，不代表獨立審查。正常 `inspect` 的完成結束碼 0 代表盤點已完成，不表示正式可發行；加 `--require-ready` 時只要任何門檻未通過便回傳 2；輸入／建置／驗收文件不合回傳 1。即使 `all_recorded_gates_passed: true`，`formal_release_approved`、`published` 永為 false，留給總監與發行流程另行處理。

## 正式門檻

| 門檻 | 可核對的證據 |
| --- | --- |
| 原稿及核准檔案不變 | 原離線工具 `build_part1.py --check`、512 組靜態結構路線回歸、素材 catalog、字型、隔離副本與原稿雜湊；不使用未回寫的作者修訂。 |
| Windows x64 正式原生 | 原生 SDK 的 Lint、兩組完整 A/B、第一部獨立存讀及跨程序讀回；還需實際 DOS 0.10 序章／文字 VFX、十一種 VFX（十種正篇、雪獨立試演）、三位角色反向印記、前置回想證據、末章互斥分支、跨程序復原及場景、低動態、回退、復原截圖、初次快轉、半身構圖、大字、背景、W-17 兩路及 UI 選項截圖；實際原生日誌須有通過記錄，報告需是本版 Windows，而非 Linux 或合成 SDK。 |
| ZIP 真實可用 | PC ZIP 與原生報告大小／SHA 相同、白名單／權利檔案／無原稿測試及候選資料、每個核准媒體 SHA 核對；解壓版再走 Lint、A/B、存讀與跨程序讀回、完整 VFX 與反向印記獨立門檻；包內 Window x86-64 runtime PE 的 machine 必須為 AMD64。現有 Ren’Py 產包時間戳可能不同，不承諾重建 ZIP 位元全同，以固定輸入、工具鍊、測試及包 SHA 為可重現紀錄。 |
| 精確視聽與權利 | 讀取實際已安裝的 v2 素材見證映射及核准登錄，不把備忘、靜音回退或候選素材列為正式接入。每條未綁可用 cue 要核准檔或明確人工例外；角色差分、鏡頭、VFX、無法由綁定判斷的演出仍要求 A 組與總監全幕人工確認。 |
| W-17 | [總監決議](part1-director-decisions.json) 的舊圖多窗格設定，僅算敘事決議；兩張核准的 W-17 圖紙還要真的入引擎包，且總監在正篇實際核對成對圖稿／連戲。 |
| 真人＋正式發行核定 | 完整正文分支、A 全幕、第三方及創作素材權利、W-17 視覺、Windows x64 真人試讀、總監此確切封包核定，六項逐項記錄。 |

自動回歸：`python tools/test_part1_release.py`。合成測試覆蓋決議範圍、缺核准／缺圖、舊包／舊來源拒絕、cue 例外、原生與解壓驗收必需步驟、AMD64 PE 標記、固定 SDK 證據不可跨包沿用及即使門檻全過不得自動發布。合成測試**不是** Windows 原生驗收；實測須用上面離線建置流程。實際已核准素材、正式圖稿與演出不由此工具製作。

