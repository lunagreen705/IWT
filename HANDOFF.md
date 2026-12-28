# 《我也想知道》開發交接

I Wonder, Too（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.7-study

- 更新日期：2026-12-28
- 本版變更：確立 IWT 雙重標題。整理學院三區、晝夜行動、選項措辭與洛朗的重讀伏筆，排出 15 分鐘試玩流程。舊翼段落保留遞針、看圖和補鈕扣的細節。
- 測試結果：六人代碼、15 組關係、文件連結、74 行開場、倉庫驗證與交接比對通過。兩個英文全名在專案等寬字型下各佔 13 格。
- 未完成：本次更新企劃。標題切換、自由行動、檢索與選項變化尚未接入引擎，15 分鐘為試玩目標。未跑 Ren’Py Lint、實機或盲測。六人網頁仍待手機驗收。
- 下一步：A 組把試句放回對話，B 組依現有介面核對標題與留痕。兩組共用同一個「再留一會兒」選擇。

## 雙組並行任務

| 團隊 | 狀態 | 當前任務 | 交付物 | 驗收條件 |
| --- | --- | --- | --- | --- |
| A 編劇與設定 | 進行中 | 已排好[六種試句](docs/play.md#同一個選擇)及[舊翼知情表](docs/relationships.md#熄燈後的舊翼)。續校對維拉的前後句與洛朗的重讀伏筆。 | [試玩分段](docs/play.md#15-分鐘試玩)與[關係稿](docs/relationships.md) | 遮住人名和顏色仍聽得出維拉的口氣。洛朗同一句話讀兩遍都成立，諾拉不會提前知道往事。 |
| B 介面與美術 | 進行中 | 已量過[兩行片名](docs/creative.md#標題畫面)的字寬，並有[綠線試演](web/cast.html)。續做標題前後對照和觸控驗收。 | [介面規格](docs/interface.md)與[驗收紀錄](docs/development.md) | 重新啟動時只有英文全名變動，回目錄不誤觸。綠線留在框底，橫直版都不遮字。 |

A 組先用純文字試讀，B 組可沿用現成試句。每次更動都在同一筆提交更新本檔。[歷次交接](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md)

## 接手先讀

- **人物**　[六人檔案](docs/world-and-cast.md) · [人物關係](docs/relationships.md) · [諾拉](docs/protagonist.md) · [史坦因姊妹](docs/stein.md)。01 諾拉與 02 維拉同讀檔案檢索與系統編目科。03 米拉的學籍仍是提案。04 洛朗記得諾拉遺忘的往事。05 基甸與維拉另有私交。06 奧蕾莉亞無條件地愛諾拉，橙紫覆寫與對決等暗線仍是提案。
- **開場**　[04-B 原稿](writing/opening-04-b.txt) 含五段畫面、四行終端文字和 70 段獨白，合併連續提示後共 72 次閱讀。保留「快到連自己都來備忘」等原句，疑點交作者決定。[舊稿](writing/drafts/opening-05.md) 的朋友未指定為五人之一。
- **介面**　[六人試演](web/cast.html) 按 1～6 選主場，T 看轉折，R 重設。覆寫示例未列入劇本。[主場、留痕與情緒](docs/interface.md) 各自控制。〈頁邊〉獨立於主線。02 的綠線與 03 的紅框都能配第七句的琥珀字，七句全程不自動微震。[0.7 互動版](web/07.html) · [28 秒短片](art/stein.mp4) · [0.6 顯色](web/06.html) · [顯色短片](art/point-line-plane.mp4)。
- **素材**　[圖錄](art/README.md) 有姊妹各八格表情，程式索引 0～7 對應畫面 01～08。四版早期 Ren’Py 專案與歷史網頁分開保存。IWT-Expressions.pdf、IWT-Sprites.zip、IWT-0.5.zip 是舊附件。IWT-Writer.zip、IWT-Story.docx 未合併。整合前核對 game/story/ 與 local/ 同名副本，避免帶入私人稿或覆蓋 04-B。

## 驗收與交付

1. 先核對 [main](https://github.com/lunagreen705/IWT/tree/main)、最新提交與未合併 PR。見 [README](README.md)、[開發規則](AGENTS.md)、[製作說明](docs/development.md)。
2. 交付前跑 `python3 tools/verify.py` 和 `python3 tools/verify.py --base HEAD`。提交後改用這批變更之前的提交作基準。檢查交接可另跑 `python3 tools/test_handoff.py`。推送後核對主分支、短碼和交接內容。
3. 開場修改後用 `python3 tools/build_opening.py` 重建[閱讀版](writing/opening.md)和[引擎稿](game/opening.rpy)，加 `--check` 校對。顯色句同步到 [cues.js](web/ink/cues.js)。
4. 已安裝 `@napi-rs/canvas` 時，用 `node tools/test_cast.cjs` 和 `node tools/test_stein.cjs` 回測橫直版。引擎端待跑 Lint，以三種主場各試讀〈頁邊〉，核對第七句、游標、回退及遮字。
