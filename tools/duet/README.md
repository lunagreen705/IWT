# 0.12-DUO30｜孤島・廢墟

十三章劇本已棄用。建置從兩部連讀稿取得正文，沿用已發行的 18 個存檔旗標。驗證工具另讀舊稿比對旗標順序。

遊戲來源在根目錄 game/。新遊戲從 04-B 進入第 1～30 章。遊戲包使用 0.11-DUO30 正式發行版原有的存檔目錄及指令識別。請保留前版 ZIP，避免以空白編譯取代相容性建置。

## 驗證與建置

在倉庫根目錄執行下列命令。SDK 指向 Ren’Py 8.6.2，PREVIOUS 指向 [0.12.1 正式 ZIP](https://github.com/lunagreen705/IWT/releases/download/v0.12.1-DUO30/IWT-0.12.1-DUO30-pc.zip)，使用全新輸出目錄。需要 Python 3.11+、Node、FFmpeg 與 ffprobe。

```sh
python3 tools/verify.py
python3 tools/verify.py --base HEAD
python3 tools/duet/rebuild.py game/duet ../DUO "$PREVIOUS"
"$SDK/renpy.sh" "$PWD/../DUO" lint --error-code
"$SDK/renpy.sh" "$SDK/launcher" distribute "$PWD/../DUO" --package pc --no-update --destination "$PWD/../dist"
python3 tools/duet/check.py ../DUO ../dist/IWT-0.12-DUO30-pc.zip
```

`check.py` 會核對事件、過場與 B03 素材清單，並逐一檢查主線及指定打包目錄中的 421 個媒體路徑（314 個原有路徑、85 個演出檔及 22 首循環配樂）。多出或缺少檔案時會列出差異。清單以外的 14 張 `game/art/backdrops/` 背景保留作接入來源，不隨 DUO30 打包。

check.py 比對 A 組連讀資料、B03 條件、生成腳本與實際 game/。legacy/ 只保存舊編輯器測試所需的差異檔及生成器使用的初始狀態。舊十三章回歸測試在暫存副本執行。劇本變更後需重新評估 save_revision.txt 和遷移測試，不能直接沿用既有識別碼。

## Windows 驗收

在解壓的測試副本中放入 tests.rpy，設置獨立 RENPY_PATH_TO_SAVES。先用 0.12.1 版生成存檔，再啟動 0.12 的 duo_reopen；另用空白存檔目錄依序跑 duo_review、duo_reopen、duo_manual、duo_movies、duo_static、duo_interrupt。測試腳本不入發行包。

## DUO30 離線製作中心

Windows 執行 `IWT-Start.cmd --open duo_offline`，Linux/macOS 執行 `sh IWT-Start.sh --open duo_offline`。GUI 提供靜態檢查、隔離 Lint、私人試玩與繼續私人試玩。缺 Tkinter 時可直接使用終端機：

- `python tools/duet/offline.py check`：比對劇本、條件、60 首章詩及 399 份媒體，不需 SDK。
- `python tools/duet/offline.py stage --output ../IWT-DUO30-preview`：只建立獨立工作副本。
- `python tools/duet/offline.py lint --output ../IWT-DUO30-lint --sdk /path/to/renpy-8.6.2-sdk`：隔離檢查。
- `python tools/duet/offline.py play --output ../IWT-DUO30-play --sdk /path/to/renpy-8.6.2-sdk`：Lint 後試玩。
- `python tools/duet/offline.py resume --output ../IWT-DUO30-play --sdk /path/to/renpy-8.6.2-sdk`：選先前完成 Lint 的原輸出；核對本版來源、原編譯語句與識別後，開啟同一私人遊戲並從原存檔讀取。
- `python tools/duet/offline.py build --output ../IWT-DUO30-private --sdk /path/to/renpy-8.6.2-sdk --baseline /path/to/IWT-0.12.1-DUO30-pc.zip`：使用已驗證的原發行包重建私人 PC ZIP；另需本機 FFmpeg/ffprobe。不是發行，尚須跨版存讀、真人及目標平台驗收。

新建輸出必須在倉庫外、父資料夾存在且目標不存在；續讀只選既有、含 `preview.json` 的同版輸出。來源或已編譯語句不符時停止，保留原存檔；不嘗試遷移私人舊檔。若前次中斷留有 `preview.lock`，先確認沒有私人遊戲在執行，再由使用者處理該鎖檔。私人存檔固定在該輸出的 `preview-saves/`；不碰正式遊戲或正式存檔。報告在 `offline.log`，失敗也保留。舊十三章工作台及套用映射只可在獨立歷史副本使用。

## 內部驗收用音畫索引

以 [staging.json](staging.json) 維護新增演出，事件從 0 起算，區間含首尾。審核與權利狀態仍以 [素材表](../../docs/assets.csv) 為準。原始來源、母帶與審稿圖留在各批次目錄。私人試玩與重建使用同一份清單，未完成待審檔的公開發行核可。

- `paths` 對應原件與遊戲相對路徑。新增檔集中在 `game/duet/stage/`，依 room、actor、prop、cg、faces/角色、sound 歸類。已有的 5 個路徑直接共用。修改原件後須同步更新此處的遊戲副本，check.py 逐檔比對。
- `shots` 每列為開始、結束、類別、原圖、敘事理由。背景保留角色，特寫取代角色，獨立人物圖只替換前景。依目前事件還原，不寫存檔。埃斯特只在學姊視角出現半身。
- `faces` 每列為開始、結束、角色、同版底圖、差分、替換區域、理由。僅在既有站位的基礎表情套用。A04 的看錶、準備合錶、測壓與收筆由 reader.rpy 的 iwt_duo_pose 優先處理。未選的差分留作替換素材。
- `sounds` 每列為事件或操作、聲道、檔案、觸發動作。環境細節使用 iwt_amb 混音器，其餘使用 sfx。119 疊加管道悶響，164 為第二次掉落，168 為接住。1098 與 1111 在各自分支完成圖紙定位後才響。確認音用在志願輸入，返回音用在重置圖紙。
- 保留 terminal、gallery 待修，dorm 的雙人房與埃斯特單人房不符。B03 的 thread、books 與 b30_shear 仍作備選。既有 [B03 事件](../../art/b03/cues.json) 與[聲音來源](../../art/b03/sources.csv)維持原順序。

從倉庫根目錄執行 `python tools/duet/build.py --refresh-stage` 可重新整理索引所列遊戲副本和生成腳本。先確認原件與本機修改已保存，再執行 `python tools/duet/check.py`。

## OST 01 聲音整合候選

已整合至 0.12.2-DUO30，保留原存檔版號。C 組使用上方重建流程，依 [事件對照表](ost_cues.csv) 驗收。音樂源於 Sound 生成的 22 首器樂，每段 48 秒，首尾 3 秒等功率疊接後為 45 秒。遊戲讀取 game/duet/ost/01.ogg 至 22.ogg。MP3 僅供試聽。

- score.rpy 管理配樂與環境區間，reader.rpy 在互動時依 duo_event 復原。音樂雙軌共用配樂滑桿，環境雙軌共用環境滑桿，主音效、細節、介面和過場共用音效滑桿。存讀檔還原曲目，不保證同一個取樣位置。
- 04-B 隨刪除次數削弱整體配樂。第 24 句抽掉音樂，54 關機，55 走廊，119 氣送筒，164 至 181 碰撞留白，182 黃銅尺，188 看清臉，312 邀茶。170、182、312 借用庫內金屬、黃銅與杯聲。重要事件的壓低維持到下一句。
- 01 我也想知道、02 標準答案、03 星期一的學院、04 鎖門前九分鐘、05 舊翼的呼吸、06 違禁紅茶、07 雨落玻璃、08 沒有人經過的走廊。
- 09 埃斯特、10 奧蕾莉亞、11 維拉、12 米拉、13 洛朗、14 基甸。
- 15 多出來的窗戶、16 無法證明的事情、17 皮膚的國境、18 沉默的重量、19 孤島、20 廢墟、21 如果那天晚一點、22 餘燼之光。

測試副本加入 tests.rpy 後執行 Ren’Py test duo_score_map duo_score_route duo_audio_contract --nopersist。另須實機慢讀，特別聽每曲第 42 至 46 秒、快速切換、三段過場與回選單的音量。
