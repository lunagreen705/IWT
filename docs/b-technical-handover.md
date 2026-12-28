# B 組技術交付與正式接入關卡

IWT《我也想知道》（I Wonder, Too）｜正式原型 0.11-study｜離線 IWT Studio 0.26

## 技術交付範圍

八類各六項，共 48 項；[驗收矩陣](b-acceptance-matrix.md) 逐項列可執行證據和剩餘正式驗收，不把候選美術、假想資料或隔離排演當成正式作品。B18–B44 的增量保持 B17 原本的 `game/`、`art/`、`writing/`、`web/` 四棵 Git 目錄逐棵 tree SHA 一致；原作、美術來源與正式原型未被此批技術提交替換。

| 類別 | 技術交付 |
| --- | --- |
| Editor | 七個工具共用離線工作區；手稿、構圖、角色、素材、時間軸、分支、譯表。 |
| Core | 有限狀態驗證、Ren’Py 獨立排演、條件、變數、存讀和回退。 |
| Direction | 運鏡、站位、遮罩、動畫、光色、雨雪膠片與可選低負載。 |
| Gameplay | 留痕／彩窗、語氣、DOS、證物檢索、時段；依作者條件進入，不強迫循環。 |
| UI/UX | 閱讀與暫停選單、對話、六格存檔、歷史、設定、回顧、朗讀、鍵盤。 |
| Audio | 配樂、環境、事件、細節四聲道，混音、淡化、時間軸及條件。 |
| Tools | 素材、劇本、路線、差分檢測、除錯及本地化；預檢拒絕缺件和未核准打包。 |
| QA/Release | 自動與視覺測試、真圖效能、跨平台 SDK、私人驗收包、雜湊與交接。 |

## 本機使用

1. 下載完整倉庫，解壓後開啟 `editor/workspace.html`；編輯器不需登入、伺服器或 AI。細節見 [使用手冊](../editor/README.md)。
2. 輸入作者手稿、設定場景角色、安排 cue、選擇分支條件；匯出共用劇情 JSON，不覆寫正式原稿。
3. 本機安裝 Python、Node.js、Ren’Py SDK 8.6.2，於倉庫根目錄執行 `python tools/studio.py`，或 `python tools/rehearsal_workflow.py --help`。選劇情 JSON、SDK 及尚不存在的新排演資料夾，預檢、建置、Lint 後試玩。
4. 作者確認後，用核准素材建立私人驗收包。候選或私審素材禁止打包，路線或素材雜湊不合格就停止。
5. 另一個作品未來可沿用共用工具和資料規格，IWT 專屬留痕、DOS、彩窗等留在專案適配層；這次並未修改另一個遊戲。

## 最新實測

B44 commit `1f041c8b7f0f576695efc641f33ac6f8deda3c86`：[交接 CI](https://github.com/lunagreen705/IWT/actions/runs/52405735605) 通過；[Windows／Linux 原生完整 QA](https://github.com/lunagreen705/IWT/actions/runs/52405739244) 兩平台成功（正式原型 SDK、解壓 QA、隔離原生演出與私人排演包）；[Chromium 21/21](https://github.com/lunagreen705/IWT/actions/runs/52405745648)，21 組全過，32.91 秒。B44 原生效能優先模式新增 10 項雙平台斷言，保持作者 cue／旗標／留痕／存讀與原畫面目標不變；瀏覽器實際像素與匯出一致性通過。驗收成果：[Windows 私人驗收包](https://github.com/lunagreen705/IWT/actions/runs/52405739244/artifacts/18096757003)、[Linux 私人驗收包](https://github.com/lunagreen705/IWT/actions/runs/52405739244/artifacts/18096457076)、[瀏覽器報告](https://github.com/lunagreen705/IWT/actions/runs/52405745648/artifacts/18097765903)（七日保留）。

| 真實六人＋原教室＋原卡 | 實際畫面 | 活躍 | 減動態 | 效能優先 | P95 活躍→效能 |
| --- | --- | ---: | ---: | ---: | ---: |
| Linux Mesa llvmpipe | 1280×720 | 15.32 | 17.80 | 25.42 | 69.43→43.08 ms |
| Windows ANGLE Microsoft Basic Render Driver | 922×519 | 5.74 | 7.39 | 12.95 | 387.86→234.96 ms |
| 本機 Mesa llvmpipe | 922×519 | 35.76 | 50.11 | 61.19 | 68.04→23.98 ms |

數字為同一環境約 2 秒觀測的 render callbacks/s，非畫面 FPS，不代表所有玩家硬體；仍需真正的硬體／正式場次實測。

## 正式作品仍需三關

- **A 素材交件**：[正式接入交件單](asset-adoption-checklist.md)。60 筆清單，38 在現有用途完成、19 未製作、2 需修、1 待審；僅 10 筆屬引擎。六人定稿基礎立繪仍是未接入造型來源，不能將舊維拉／米拉圖集與新母圖混用。優先完成 04-B 聲音與正式 W-17 雙圖、背景修正、正式場次差分與 CG。
- **總監／原作**：定稿正式 04-B／第一章劇本、人物位置、色彩、分支、音畫與素材權利。A 交件後，B 依作者批准接入正式遊戲，做全部路線回歸。現有原型及隔離排演不是第一章成品。
- **實機與發行**：玩家真實硬體檢查長文、字型、中文輸入、音量、存檔及無障礙；正式作品經總監驗收才公開發行。私人 GitHub artifacts 會過期，請按上面方式重建，不會自行發布。

B 組等待正式交件或總監決策後進入接入階段，不憑空新增原作、A 組未審素材或重複造工具。