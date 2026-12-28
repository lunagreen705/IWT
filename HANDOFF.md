# 《我也想知道》開發交接

I Wonder, Too（IWT）　／　Ren’Py 8　／　繁體中文

## 目前版本 0.7-study

- 更新日期：2026-12-28
- 本版變更：精煉六人檔案與介面規格，15 組關係各列一次，補上 04-B 到舊翼相遇的知情範圍。新增可切換六扇彩窗的 DOS 網頁試演，沿用原版開場、〈頁邊〉與 Ren’Py 程式。
- 測試結果：核對六人代碼、15 組配對、彩窗與開場 74 行。倉庫驗證、交接基準比對及四項交接測試通過。Node Canvas 測過六人、姊妹兩頁的橫直版與減少動態。
- 未完成：網頁尚待瀏覽器與手機實測。六人試演未接入 Ren’Py，未跑引擎 Lint 或試讀。長廊演出、聲音與第一章正文待製作。
- 下一步：A 組續核對諾拉能說出口的事，B 組續驗收不同畫幅的介面。兩組都可從本版成果獨立推進。

## 雙組並行任務

| 團隊 | 狀態 | 當前任務 | 交付物 | 驗收條件 |
| --- | --- | --- | --- | --- |
| A 編劇與設定 | 進行中 | 已完成[共犯知情表](docs/relationships.md#共犯的起點)，並標出藥膏、頷首兩件諾拉未親見的事。續查洛朗的舊事與姊妹各自的私交，區分觀察和推測。 | [人物關係](docs/relationships.md) 的第一人稱校對 | 每條暗線標出諾拉親見與未知的部分，未定揭露方式、初遇次序和結局保持留白。 |
| B 介面與美術 | 進行中 | [六人主場](web/cast.html) 已完成倒數、驟停等轉折，橫直版畫布已驗。續測手機觸控、旋轉與字型。 | [試演程式](web/cast.js) 與 [驗收紀錄](docs/development.md) | 六個窗格點選正確，旋轉後文字不越框。減少動態仍能辨識轉折，切換後不殘留倒數或覆寫。 |

A 組只改關係稿，B 組沿用試演標註。整合時保留兩組進度，每次更動都更新本檔。[歷次交接](https://github.com/lunagreen705/IWT/commits/main/HANDOFF.md)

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
