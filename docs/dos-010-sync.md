# DOS 0.10 同步｜來源逐頁核對與核准邊界

本次只同步已指定的舊開場及演出方法；不覆蓋原作者 DOCX 轉錄、其他章節或舊 RC，不把網頁排演所有候選素材視為正式美術。

## 來源身份
- A 組 Library 檔 IWT-DOS-010-source.zip（最新版本 1），21,665,006 bytes。SHA-256 374a13f2b14f97b5eec9173c59676bac428b592bfba8010fac46d4a6cbe948a8。
- ZIP 的 source.js 僅以 JSON parser 擷取資料陣列，不執行內附 JavaScript。SHA-256 41c5d20264e8c990d8bf9568b4b20023d3e10f413e03e678aae0321344bacd6c。
- 對照 GitHub 歷史 [0.10-study 原序章](https://github.com/lunagreen705/IWT/blob/9c42a04ffe85f09c544426d363b06101260f0df9/game/opening.rpy)（blob 51e2ab814f1081564c69d0fe7e1e443615ab78d0），72 個 iwt_voice 字串與 A 的 script010 完全相同。compact UTF-8 JSON SHA-256 bf2d3bcdfeeffa8ebb1f2307f8c61179dfc923583cb603dee50ee340f9029ce1。
- writing/dos-010-opening.json 保存啟用的 72 頁，原第 52 頁「快到連自己都來備忘。」仍照錄；不擅自校字。第 72 頁後只出第一章扉頁，不補 0.11 PROLOGUE END。
- A 的 parts[0]/parts[1] 與現有 writing/part1-source.json 第一／二章完全相同，含 id、標題、視角、全部 42/41 個正文、備忘、選項與分支字元。主原稿未覆蓋；後 13 章（含第一／二章）可讀原文及旗標不改。
- 原 ZIP 保存在 Library；不將 ZIP 或候選 MP3/PNG 重複塞入引擎／GitHub。

## DOS 0.10 逐頁演出映射

|頁／區塊|核准正式接入|留待審核／與網頁版的差別|
|---|---|---|
|P1–19|P1 黑白 DOS、CRT 與按鍵；P8 error09 蜂鳴；舊原文 19 頁|舊序章僅蜂鳴，0.11 的 P8 vpunch 留註解不執行|
|P20–37|關機音、鍋爐聲；P28 金色點線圓弧、P27 冷白|未核准終端機室、舊走廊及氣送筒聲，保持暗底|
|P38–53|核准 archive hall 慢推、遠處翻頁；P47 薄荷綠四個「好奇」點線加速|無額外生成畫面|
|P54–67|抽空鍋爐聲、玻璃輕響、核准無色窗|保持無色、不提前染色|
|P68–69|核准拱窗還原現實、鍋爐聲恢復；bell 與 capsule 分聲道同時播|P68 專用膠囊 CG 未核准；P69 走廊未核准，保留連續拱窗|
|P70–72|已核准 archive hall，同一 ZIP 圖像 exact hash 再用至門邊|不新增素材；非新增 generic 綁定；原鑰匙備忘保留|
|P72 之後|轉場及無色窗扉頁；快轉不阻塞|無新增正文頁／PROLOGUE END|
|第一章 B1–7|核准門側、鍋爐與雨|未核准特殊倒影或帽／鑰匙圖，不加|
|第一章 B8–10|核准同一走廊 plate；開門音後 0.46 秒膠囊滾動（分聲道）|不提早透露未知角色|
|第一章 B11 之後|在撞懷事件 CG cue 清除門景；保留正式原場次及選項|散髮／夜間／接住埃斯特 CG 未核准，不拿其他圖硬套|
|第一章 B36–37|單句琥珀字與暖橙框，進選項回冷白；原句精確守衛|原句若改，暫停特效待核，不依頁碼誤染後句|
|第二章|原核准閣樓、雨、點火、蠟封、藍圖、門鎖與原條件分支不改|待審茶杯、道具插圖、眼部特寫與碰杯聲；原稿不改|

## 原 generic 13/15 個序章綁定如何遷移

原稿方向按指定序章節奏掛到頁；2 個未綁定背景仍未綁定。主稿 103 個 generic 可綁定 cue 仍有 29 個正式綁定（含上述 13 個）；W-17 成對圖紙另計。P70、第一章開門的同一核准素材重用不增加已核准計數。額外待審 A ZIP cue 並不全包含於 103，29/103 不是 A 網頁視聽完成比例。

|原 cue ID|核准引擎 ID|0.10 頁|
|---|---|---|
|cue_5212f3d62ec4b39f320d38841f64a99e|amb_crt|1|
|cue_92d23de19308d7aa92dded0aa381c917|sfx_keys|1|
|cue_4b50c096396be4ab90821344336e0d1b|sfx_error09|8|
|cue_43435085452c6ca94aa1ca4f5c66e284|sfx_crt_power_off|20|
|cue_ba2f3e35409925780842a5062a19c149|amb_boiler|20|
|cue_8d48b0b55f6198d05b02a66eaba3e20f|bg_old_wing_archive_hall|38|
|cue_2d859e203b0510f4c8f6271cd7912216|sfx_distant_page_turn|38|
|cue_44002398e50b0cf4e1c9c093c266efd4|sfx_glass|54|
|cue_2d5d816812391bb4523d7714e1f3facb|bg_gothic_clear_window|54|
|cue_e2d67a54b63abaafa2192a1efef01440|sfx_bell|68|
|cue_54b0a95237652f5002753cc6e416448f|sfx_capsule|68|
|cue_f9b139c75c5dc16f9c4a417647e80808|amb_boiler|68|
|cue_4517fc0b401fd64f2e2bec7df28915e0|bg_arch|68|

## ZIP 所有 31 個圖像與 21 個試聽檔的稽核

以下 hash 是 A ZIP 會員的原始位元，不是引擎素材的替代憑據。僅 exact 同 SHA 的 4 個圖像檔（3 個唯一素材）原有核准；其他不接入或沿用既有素材。MP3 為 A 排演轉碼，保留正式已核准 OGG 並按原 cue 觸發，不宣稱 MP3 同位元或重新核准。

|ZIP 會員|SHA-256|處置|
|---|---|---|
|art/archive_door.png|8918de2dd8b94b229f1cd4caf7e1c5d4ab0b935b8f3a31caf4e6b6c967dbd655|已核准同 SHA：bg_old_wing_archive_hall（序章 P38、P70–72）|
|art/attic.png|53bd92169875bd046379b73aea765a5cd9c7e376048e798552fd500ecda22e34|不替換；正式版保留此前核准閣樓燈景，ZIP 此圖不等同核准檔位元|
|art/aurelia_answer.png|5b239cd3420ce8508700bd948a4bd5335b8f806048ebc950bce5201fc3bb57c4|網頁灰階差分，不新增|
|art/aurelia_pause.png|c0ff59629d40a6195c2ee536b850cc2f19934c72c8b8a9ac1ac86549eba97a8b|網頁灰階差分，不新增|
|art/aurelia_soft.png|a688253a9a910f2ea324a70fce5ebfca413acda90b4cb1854ebdbdfe155af1bb|網頁灰階差分，不新增|
|art/aurelia_write.png|c8a7a936ca667f63c236d8a29976110e1787ae91f45864dae2402727c647187a|網頁灰階差分，不新增|
|art/bg_04b_room.png|f9fac5f09b9aacc9967318195db0c84c30e9638ca0faabffc203b0a58d00649e|未接入；舊 BG 01 既有清單需修正，P20 暗底保留|
|art/bg_corridor.png|429961147ed5f7c51da206630d74e2fbe044eca95e935ed5e7eaedbe8919dfc8|未接入；舊 BG 03 既有清單需修正，P21–37 暗底，P69 保持核准拱窗|
|art/catch.png|1ed1871392bcd34c17f261fe81ff0da50fd76606d1e514ecbbb8350fd36449d8|撞懷事件 CG 尚待審，不新增|
|art/cg_capsule.webp|b783c8437398a04de95291162c3a405007ebbcad3a24abbb02fe34f99e172af0|未接入；既有候選銅膠囊 CG 尚待審，P68 保留核准拱窗|
|art/cg_window.webp|e356b77cf72b8ef0abdeefcf9f135d0fd53d29a954643283d8c9154d81b4b82e|已核准同 SHA：bg_gothic_clear_window（序章 P54）|
|art/coat.png|2b7e6fbc9971637900361394734bfe0de1d1adfcb08cdcf35b6925dd92f7cffc|大衣／夜間事件畫面尚待審，不新增|
|art/contents.png|78a579759ab4430406d2e023edc913fbc3a22eaf12d8049066d954ab49fdab73|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/door.png|79595272a732a4d32cc56bff9cd573e230b8dc3d7440c0f0d8061b09c60e94fb|已核准同 SHA：bg_old_archive_door_night（第一章門前）|
|art/esther.png|f1d3b4260e5954e8f7165e988efc85e554e41038638d48ac111fcdda2ee9924d|倒影／特殊立繪候選，不自動替換正式素材|
|art/eyes.png|b72dd292da2ff7a1dcc6b0f17a7601c967f10dc9365f92f1fd3a551302d027e5|獨立特寫尚待審，不新增|
|art/glass.png|373fc1e0b7c877c88711227d999cfd1fbaba56d91e7911b992ecd047b366d00a|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/goodbye.png|00b8141c5f272a57643f23971c4b6864eaaea5c3c97ff205958ec366285f14c2|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/hair.png|4bcc6ca3f9849190e393d4e3fa4c2d6c1044309f9eb259c9089b231ea2b792ec|散髮事件 CG 尚待審，不新增|
|art/insert-10.png|72e3b304fc3eeb7782256da5c3742d2e015177b1446306cb9227b31381a2e4ad|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/insert-11.png|9a212ad8093508bc7fdfa7c2bc3bdf55791d0793ff5cb3d98b8737a68b918828|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/insert-8.png|f11818cfcac21e099fe9e5982ea2c61d0f231a341964c04048a5b087e9e38ee2|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/insert-9.png|16d56b4aa9b8bef4e36f53245bb3093000e1978fa469125fa9ee3ed6c736ba87|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/lead.png|f8781be039935d67fa8d23a409b2616e613156b5a018e4fac21a81f4e2e0138c|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/lens.png|f21e6d895343890e902ec1dddc66db0f4c4c257c40c67103ebd16eeef3fabb4e|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/nora_base.png|48c17ee45323b8c99e82fd6ed65c02dad96ab8977de854e082abfa2e32e86834|網頁灰階頭像衍生檔，不複製；保留既有核准 A04|
|art/nora_deadpan.png|8977718cdc4ddbd585b4295896e19f5c5e31b25c67134d3259b3357ae01d8d6a|網頁灰階差分，不新增|
|art/nora_noticed.png|5d8aaa882148905899a221e85ecf7ec918aea8b61824b1774dee487e33b032b4|網頁灰階差分，不新增|
|art/open.png|8918de2dd8b94b229f1cd4caf7e1c5d4ab0b935b8f3a31caf4e6b6c967dbd655|已核准同 SHA：bg_old_wing_archive_hall（第一章開門至撞懷前；撞懷 CG cue 清除）|
|art/tea.png|ba7417eef26e32fbcce0ffdda52586beb47f3ce892552e29790c026aceb7a9c5|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|art/wax.png|a0c81e21bab23c04771c7569d5917477807f987c4a9f36c315ed9a100c897424|A 網頁排演候選道具／插圖，不複製；待逐件核准|
|audio/alcohol_lamp_ignite.mp3|6529c6105cd33c47ba273a7d64c8aa97d643ac2f76c015894cd09fc41a994452|沿用核准 OGG 引擎 ID：sfx_alcohol_lamp_ignite|
|audio/amb_boiler.mp3|1ec07f0946a7b0c0a883fe568badc93e8283ba2765b5de3bd7c5f1ab8c0ae824|沿用核准 OGG 引擎 ID：amb_boiler|
|audio/amb_crt.mp3|7308f9a12a26e2d301b5501d91355597c6fc010bb6dfb4ad2a9a97e9862dfc8c|沿用核准 OGG 引擎 ID：amb_crt|
|audio/aurelia_soft_laugh.mp3|1f1ef0ee392a1f02874038a47b9f56a232e9c94e779fc208170e525afe8749c3|未核准；保留原稿笑意，無新聲音|
|audio/blueprint_unroll.mp3|7be224f7d9cb1c93037c2820e05b6c607816928a1d1ebf7801f2526fee503681|沿用核准 OGG 引擎 ID：sfx_blueprint_unroll|
|audio/boiler_and_rain.mp3|3b103743d2d61318975c81bb03b17a8b886fa685cac9fe8aa281d44d43458285|沿用核准 OGG 引擎 ID：amb_boiler_and_rain|
|audio/capsule_roll.mp3|e3d838e10f43c9db6274e49fe710473cd2d3fd311732ce43c2fbae076ebfd1e0|沿用核准 OGG 引擎 ID：sfx_capsule_roll|
|audio/distant_page_turn.mp3|e235cc08f7e5ac2b8227a8273910792f728a6fb680376bbc5947275ba85f0470|沿用核准 OGG 引擎 ID：sfx_distant_page_turn|
|audio/door_swing_sudden.mp3|9d61c6c6c7378e9ed2cf9f532b562600e5f920654b4bbb3a850ef189c133952c|沿用核准 OGG 引擎 ID：sfx_door_swing_sudden|
|audio/dorm_lock_click.mp3|61dca95625e985062fa5effe2f4797804fc0bd4400150bd024f39480610570e2|沿用核准 OGG 引擎 ID：sfx_dorm_lock_click|
|audio/rain_on_tin_roof.mp3|201c953227d079c7f041432f56ba914c6de75c049600bd5982860b50b4378feb|沿用核准 OGG 引擎 ID：amb_rain_on_tin_roof|
|audio/rain_soft_loop.mp3|ef0c057563117949b7da5cc208b4f473c36168c6053330902c24d8c27494a39b|沿用核准 OGG 引擎 ID：amb_rain_soft_loop|
|audio/sfx_bell.mp3|5a2a2c2d8c0aef93a1db053908839a686d7784e54366d0cd1b6271e0f8f38c34|沿用核准 OGG 引擎 ID：sfx_bell|
|audio/sfx_capsule.mp3|212d6ee99d14b9b01336850bc5ecec84ca3354c7c966fe7c9e571bf10833ba09|沿用核准 OGG 引擎 ID：sfx_capsule|
|audio/sfx_cup.mp3|8e2896a802a1407621c7f42f0490cda7b5acc320e2624c1a6ea1dfd6a41873d4|待核准；保留敬茶選項原文，不加聲音|
|audio/sfx_error09.mp3|c2ca8dd5610abacaf75026083e9f764766ce453a1991c09bbfe967d7510220fc|沿用核准 OGG 引擎 ID：sfx_error09|
|audio/sfx_glass.mp3|805ae5e679b972101f21232dfc5ba9a41ab151868fad7fb1b343add0bfaff39a|沿用核准 OGG 引擎 ID：sfx_glass|
|audio/sfx_keys.mp3|0190303e3571a8ac6eb6f1b335744379eca711193bd5917c6921c0cd4b5d877e|沿用核准 OGG 引擎 ID：sfx_keys|
|audio/sfx_tube.mp3|b4bb3e4318da4384d7b346f9420c7aec47cdda010b31a24f9ac01bed5ca4ef7a|待核准；不可拿 sfx_capsule 當同一聲源替換|
|audio/wax_scrape_and_twist.mp3|5a41ed43ec9c5306d47d95f3c55b0678b537852ec73b9df0c641a9676fcc6b76|沿用核准 OGG 引擎 ID：sfx_wax_scrape_and_twist|
|audio/wooden_stairs_creak.mp3|c044ddaf594602bc6ed3938cde4a4662149d9358d45fb804d633711db52eb007|沿用核准 OGG 引擎 ID：sfx_wooden_stairs_creak|

## 來源介面與特效參考檔雜湊

本次僅由程式重現設計，不執行或移植未知外部腳本及字型。

|ZIP 會員|SHA-256|
|---|---|
|story.js|ecd66060d8666eb1d8a47a38bc0a3fc831a76cb49d1541ff7209b9f817b9c54b|
|text-fx.js|8e2ff4077f8b777452049f8902b0df19c1c124538c0202e15db5a90be66ed635|
|player.js|d95e47a1e469b899d9301c52ebfb188fb301ac225472289d98f4878329f91fa2|
|ink.js|a448aae29002be51e60d4cc06bc3befc8a59d578814b33ce06abdb5aeef021fd|
|screen.css|ff2ed36b145fa37b6a141636dcaa694937ae56e6edd6ca5907ad86e3892df94d|
|README.md|afd7892b802136f1fc6cb8e3fd92add2091ff0085212763a1393c66a0902468e|
|tests/browser-results.txt|532a1b353cb2d754f80c5623e6284c6b6d4c65d36bfcb86736cf52102501cde2|
|tests/vfx-check.js|27909fa27cf3df376cd3d2d7e3c0c006226b3429894b12308b14b86041ee80a8|

## 驗收界線

已核對的 A 網頁六組尺寸、四分支、VFX 檢查為來源方紀錄；不等於本 Ren’Py 原生版已驗收。編譯靜態核對需 72 頁原文 hash、13 個已核准序章綁定實際呼叫、三個文本 VFX、選項冷白復原、雙聲道安全、回退／存讀／快轉及新命名空間。原生截圖、跨平台 SDK／解壓包驗收由 B 組 QA 補獨立證據。本文件不作正式發行批准。
