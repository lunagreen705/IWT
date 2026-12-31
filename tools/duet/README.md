# 0.12-DUO30｜孤島・廢墟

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

check.py 比對 A 組連讀資料、B03 條件、生成腳本與實際 game/。legacy/ 只保存舊編輯器測試所需的差異檔及生成器使用的初始狀態。舊十三章回歸測試在暫存副本執行。劇本變更後需重新評估 save_revision.txt 和遷移測試，不能直接沿用既有識別碼。

## Windows 驗收

在解壓的測試副本中放入 tests.rpy，設置獨立 RENPY_PATH_TO_SAVES。先用 0.11 版生成存檔，再啟動 0.12 的 duo_reopen；另用空白存檔目錄依序跑 duo_review、duo_reopen、duo_manual、duo_movies、duo_static、duo_interrupt。測試腳本不入發行包。
