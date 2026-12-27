# 製作與版本說明

## 目錄

| 位置 | 內容 |
| --- | --- |
| [game](../game/) | 彙整時加入的開場校對與〈頁邊〉雙入口，1280 × 720。獨立存檔位置，不覆寫各版。 |
| [writing](../writing/) | 作者提供的三項靈感與融合描述、五個人物方向、兩段前稿、開場全文。 |
| [docs](./) | 創作意圖、主角設定、世界與角色、美術規格。 |
| [renpy](../renpy/) | 原始試作逐版解開存放，包含原說明、原碼、原圖與字型，可各自啟動。 |
| [art](../art/) | 場景概念圖、角色試畫、作者指定的兩張 WebP 與全部 PNG 的索引。 |
| [web](../web/) | 五個可本機開啟的互動試驗，以專案內的圖檔取代嵌入式圖片。 |
| [tools](../tools/) | 開場轉換、檔案核對與封存清單。僅需 Python 3。 |

## 歷版原型

| 版號 | 專案 | 內容 |
| --- | --- | --- |
| 0.1 | [Lamplight](../renpy/Lamplight/) | 〈留燈〉六句。教室與宿舍、六表情表、逐字顯示和指定整句變色。 |
| 0.2 | [LamplightCast](../renpy/LamplightCast/) | 在相同台詞上切換原版、回眸、挑眉、銀杏。 |
| 0.3 | [LamplightExpression](../renpy/LamplightExpression/) | 圍巾與抱書兩款，各三種表情。當時按替代方案測試。 |
| 0.4 | [LamplightSisters](../renpy/LamplightSisters/) | 兩人正式拆為同學與妹妹。〈頁邊〉七句，說話者與頭像同步。 |

將 Launcher 的專案目錄指到 renpy 可單獨選取四版。各版內容按原始 ZIP 的路徑與檔案位元組逐項比對，結果記於 [清單](../tools/archive.json)。GitHub 工作目錄使用精簡字型，執行 `python3 tools/fonts.py --restore` 可還原歷版全部原始位元組。詳見[原始字型與授權](../vendor/noto/README.md)。不另重複保存 ZIP 容器。不要把多個版本的 game 目錄覆蓋在一起。

## 劇本校對

1. 修改 [opening.md](../writing/opening.md)，保留篇名、稿次、空行分段及結尾標記。
2. 在倉庫根目錄執行 `python3 tools/build_opening.py`，再執行 `python3 tools/verify.py`。前者只重建 game/opening.rpy，後者不寫入遊戲檔案。
3. 如已安裝 Ren’Py 8，在 Launcher 先對根專案做 Lint，再分別試讀兩個入口。檢查開頭、長段落斷行、末句、回目錄、兩人表情、文字速度、整句顯色和退出。早期版本另行選取。

## 開發狀態

目前為原型與前期製作，尚未完成正式 Demo。主要待辦依序為引擎實測、開場節奏與視覺演出、朋友與姊妹的人物關係、故事大綱及玩家選擇、聲音設計、可完整試玩的短篇樣章。正式發行前另行確認素材與文字來源。

來源包括作者提供的文字和兩份 WebP、開發對話中生成的原創圖像與腳本，以及附授權的 Noto Sans Mono CJK TC。外部作品僅供創作參考。歷史網頁試驗中的局部變色與固定角色色均為比較選項，目前採用指定整句變色。
