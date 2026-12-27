# 寫了兩遍的我

**I, Written Twice · IWT**　／　繁體中文視覺小說　／　Ren’Py 8　／　前期製作

**接手開發**　先讀 [最新交接](HANDOFF.md) 和 [開發規則](AGENTS.md)。每次更新版本都要同步修訂交接檔，並執行 `python3 tools/verify.py`。

> 「這一回，總該算是我自己挑的了吧？」

一封寄給母親的家書裡，有人把「好」塗掉，重新寫了一遍。多年後，一名大學生為了弄清自己究竟喜歡走在街道的哪一側，折回原處，又過了一次馬路。

[讀開場](writing/opening.md) · [主角與融合](docs/protagonist.md) · [學院與姊妹](docs/world-and-cast.md) · [美術圖錄](art/README.md) · [製作說明](docs/development.md)

![雨後的架空大學](art/concept/campus.png)

## 從這裡開始

將完整專案放在 Ren’Py Launcher 的專案目錄，選 **IWT**。目前提供三個獨立入口。

1. **開場獨白**　〈關於偏執狂，以及其他一些無關緊要的事情〉試寫稿 01。每段點擊或按空白鍵前進，右下角可回目錄。
2. **頁邊**　主角的同學與她的妹妹在教室裡談一本書。七句試演，測試兩人同場、頭像和整句顯色。台詞僅供試演。
3. **姊妹**　點選兩側按鈕，各自切換八種立繪與灰階頭像。兩人共有 64 種同場組合。原三格和〈頁邊〉演出順序保持不變。

也可以在電腦上直接開啟 [web/index.html](web/index.html) 查看五個離線原型。GitHub 檔案頁顯示 HTML 原始碼，請下載完整倉庫後開啟。獨白原文可直接在 GitHub 閱讀。

## 創作檔案

- [創作核心與命名](docs/creative.md) · [原始靈感與融合素材](writing/source-notes.md)
- [五個方向](writing/drafts/directions.md) · [偏執狂初稿](writing/drafts/obsession.md) · [融合初稿](writing/drafts/fusion.md)
- [開場全文](writing/opening.md) · [Ren’Py 逐段稿](game/opening.rpy)
- [四版原型](renpy/) · [原始圖錄與選定角色](art/README.md)

《寫了兩遍的我》是本次整理採用的工作標題。原開場篇名、早期《留燈》試作和 Fusion 人格關鍵字均保留。場景的正式順序、分支和結局尚未確定。

## 驗證範圍

原始資料、劇本同步、圖片尺寸、十六格立繪與頭像位置、歷版檔案及引用可透過 `python3 tools/verify.py` 檢查。此版未在 Ren’Py 引擎實機測試，未附引擎或安裝檔。專案含內部草稿與作者提供的參考文字。GitHub 版隨附可直接使用的字型子集。完整原檔已分兩份保留，見[還原方式](vendor/noto/README.md)及 [Noto 授權](game/fonts/Noto-OFL.txt)。
