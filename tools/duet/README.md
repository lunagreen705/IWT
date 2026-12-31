# 兩部連讀 0.11-DUO30

正式版請下載 [IWT-0.11-DUO30-pc.zip](https://github.com/lunagreen705/IWT/releases/download/v0.11-DUO30/IWT-0.11-DUO30-pc.zip)，見[發行說明](../../release/DUO30.md)。以下是原排演建置紀錄。rebuild.py 鎖定更早的 ZIP，禁止以新版替換其雜湊。維護此次存檔相容性時，請使用 53024348650 封包及其存檔目錄。

基準為 main 601e717 與 B03 96ac504。從包含 B03 的工作區根目錄操作。所有輸出使用全新倉庫外目錄。這是總監內部排演，未變更正式遊戲白名單或十三章資料。

## 從新工作區開始

只核對劇本、條件與 B03 引用檔時，在根目錄執行 `python3 tools/duet/check.py`，不需要 SDK、遊戲 ZIP 或影片快取。整倉另跑 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`。測試輸出請留在倉庫外。

## 生成與驗證

需要 Python 3.10 以上、NumPy、Pillow、Noto CJK、FFmpeg（drawtext、libx264、libvpx、libvorbis）、ffprobe 及 Ren’Py 8.6.2。下例的 SDK 為 Ren’Py SDK 根目錄。

```sh
python3 art/b03/build.py --out ../media
python3 art/b03/cuts.py ../media
OPENBLAS_NUM_THREADS=1 python3 tools/duet/media.py ../media
python3 tools/duet/check.py
python3 tools/duet/rebuild.py ../media ../DUO ../DUO-delivery/IWT-0.11-DUO30-pc.zip
"$SDK/renpy.sh" "$PWD/../DUO" lint --error-code
"$SDK/renpy.sh" "$SDK/launcher" distribute "$PWD/../DUO" --package pc --no-update --destination "$PWD/../dist"
python3 tools/duet/check.py ../DUO ../dist/IWT-0.11-DUO30-pc.zip
```

另解壓到新目錄，僅在測試副本的 game 資料夾放入 [tests.rpy](tests.rpy)，命名為 duo_tests.rpy。測試使用專屬 RENPY_PATH_TO_SAVES，避免動到試玩者的快存。先執行 `./IWT.sh . test duo_review --nopersist --report-detailed`，再用相同位置另啟程序執行 `./IWT.sh . test duo_reopen --nopersist --report-detailed`。在手動槽 1 為空的測試副本另測 duo_manual。再執行 duo_movies、duo_static、duo_interrupt，檢查三場試剪的完整播放、減少動態與中斷。動態截圖按時間取樣，每輪使用新副本，避免同名截圖觸發逐像素回歸比對。

## 同版重建與舊存檔

重建已交付的 0.11-DUO30 時，將 ZIP 參數指向原交付包。rebuild.py 會核對完整 ZIP 的 SHA-256 及劇本修訂識別，並在首次啟動 Ren’Py 前放置 28 份 old-game 基準。請保留原包，不要改用後續重新壓縮的 ZIP。old-game 只供編譯，發行包不需包含它。

直接使用 build.py 在空目錄重新編譯，即使原文與修訂識別相同，Ren’Py 也可能重新分配語句識別碼。實測第 16 章選項快存會退回章初詩。沒有基準時只可做獨立測試，另設 RENPY_PATH_TO_SAVES，勿覆蓋試玩者的存檔。真正改稿後需另訂版本與遷移測試。

若無舊包，可於完成上述媒體生成後用以下命令建立全新排演。這個測試目錄沒有舊語句識別碼，啟動及測試時都要沿用獨立存檔位置。

```sh
export RENPY_PATH_TO_SAVES="$(mktemp -d)"
python3 tools/duet/build.py ../media ../DUO-new
python3 tools/duet/timing.py ../DUO-new
"$SDK/renpy.sh" "$PWD/../DUO-new" lint --error-code
"$SDK/renpy.sh" "$PWD/../DUO-new"
```

## 影片封裝檢查

第 28、29 章在部分 FFmpeg 版本轉為 WebM 後，Vorbis 音訊封包可能共用毫秒時間戳。rebuild.py 會自動執行 [時間戳檢查](timing.py)。使用 build.py 時請在打包前另執行上列 timing.py。工具只處理倉庫外排演目錄的三段試剪，不修改 B03、輸入媒體與原交付 ZIP。

相鄰音訊封包時間戳重複時，以串流複製方式修正。每個封包最多調整 2 毫秒。若超出上限、影像時間有變或任何封包的內容雜湊不同，工具會停止並保留該檔案。完成封裝後，用 check.py 同時核對音訊及影像時間戳嚴格遞增。

## 編譯契約

- 台詞和條件取自 A 組 IWT-A_Reading-01-30.html 內嵌的 events、options 和 chap。B03 以相同事件序號和 SHA-256 鎖定。每次更新均需重查序章、W-17、反向留痕、瞬時顯色、分支及鏡頭位置。不得只換雜湊。
- 兩部各 15 章。duo_tags 保留實際選項鍵，首部另同步 18 個歷史旗標。第 6 章有鍵 4 和 5，第 16 章有 A16、B16、C16。通過 Ren’Py 原生 menu 與儲存區變數回退。第二部從第一部實際選擇繼承，不填入預設選項。
- 章詩以 B03 的 render_b.py 產生 720 方形、每秒 12 幀的 WebM。8.8 秒後停留於靜態定格，玩家可提前翻頁。減少動態模式用 PNG 及逐鏡翻頁，無影片混音。無旁白段落只採用一種輸出，避免雙播。第 29 章唯一一句台詞在影片或靜態鏡頭呈現。
- 檔案保留在獨立 game/duet。音效走 sound，影片音軌走 movie。存檔版本依腳本、介面、B03 契約與生成器計算。不可直接載入舊排演或十三章存檔。
- 僅限排演。未把個別角色的近景、A11 或新試剪列為正式核准。Windows、實際音量與真人逐場通讀仍需另驗。
