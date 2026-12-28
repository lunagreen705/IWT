# 我也想知道

**I Wonder, Too · IWT**　／　繁體中文電波系心理視覺小說　／　Ren’Py 8　／　0.7-study

另一個片名是《寫了兩遍的我》 **I Write Twice**，兩個名字都簡寫為 **IWT**。

[雙組交接與當前任務](HANDOFF.md#雙組並行任務) · [技術規格與開場事件](docs/engineering.md) · [視聽素材清單](docs/assets.csv)

> 我想當那個開頭的人。
>
> 不過，如果哪天剛好被我撞見了。
>
> 我也很樂意搬張椅子坐到旁邊，當那第二個點頭的人。

國立高等工業預科學院的教務終端請「我」填報預計去向。我刪掉「按期升學」，敲進三個禁用字元。機器立刻給了我一個比指導教授誠實得多的回答。

距離鎖門還有十分鐘。我想往舊校舍去。

[讀 04-B 開場](writing/opening.md) · [六人檔案](docs/world-and-cast.md) · [人物關係](docs/relationships.md) · [DOS 介面與彩窗](docs/interface.md) · [片名與創作](docs/creative.md)

![雨後的寄宿學院](art/concept/campus.png)

## 六人主場與彩窗

![六人彩窗、DOS 框線與翻頁游標](art/dos-cast.svg)

下載完整倉庫並解壓，用瀏覽器開啟 [web/cast.html](web/cast.html)。點彩窗或按 **1～6** 切換主場，**T** 試看轉折，**R** 重設。洛朗告辭時才出現倒數，基甸說中真相時折線會驟然停住。奧蕾莉亞的覆寫仍是提案。GitHub 的 HTML 檔案頁只顯示原始碼。

## 史坦因姊妹　／　0.7

[看 28 秒主場短片](art/stein.mp4) · [開啟網頁試演](web/07.html) · [介面規格](docs/interface.md)

在〈頁邊〉裡，維拉把圍巾拉高，米拉把書抱高。說話的人換了，主場仍可以留在同一個人身上。

在[試演目錄](web/index.html)選「史坦因姊妹」。按 **2** 或 **3** 切換維拉的水平線與米拉的雙層方框，按 **G** 比較彩窗草圖。按 **1** 看 01 的獨白，切換綠線留下前後。試演從第六句起，按 **Home** 從第一句讀。

## 讀劇本與試演

將完整倉庫放入 Ren’Py Launcher 的專案目錄，選擇 **IWT**。主選單可在「點線面」與「純字色」間切換。

1. **開場獨白**　從中央教務終端 04-B 讀到第一章扉頁。點擊或按空白鍵前進。欣喜與好奇各有一次顯色演出。
2. **頁邊**　可先在主選單右側選原版、維拉或米拉主場，再讀姊妹在教室裡談一本書的七句對話。第七句的琥珀色細線會在「空白」兩字下方斷開。
3. **姊妹**　獨立切換每人八張立繪與灰階頭像。共 64 種同場組合。

想看 0.6 的情緒顯色，可以直接下載 [21 秒無聲短片](art/point-line-plane.mp4)。也可下載完整倉庫，在瀏覽器開啟 [web/index.html](web/index.html)，選 [0.6 點線面](web/06.html)。網頁提供兩段開場節選與完整〈頁邊〉，支援橫直式排版及同句比較。

## 創作與製作

[學院三區](docs/world-and-cast.md#學院三區) · [一日玩法與 15 分鐘試玩規劃](docs/play.md)

- [諾拉的第一人稱](docs/protagonist.md) · [史坦因姊妹的對戲](docs/stein.md) · [六人框線、游標與彩窗對照圖](art/dos-cast.svg)
- [作者的 04-B 原稿](writing/opening-04-b.txt) · [分場閱讀版](writing/opening.md) · [Ren’Py 逐段稿](game/opening.rpy)
- [三份靈感與融合素材](writing/source-notes.md) · [五個早期方向](writing/drafts/directions.md) · [偏執狂初稿](writing/drafts/obsession.md) · [融合初稿](writing/drafts/fusion.md)
- [0.5 舊開場](writing/drafts/opening-05.md) · [四版歷史試作](renpy/) · [美術圖錄](art/README.md)

開場保留作者的字句和演出提示。現階段為讀稿與介面試作，完整場景、聲音、人物事件、分支及結局仍待製作。〈頁邊〉與開場互相獨立。

接手請讀[開發規則](AGENTS.md)與[製作說明](docs/development.md)。同版小改也要更新 [HANDOFF.md](HANDOFF.md)。提交前執行 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`。完整字型見 [還原方式](vendor/noto/README.md) 與 [Noto 授權](game/fonts/Noto-OFL.txt)。
