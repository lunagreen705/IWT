# 我也想知道

**I Wonder, Too · IWT**　／　繁體中文電波系心理視覺小說　／　Ren’Py 8　／　0.10-study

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

## 0.10 桌面試玩

解壓桌面包，在 Windows 開啟 `IWT.exe`，在 Linux 執行 `./IWT.sh`。從原始碼啟動時，把完整倉庫放進 Ren’Py Launcher 的專案目錄，選擇 **IWT**。[建置與測試](docs/development.md#010-試演與回顧)

1. **從頭讀**　選「新遊戲」，從 04-B 讀到第一章扉頁，再選「進入試玩」。點擊或按空白鍵翻頁。用「選單」或 Esc 暫停。主線有手動、快速和自動三頁，各六格。可用 F5 快存、F9 快讀。0.8 的手動進度可直接從讀取頁開啟，建議另存新格。
2. **直接查圖**　選「獨立試演 → 檢索／圖紙對照」。白天多留一會兒，或直接去機房。輸入索引上的圖號，也可按「帶入圖號」。夜裡試著切換兩版圖紙，看看諾拉說話的口氣有沒有變。
3. **閱讀工具**　L 查看最近 200 句，A 切換自動翻頁，Tab 快轉已讀，H 隱藏介面，PageUp 回退。試玩結束後可查本局各階段累計時間。
4. **調整閱讀**　到「系統設定」調字速、點線面或純字色、減少動態和三路音量。此版為靜音試作，部分場景暫用黑底與透明窗紋。

「獨立試演」另有開場獨白、〈頁邊〉和姊妹八種表情。可先在試演目錄選原版、維拉或米拉主場，再讀〈頁邊〉的七句對話。試演不寫入遊戲進度。原始碼版收齊六張候選背景時另顯示「八鏡試看」，供對照第 54／55 與 68／70 頁。候選圖不隨 PC 包發行。

### 進度與試演

- **回顧**　在主選單重讀已走完的開場、圖紙試段，查看扉頁與試玩收尾。未接入正式配樂時，音樂頁會顯示提示。
- **六人主場與口氣**　從「獨立試演」進入，按 1～6 切換主場，T 看轉折，R 重設。再選「口氣試句」，比較同一個「留下」選項。六窗試稿限原始碼版。桌面版用現有無色窗示意主場色。
- **學院與時段**　查閱三區，直接試走白天、黃昏或深夜。黃昏可輸入圖號或圖名。「本局線索」只記錄目前取得的資料。
- **04-B 排演台**　跳到六個事件起點，逐頁檢視換鏡與聲音需求。能從任一頁試讀，不會解鎖回顧內容。[0.9 驗收基準](https://github.com/lunagreen705/IWT/tree/e8d3e73c3a56e099aeba7d4d7cd0135ca9cbb95d)

## 美術圖錄　／　頁邊

[兩版姊妹 CG 與道具樣張](docs/art-direction.md) · [14 張背景與分鏡](docs/backgrounds.md) · [角色立繪與歷版圖錄](art/README.md)

> 「妳把書倒過來看。」

![〈頁邊〉第五句紙墨試作。米拉指向頁邊，卻在看姊姊。](art/cg/margin-02.png)

道具畫風已定，姊妹 CG 和學院背景供審圖。將完整倉庫解壓後開啟 [web/art.html](web/art.html)，可切換兩稿、對照對話框與翻看場景。另有[放學後的製圖教室試演](web/07-bg01.html)。桌面版維持上方的試玩流程。

## 六人主場與彩窗

![六人彩窗、DOS 框線與翻頁游標](art/dos-cast.svg)

下載完整倉庫並解壓，用瀏覽器開啟 [web/cast.html](web/cast.html)。點彩窗或按 **1～6** 切換主場，**T** 試看轉折，**R** 重設。洛朗告辭時才出現倒數，基甸說中真相時折線會驟然停住。奧蕾莉亞的覆寫仍是提案。GitHub 的 HTML 檔案頁只顯示原始碼。

## 史坦因姊妹　／　0.7

[看 28 秒主場短片](art/stein.mp4) · [開啟網頁試演](web/07.html) · [介面規格](docs/interface.md)

在〈頁邊〉裡，維拉把圍巾拉高，米拉把書抱高。說話的人換了，主場仍可以留在同一個人身上。

在[試演目錄](web/index.html)選「史坦因姊妹」。按 **2** 或 **3** 切換維拉的水平線與米拉的雙層方框，按 **G** 比較彩窗草圖。按 **1** 看 01 的獨白，切換綠線留下前後。試演從第六句起，按 **Home** 從第一句讀。

## 點線面　／　0.6

想看 0.6 的情緒顯色，可以直接下載 [21 秒無聲短片](art/point-line-plane.mp4)。也可下載完整倉庫，在瀏覽器開啟 [web/index.html](web/index.html)，選 [0.6 點線面](web/06.html)。網頁提供兩段開場節選與完整〈頁邊〉，支援橫直式排版及同句比較。

## 創作與製作

[學院三區](docs/world-and-cast.md#學院三區) · [一日玩法與 15 分鐘試玩規劃](docs/play.md)

- [諾拉的第一人稱](docs/protagonist.md) · [史坦因姊妹的對戲](docs/stein.md) · [六人框線、游標與彩窗對照圖](art/dos-cast.svg)
- [作者的 04-B 原稿](writing/opening-04-b.txt) · [分場閱讀版](writing/opening.md) · [Ren’Py 逐段稿](game/opening.rpy)
- [三份靈感與融合素材](writing/source-notes.md) · [五個早期方向](writing/drafts/directions.md) · [偏執狂初稿](writing/drafts/obsession.md) · [融合初稿](writing/drafts/fusion.md)
- [0.5 舊開場](writing/drafts/opening-05.md) · [四版歷史試作](renpy/) · [美術圖錄](art/README.md)

開場保留作者的字句和演出提示。圖紙對照是獨立玩法試段，正式第一章、人物初遇、完整場景、聲音與結局仍待製作。〈頁邊〉與開場互相獨立。

接手請讀[開發規則](AGENTS.md)與[製作說明](docs/development.md)。同版小改也要更新 [HANDOFF.md](HANDOFF.md)。提交前執行 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`。完整字型見 [還原方式](vendor/noto/README.md) 與 [Noto 授權](game/fonts/Noto-OFL.txt)。
