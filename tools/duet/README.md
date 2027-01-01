# 0.12-DUO30｜孤島・廢墟

十三章劇本已棄用。建置從兩部連讀稿取得正文，沿用已發行的 18 個存檔旗標。驗證工具另讀舊稿比對旗標順序。

遊戲來源在根目錄 game/。新遊戲從 04-B 進入第 1～30 章。遊戲包使用 0.11-DUO30 正式發行版原有的存檔目錄及指令識別。請保留前版 ZIP，避免以空白編譯取代相容性建置。

## 驗證與建置

在倉庫根目錄執行下列命令。SDK 指向 Ren’Py 8.6.2，PREVIOUS 指向 [0.11 正式 ZIP](https://github.com/lunagreen705/IWT/releases/download/v0.11-DUO30/IWT-0.11-DUO30-pc.zip)，使用全新輸出目錄。需要 Python 3.11+、Node、FFmpeg 與 ffprobe。

```sh
python3 tools/verify.py
python3 tools/verify.py --base HEAD
python3 tools/duet/rebuild.py game/duet ../DUO "$PREVIOUS"
"$SDK/renpy.sh" "$PWD/../DUO" lint --error-code
"$SDK/renpy.sh" "$SDK/launcher" distribute "$PWD/../DUO" --package pc --no-update --destination "$PWD/../dist"
python3 tools/duet/check.py ../DUO ../dist/IWT-0.12-DUO30-pc.zip
```

`check.py` 會核對事件、過場與 B03 素材清單，並逐一檢查主線及指定打包目錄中的 314 個媒體路徑。多出或缺少檔案時會列出差異。清單以外的 14 張 `game/art/backdrops/` 背景保留作接入來源，不隨 DUO30 打包。

check.py 比對 A 組連讀資料、B03 條件、生成腳本與實際 game/。legacy/ 只保存舊編輯器測試所需的差異檔及生成器使用的初始狀態。舊十三章回歸測試在暫存副本執行。劇本變更後需重新評估 save_revision.txt 和遷移測試，不能直接沿用既有識別碼。

## Windows 驗收

在解壓的測試副本中放入 tests.rpy，設置獨立 RENPY_PATH_TO_SAVES。先用 0.11 版生成存檔，再啟動 0.12 的 duo_reopen；另用空白存檔目錄依序跑 duo_review、duo_reopen、duo_manual、duo_movies、duo_static、duo_interrupt。測試腳本不入發行包。

## DUO30 離線製作中心

Windows 執行 `IWT-Start.cmd --open duo_offline`，Linux/macOS 執行 `sh IWT-Start.sh --open duo_offline`。GUI 提供靜態檢查、隔離 Lint、私人試玩與繼續私人試玩。缺 Tkinter 時可直接使用終端機：

- `python tools/duet/offline.py check`：比對劇本、條件、60 首章詩及 314 份媒體，不需 SDK。
- `python tools/duet/offline.py stage --output ../IWT-DUO30-preview`：只建立獨立工作副本。
- `python tools/duet/offline.py lint --output ../IWT-DUO30-lint --sdk /path/to/renpy-8.6.2-sdk`：隔離檢查。
- `python tools/duet/offline.py play --output ../IWT-DUO30-play --sdk /path/to/renpy-8.6.2-sdk`：Lint 後試玩。
- `python tools/duet/offline.py resume --output ../IWT-DUO30-play --sdk /path/to/renpy-8.6.2-sdk`：選先前完成 Lint 的原輸出；核對本版來源、原編譯語句與識別後，開啟同一私人遊戲並從原存檔讀取。
- `python tools/duet/offline.py build --output ../IWT-DUO30-private --sdk /path/to/renpy-8.6.2-sdk --baseline /path/to/IWT-0.11-DUO30-pc.zip`：使用已驗證的原發行包重建私人 PC ZIP；另需本機 FFmpeg/ffprobe。不是發行，尚須跨版存讀、真人及目標平台驗收。

新建輸出必須在倉庫外、父資料夾存在且目標不存在；續讀只選既有、含 `preview.json` 的同版輸出。來源或已編譯語句不符時停止，保留原存檔；不嘗試遷移私人舊檔。若前次中斷留有 `preview.lock`，先確認沒有私人遊戲在執行，再由使用者處理該鎖檔。私人存檔固定在該輸出的 `preview-saves/`；不碰正式遊戲或正式存檔。報告在 `offline.log`，失敗也保留。舊十三章工作台及套用映射只可在獨立歷史副本使用。
