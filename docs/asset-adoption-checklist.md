# B42 正式接入準備（唯讀交件單）

2026-12-29 核對：現有 60 筆素材，38 筆在其既定用途已完成、19 筆尚未製作、2 筆需修正、1 筆待審。**10 筆引擎用途、31 筆待接入、18 筆參考、1 筆網頁**。已完成的參考圖不等於引擎資產。正式原型仍為 0.11-study，六張新基礎立繪均經總監定稿且檔案存在，但清單用途為待接入；A/B 不可將定稿誤作正式接入。

## 角色交件

| 角色 | 正式圖來源 ID | 實際 PNG 與腳底錨點（來源像素） | 待核對後的建議引擎路徑 |
| --- | --- | --- | --- |
| 諾拉・魏斯 | spr_nora_01 | 1024×1536，(508.5,1523) | game/art/characters/nora-base.png |
| 維拉・史坦因 | spr_vera_01 | 1024×1536，(500.5,1521) | game/art/characters/vera-base.png |
| 米拉・史坦因 | spr_mila_01 | 1024×1536，(500,1525) | game/art/characters/mila-base.png |
| 泰奧多爾・洛朗 | spr_laurent_01 | 1024×1536，(504.5,1528) | game/art/characters/laurent-base.png |
| 基甸・沃斯 | spr_gideon_01 | 1024×1536，(490,1524) | game/art/characters/gideon-base.png |
| 奧蕾莉亞・韋伯 | spr_aurelia_01 | 1024×1536，(487,1526) | game/art/characters/aurelia-base.png |

腳底採同一 alpha 量測演算法，並非實際身高。原始六張基礎圖仍位於 `art/design/approved/`。上面建議路徑尚未建立，也沒有轉為引擎核准。舊正式原型 `lamp_ui.rpy` 仍用維拉／米拉原有八表情圖集；不能只換新基礎圖又把舊差分混用，避免不同服裝、比例、五官或畫風。

工作區或角色工具可按「加入六人基礎配置」，只補缺少的角色規格，使用清單中的已完成基礎 ID；保留作者原規格，身高、三視圖、色票、頭像方框、表情、姿勢、服裝、閉眼與光影沒有核定資料留空。440 px 為試看高度，不是正式身高或固定站位。第一人稱開場是否出現諾拉正面仍由劇本決定。

## A 組與總監尚待交件／核對

- 04-B 聲音未製作（10）：amb_crt、sfx_keys、sfx_error09、sfx_tube、amb_boiler、sfx_page、bgm_old_wing、sfx_glass、sfx_bell、sfx_capsule。
- 其他音效／環境（5）：amb_archive、amb_attic、sfx_paper_align、sfx_ui_confirm、sfx_ui_back。
- 圖紙（2）：sheet_w17_old、sheet_w17_new。需同座標、同尺寸，B35 已準備檢視與缺件保護，現有原型程式線稿不移除。
- 標題與宣傳（2）：title_lockup、key_visual。
- 尚需修正：bg_04b_room、bg_corridor；待審 ref_nora_01。
- 另需作者核對六人新圖頭像裁切、所需差分／閉眼、正式章節、角色站位與主場採用、正式 CG／聲音／UI，以及真人閱讀。並非每個角色或事件都需要全量差分，按正式劇本需求交付。

## 接入流程（由總監確認）

1. A 交件至核准來源，按照既有審核 ID 維護 assets.csv，不由程式推測核准。
2. B 以角色規格與原圖、alpha 腳底及頭像／差分一致性預檢。在獨立候選排演核對尺寸、鏡位、台詞及回傳效果。
3. 總監批准指定用途與檔案後，才在單次正式接入提交中確認引擎路徑、catalog、對應程式、配對圖集、正式頁次與回歸測試；保留原始素材而非覆寫母檔。
4. 原生存讀、回退、Windows/Linux、正式繁中實機、真人與正式發行核定。沒有交件或未批准時不補造、不假裝完成。

重跑實際檔案核對：`python tools/asset_adoption_audit.py [--source 倉庫] [--profiles 角色規格.json] [--output 新報告.json]`，輸出實際來源 SHA-256、alpha bounds、建議路徑是否衝突及角色配置現況，不會改任何圖像、清單或正式引擎。Studio 的「正式接入盤點」也可執行。
