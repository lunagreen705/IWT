# 寄宿學院　／　14 張背景與 04-B 分鏡

[美術設定](art-direction.md) · [清單與 ID](assets.csv) · [開場原稿](../writing/opening-04-b.txt) · [技術事件](engineering.md#開場共用事件表) · [開啟圖錄](../web/art.html#bg01)

這是獨立試作 0.7-bg01 的無字原畫與分鏡記錄。14 張原尺寸 1672 × 941 PNG 保留在 [game/art/backdrops/](../game/art/backdrops/)。現行主線 0.11-study 的 04-B 仍暫用暗底與透明窗紋；0.9 起原始碼版已有八鏡試看，B16 已驗換鏡與聲音觸發分離，候選底圖尚未核准接入主線。新教室在[〈頁邊〉網頁試演](../web/07-bg01.html)使用，原教室可在[舊入口](../web/07.html)比較。

## 現行 0.11 事件對照

[場景程式](../game/stage.rpy)按事件選一張圖。下表把事件與 0.7-bg01 的鏡次排在一起，供 B 組評估接入。兩個終端事件都保持純黑。候選原圖尚未放進 `game/art/stage/`，不會自行改動開場或隨桌面版發行。

| 0.11 事件 | 目前索取的素材 ID | 背景試作中的鏡次 |
| --- | --- | --- |
| `op01_terminal`、`op01_error09` | 不取底圖 | 關機前維持單色，代碼 09 無顯色。 |
| `op02_room` | `bg_04b_room` | 鏡 1～3　機室、長廊、側窗 |
| `op03_corridor` | `bg_corridor` | 鏡 4　回到長廊 |
| `op04_window` | `cg_clear_window` | 鏡 5～6　蒙塵拱窗、無色顯影 |
| `op05_return` | `bg_corridor` | 鏡 7～8　回到拱窗、轉向門縫 |

**接入時要分開測試的地方**　0.11 的最後一個主線事件仍回用長廊；獨立八鏡試看已在第 68、70 頁切換候選鏡。若採用八鏡分法，需在同一事件內換圖，讓鏡 7 回到 BG 04、鏡 8 才轉向 BG 06。不要為換圖重送音效事件，否則預備鐘和膠囊可能重播。B16 已逐頁核對換鏡不重送單次聲音；正式圖片接入後仍須重測。也不要以歷史試作取代現行存檔頁碼和聲道邏輯。

## 04-B　／　關機以後的八次換景

終端提問與代碼 09 維持黑底單色。熄屏後才有第一張場景。下表沿用獨立版按句首切換的參數。透明度只作用在黑底上的背景，文字、點線面和介面維持原亮度。時間是淡接長度，讀者自行翻頁。

| 鏡次 | 原稿句首 | 圖號與鏡位 | 背景不透明度 | 淡接 |
| --- | --- | --- | ---: | ---: |
| 1 | 關掉終端機， | 01　機室 | 46% | 0.45 秒 |
| 2 | 地下室的鍋爐正好 | 03　長廊 | 49% | 0.40 秒 |
| 3 | 有時候我會站在走廊轉角 | 02　鍋爐側窗 | 41% | 0.42 秒 |
| 4 | 話說回來， | 03　回到長廊 | 49% | 0.48 秒 |
| 5 | 我站在這扇空窗底下 | 04　蒙塵拱窗 | 49% | 0.55 秒 |
| 6 | 多數人都會替自己 | 05　無色顯影 | 35% | 0.85 秒 |
| 7 | 還沒開始上色， | 04　回到同一扇拱窗 | 49% | 0.62 秒 |
| 8 | 我把背包往肩上提了提 | 06　轉向門縫 | 51% | 0.44 秒 |

最後淡出，轉入[無色扉頁](../game/art/ink/clear-window.png)。五段畫面仍是四行終端字與 70 段獨白，合併連續提示後共 72 次閱讀。現行引擎已有淡接及 103% 推鏡試作（非正式底圖），聲道接線已驗替代素材，正式音檔與主線圖仍待製作／接入。首次顯影只留一聲玻璃輕響，翻頁與回退時要檢查是否重播。

## 連戲與待審事項

- **鐘聲前後**　拱窗出現、顯影、回到現實的順序為 04 → 05 → 04。以同一張 04 恢復窗外的煙囪和右牆銅管。05 的銀杏是鉛紋提案，沒有角色染色。扉頁小圖獨立使用。
- **人還沒出場，圍巾先到了**　01 椅背與 03 長椅都出現酒紅色織物，可能讓人以為維拉走過這條路。若作者希望消除暗示，可將其中一件換成灰色書袋。原圖未改。
- **長椅的空位**　另一種剪法是在「第二個點頭的人」後的停頓就回到長廊，讓玩家先看見燈下的空位。此提案保留原文與點擊數，上表仍記錄原來的切點。
- **同景變化**　04／05、09／10、13／14 的局部線條有差異，可試短淡接。暖氣粗管、氣送銅管及透明接收器的粗細和位置要對得上。暖光留給燈具、黃銅、紙面與門縫。

## 場景圖版

圖號沿用背景試作包。01～06 供開場分鏡，10 為〈頁邊〉試景，其餘七張保留備選。點圖名可查閱原始 PNG。

| [01　舊終端機室](../game/art/backdrops/terminal.png) | [02　降壓時刻](../game/art/backdrops/landing.png) |
| --- | --- |
| ![舊終端機室](../game/art/backdrops/terminal.png) | ![降壓時刻](../game/art/backdrops/landing.png) |
| `bg_04b_room`　關機後顯示。檯燈、黑屏與椅背酒紅織物。 | `bg_boiler_view`　從走廊側窗看向鍋爐房與煙囪。 |

| [03　半掩的書庫門](../game/art/backdrops/gallery.png) | [04　盡頭的拱窗](../game/art/backdrops/arch.png) |
| --- | --- |
| ![半掩的書庫門](../game/art/backdrops/gallery.png) | ![盡頭的拱窗](../game/art/backdrops/arch.png) |
| `bg_corridor`　降壓時先見長廊，轉入舊校舍時回用。注意長椅圍巾。 | `bg_arch`　現實的蒙塵玻璃。op05_return 回到同一張。 |

| [05　無色窗格](../game/art/backdrops/clear.png) | [06　鎖門前十分鐘](../game/art/backdrops/threshold.png) |
| --- | --- |
| ![無色窗格](../game/art/backdrops/clear.png) | ![鎖門前十分鐘](../game/art/backdrops/threshold.png) |
| `cg_clear_window`　首次顯影。保持透明，與扉頁的 window_card 分開。 | `bg_threshold`　末鏡看銅膠囊與門縫。門後的人物留白。 |

| [07　雨後中庭](../game/art/backdrops/campus.png) | [08　舊書庫閱覽室](../game/art/backdrops/library.png) |
| --- | --- |
| ![雨後中庭](../game/art/backdrops/campus.png) | ![舊書庫閱覽室](../game/art/backdrops/library.png) |
| `bg_courtyard`　圓頂、連橋、雙煙囪。 | `bg_reading_room`　書架、氣送筒與靠窗桌燈。 |

| [09　製圖教室・上課時](../game/art/backdrops/lecture.png) | [10　製圖教室・放學後](../game/art/backdrops/classroom.png) |
| --- | --- |
| ![製圖教室・上課時](../game/art/backdrops/lecture.png) | ![製圖教室・放學後](../game/art/backdrops/classroom.png) |
| `bg_drafting_day`　與 BG 10 配對。投影幕放下。 | `bg_drafting_after`　web/07-bg01.html 試演。原有 bg_classroom 仍在引擎。 |

| [11　機械實習工場](../game/art/backdrops/workshop.png) | [12　宿舍值班窗](../game/art/backdrops/duty.png) |
| --- | --- |
| ![機械實習工場](../game/art/backdrops/workshop.png) | ![宿舍值班窗](../game/art/backdrops/duty.png) |
| `bg_workshop`　沿窗排列的車床與半成品。 | `bg_duty`　鑰匙格、登記簿和入口樓梯。 |

| [13　雙人宿舍・黃昏](../game/art/backdrops/evening.png) | [14　雙人宿舍・入夜](../game/art/backdrops/dorm.png) |
| --- | --- |
| ![雙人宿舍・黃昏](../game/art/backdrops/evening.png) | ![雙人宿舍・入夜](../game/art/backdrops/dorm.png) |
| `bg_dorm_dusk`　與 BG 14 配對。室友身分留白。 | `bg_dorm_night`　同一間房，對樓僅有一扇亮窗。 |
