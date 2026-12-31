# Ⅰ Islands｜孤島　Ⅱ Ruins｜廢墟

下載[兩部互動連讀版](../part2-16-30/IWT-A_Reading-01-30.html)後離線開啟。單獨審詩可用[動態詩集](IWT_Chapter-Poems.html)或[詩稿與序章色彩表](IWT_Chapter-Poems.md)。[第一部](../part1-15/IWT-A_Narrow-Islands.md)與[第二部](../part2-16-30/IWT-A_Forgotten-Ruins.md)保留既有檔案路徑。

## 演出與交接

- [章節表](chapters.json)按章號排列。以 id 識別章初或章尾，actor、color 與 effect_name 供製作核對。劇中只顯示詩與色彩演出。七組顏色各重用三種動態，閱讀版與影片共用效果代碼，各自繪製。
- 章名後進章初語，再進原章首場。原章末場結束才出章尾語。第 15、28、29 章須等無旁白鏡頭結束，勿將詩句疊上畫面。
- 每部從零計時，film_start_seconds 為單部影片內秒數。每頁十秒只供審片，連讀可自行翻頁。序章 04-B 不計入六十首。
- 這是 A 組三十章稿。現行十三章遊戲的存檔與章號另行維護。

## 重製無聲預覽片

在 Linux 安裝 Python 3、Pillow、NumPy、FFmpeg（含 libx264）與 Noto CJK Serif、Sans 字型（一般及粗體）。從本目錄執行以下命令，輸出放入新建的暫存目錄。

```sh
renderer="$PWD/render.py"
out=$(mktemp -d) && cd "$out" && OPENBLAS_NUM_THREADS=1 python3 "$renderer"
pwd
```

render.py 讀取同目錄的 titles.txt 與 poems.txt，輸出 films、frames 與 IWT_01_Islands_Poems.mp4、IWT_02_Ruins_Poems.mp4。每部 960 × 960、24 fps、五分鐘。修改文字時須同步檢查章節表、劇本和兩種 HTML。
