# B 組第二階段工程優化（V6）

沿用 B45 八大類 48 項技術基線與 0.11-study 原型，不另造引擎。總監 2026-12-29 09:50 要求改進，且 08:58 指示新差分不提交。目標是作者能以 Word 寫稿、可復原地操作、灰盒排演、核准後安全接入正式遊戲。

| 順序 | 項目 | 狀態與可驗收要求 |
| --- | --- | --- |
| B48 | 工作區自動帶回及復原 | 0.27 已實作：未手按帶回可切換及匯出、12 份容量受限歷史、重載選擇復原、失敗保留前次資料；Node 與本機 Chromium 通過；[整庫 CI](https://github.com/lunagreen705/IWT/actions/runs/52429427751) 與 [22/22 瀏覽器回歸](https://github.com/lunagreen705/IWT/actions/runs/52429438235) 通過。 |
| B49 | Word 手稿匯入 | 0.28 已實作：離線 DOCX 正文、明確 V6 場次／角色／舞台備忘、人工採用、CRC／宏／DTD 拒絕；Node、真 Chromium DOCX 與原手稿回歸通過；[交接 CI](https://github.com/lunagreen705/IWT/actions/runs/52430443480) 與 [23/23 Chromium](https://github.com/lunagreen705/IWT/actions/runs/52430447687) 通過。 |
| B50 | 正式接入管線 | 已實作章節審閱 GUI／CLI，候選／基準／完整差異／正式來源／資產指紋、明確作者核准和隔離 Lint，不改正式 game/；本機安全測試及 [Windows／Linux 原生驗收](https://github.com/lunagreen705/IWT/actions/runs/52431048889) 通過。 |
| B51 | V6 四層 UI | 0.29：時間軸 0 ms 主場／單句顯色 cue，發言人／代碼／頭像獨立、主場同場延續、新場重置、長期留痕獨立；Node、真 Chromium 及隔離組裝通過；[交接 CI](https://github.com/lunagreen705/IWT/actions/runs/52433256250) 與 [24 項瀏覽器回歸](https://github.com/lunagreen705/IWT/actions/runs/52433267057) 通過；[Windows／Linux 雙平台原生存讀回退](https://github.com/lunagreen705/IWT/actions/runs/52433271623) 通過。 |
| B52 | 敘事連貫性 | 0.30：作者明確宣告知情／伏筆／旗標／結局、適用條件及必須成立條件，逐頁效果前後、進出場與全結局可達檢核；顯示最短可重現路線、未觸發、阻止／提醒；作者可指定唯一固定終點，自動檢查所有可達終點；失效錨點阻擋、譯本及場次改名一致。Node、真 Chromium、工作區及 B50 預檢回歸通過，[整庫 CI](https://github.com/lunagreen705/IWT/actions/runs/52433822478) 與 [Chromium](https://github.com/lunagreen705/IWT/actions/runs/52433836833) 通過；不自行推斷劇情。 |
| B53 | 私人差分技術驗收 | 新增倉庫外 PNG 清單、現行核准母圖指紋、透明底／CRC／尺寸／腳底／局部輪廓／重複雜湊、姿勢與頭像區隔及獨立 JSON 報告。無圖檔寫入、無網路、無採用／上傳，神韻須人工核對。合成技術回歸本機及[整庫真母圖 CI](https://github.com/lunagreen705/IWT/actions/runs/52434195256) 通過。 |
| B54 | 穩定場次／頁 ID、可攜進度與原生相容命名空間 | 0.31：不可重用的場次及頁面標識、手稿交換、跨改名／移頁的作者試讀 JSON checkpoint，重放精確選項與旗標留痕；若文本改寫須確認、缺失或狀態不同拒絕；原生存檔 ABI v4 只共用逐位元相同生成程式／素材，候選與正式用途隔離。Node、Chromium 與組裝回歸通過；遠端[整庫](https://github.com/lunagreen705/IWT/actions/runs/52434826515)／[瀏覽器](https://github.com/lunagreen705/IWT/actions/runs/52434841375) 通過；[Windows／Linux 原生相容存讀](https://github.com/lunagreen705/IWT/actions/runs/52434846725) 通過。 |
| B55 | 原生跨內容可攜進度 | 隔離 Ren’Py 選單匯出頁面及路線 JSON，作者以 CLI 核對新版重新建置 resume-only 排演。重放先前效果及持續 cue、抑制一次音效、回到核對頁；需明確確認改寫／移頁，禁止私人恢復排演打包。組裝、拒絕及指紋本機測試與[整庫 CI](https://github.com/lunagreen705/IWT/actions/runs/52435215895)／[Chromium](https://github.com/lunagreen705/IWT/actions/runs/52435228741) 通過；[Windows／Linux 原生匯出與改稿恢復](https://github.com/lunagreen705/IWT/actions/runs/52436731194) 通過。 |
| B56 | 長劇本路線驗證效能 | 建立場次／效果／選項索引，只處理影響狀態或作者檢核的頁，保留所有分支、見證、效果順序。18,000 頁、1,200 效果、120 可達狀態的同一合成案例，本機單次 309.9 → 79.9 ms（非跨裝置效能承諾）；路線、固定終點、checkpoint 及工作區回歸與[整庫 CI](https://github.com/lunagreen705/IWT/actions/runs/52435404441)／[Chromium](https://github.com/lunagreen705/IWT/actions/runs/52435495177) 通過。 |
| B57 | 原生特效減載 | 預算粒子種子，膠片 8Hz、異常 2Hz 按原本畫面刻度更新，雨雪維持 24Hz；同刻度重用純數字幾何，減動態靜態；逐樣本與舊幾何完全一致，本機與 [Windows／Linux 原生四特效](https://github.com/lunagreen705/IWT/actions/runs/52436731194) 通過；成品硬體效能待測。 |
| B58 | 通用編輯器方向 | 總監 10:53–10:56 確認成立另外獨立專案，功能吸收 IWT 與維納斯之夢，不嵌入或拼接兩套原編輯器；引擎無關、未來跨開發平台。獨立原型與盤點已交付總監；[私有通用編輯器倉庫](https://github.com/lunagreen705/Universal-Game-Editor) 已建立，IWT/Venus 不改。 |
| B59 | IWT 一鍵離線啟動與私人建置 | Windows cmd、Linux/macOS sh、Python 3.11+ 診斷與標準 SDK 選擇，瀏覽器編輯不需 Node／SDK；Studio 一鍵私人 QA 及 CLI 預檢＋建置＋Lint＋核對 ZIP，禁止倉庫內／覆寫／候選打包。本機 Linux wrapper、CLI 及技術假資料預檢回歸通過；首輪整庫及 Linux 原生通過；Windows wrapper 診斷已通過，暫存路徑同一性斷言失敗並修正，[修正後整庫](https://github.com/lunagreen705/IWT/actions/runs/52443714690) 及 [Windows／Linux 原生完整重驗](https://github.com/lunagreen705/IWT/actions/runs/52443717937) 通過。macOS 啟動器未做原生實機驗收。 |
| B60 | 敘事 VFX 技術完善 | [七種 VFX 與技術試看片](b-vfx.md)，新增紙塵、無色窗光、依取得留痕顯示的幾何回響；保留既有四模式。跨端幾何與強度、32 組留痕及原生存讀回退；正式劇本及美術不動。 |
| B61 | A05 差分實機 | 94 格、四景別、快速切換、灰階、重設與 PNG 原始素材真 Chromium 驗收通過（[29/29](https://github.com/lunagreen705/IWT/actions/runs/52480744754)）；[接入記錄](b-character-integration.md)。 |
| B62 | 正式原型角色接入 | 五人 21 身體／六人共 24 頭像；45 個來源檔精確映射，埃斯特只用頭像，舊未對應表情用本組母圖並明示、A01/A02 不混搭；原生試看及既有白天試段，[雙平台 SDK 與私人建包](https://github.com/lunagreen705/IWT/actions/runs/52479456194) 通過。 |
| B63 | 兩人專屬程序化 VFX | [四個額外模式](b-vfx.md)：埃斯特無色觀測／雙向影響、奧蕾莉亞橙色連結／紫色收束；本機 1824 組跨端及兩組實際瀏覽器通過，[Windows/Linux 原生十一效果](https://github.com/lunagreen705/IWT/actions/runs/52479456194) 與 [Chromium](https://github.com/lunagreen705/IWT/actions/runs/52480744754) 全通過。 |

所有測試與備份在隔離工作區或私有 GitHub，B62 按本次總監指示只接 A03/A04 同組正式原型；其他新差分不擅自加入，不公開發行或更改原作。每次提交同步更新 HANDOFF 並保留另一組成果。

## 第二階段交付邊界

B48～B59 的可獨立工程目標已驗收；B60–B63 追加 VFX、差分及同組角色正式原型技術已驗收；正式遊戲仍停在 0.11-study。V6 正篇場次、角色差分與聲音核准、04-B 待核對文字、作者簽認正式接入、真人初讀／重玩與正式打包尚待總監及 A 組。機器驗收不等於正式發行核准。
