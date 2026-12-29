# 第一部劇本工作台｜不需 AI 的作者修訂流程

這是第一部完整的獨立文字工作台。作者有劇本編輯與最終審閱權；B 組只提供工具，不自動改寫正文或決定正式美術。

## 直接開啟

1. 完整下載 IWT 倉庫，雙擊 [第一部劇本工作台](../editor/part1-author.html)；Windows 建議 Edge 或 Chrome。請不要在 GitHub 網頁原始碼或聊天附件預覽畫面編輯。
2. 左側選章節，中間直接改文字，右側試讀。選項 A、B 的題目、回應均可編輯。演出備忘、旗標、原 Word 附錄為唯讀保護；勾「顯示演出備忘」可核對它們。
3. 正文可新增及刪除段落。必要時改段落類型；對話需已知角色名、空格、全形引號。
4. 「儲存可編輯版本」下載包含全文及工具的 HTML。之後可直接雙擊續寫。即使尚有空白段落也可保存草稿；瀏覽器的本機暫存並非永久備份。改用其他電腦時，帶著下載的 HTML。
5. 「更多 → 檢查修訂稿」顯示是否維持第一部章節、視角、演出錨點和 18 個旗標。通過後「匯出給製作組（JSON）」；也可以從工作台重新開啟 JSON。另可匯出純文字閱讀版，但 TXT 不作為程式化重新建置來源。

完全離線，不需伺服器、帳號或 AI；不自動寫回正式倉庫。右側只呈現修訂文字及 A/B 原反應，不執行音畫或旗標，不是原生遊戲。

## 由作者修訂稿建立私人試讀

技術端或本機工具可用以下指令，把下載的 HTML／JSON **驗證後** 輸出至倉庫外的全新目錄：

```powershell
py -3 tools/part1_author.py revision "C:\Users\User\Downloads\IWT-NarrowIslands-製作稿.json" --output "C:\IWT-Revisions\NarrowIslands-01"
```

輸出是獨立修訂包，不是完整可執行遊戲：

- `writing/part1-source.json`：作者修訂原文，固定章節順序、視角、來源與附錄。
- `game/part1_reading.rpy`：由同一現行 B 組生成器產出，保留旗標及原稿演出指令保護。
- `docs/part1-cues.tsv`：更新為修訂後段落順序的演出清單。
- `revision-manifest.json`：完整來源及生成檔 SHA-256、修改章節摘要、核准標記為 false。

若 repository 已安裝演出綁定檔，修訂過程會重新查核穩定 cue ID、當前核准素材清單及實際素材檔案；過期、缺件或錯類型拒絕輸出，不靜默替換。沒有已安裝綁定檔時，使用現行沒有新核准素材的靜音／暗底安全排演。

只讀入 HTML 的惰性 JSON manuscript 區塊，不執行其中的 JavaScript。拒絕改動正式章節識別、原始來源、附錄、視角、演出指令、旗標或新增未知角色。可編輯正文、內心、對話、系統文字與既有 A/B 文案。文字可加減，演出記錄的穩定 ID 不因純文字段落增刪而改變。需要改變劇情結構／新增演出時，另用技術工作台或由總監核定新的來源規格。修訂包不覆寫正式原稿、任何圖片或聲音，不自動發布。

## 維護／驗收（B 組）

| 指令 | 用途 |
| --- | --- |
| `python tools/part1_author.py build` | 由現行 `writing/part1-source.json` 及殼與程式，生成單檔工作台 |
| `python tools/part1_author.py build --check` | 確認單檔嵌入現行原稿及程式 |
| `python tools/test_part1_author.py` | 原稿往返、修訂出稿、演出與旗標保護、路徑安全、雜湊 |
| `python tools/test_part1_author_browser.py` | 實際 Chromium 離線編輯、9 組 A/B、HTML 往返、JSON/TXT、草稿復原、手機寬度；需 Playwright，可設定 CHROMIUM_PATH |

正式試玩使用 Ren’Py Lint 與原生驗收；不把這個瀏覽器閱讀預覽當作正式遊戲測試。
