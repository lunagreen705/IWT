# 字型保存說明

原檔 Noto Sans Mono CJK TC Regular，© 2014–2021 Adobe。授權與原始套件聲明收在 [Noto-OFL.txt](../../game/fonts/Noto-OFL.txt)。

GitHub 連線的單次傳輸上限為 16 MiB。原始 OTF 經傳輸編碼後超出上限，故將原有的 16,392,196 位元組原樣分存為 part0 和 part1。依序拼接即可還原。原始 SHA-256 為 `b0447098f8d73b91235083f3d8ff5f7c79e9ad0f98020d8eb391514318ba5b9b`。

現行 game/fonts 附有 IWT Mono TC 開發子集。四個歷史專案的子集仍在固定 Git 快照。子集的名稱表已調整，沿用 SIL Open Font License 1.1。來源為上述完整字型。

- 預設即可使用開發子集。它涵蓋本版台詞、介面以及基本漢字區。
- 若需完整字型，在根目錄執行 `python3 tools/fonts.py --restore`。此步驟只使用 Python 標準函式庫，驗證後將完整字型寫入現行 game/fonts。舊版需在其歷史快照中另行還原。還原後 Git 會列出現行字型變更，屬預期行為。
- 如需從完整字型重新製作子集，可安裝 fontTools 後執行 `python3 tools/fonts.py --subset`。不同版本可能產生不同位元組。提交前再執行 `python3 tools/verify.py`。
