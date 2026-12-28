# 由 writing/opening-04-b.txt 產生。修改原稿後請執行 python3 tools/build_opening.py。
label iwt_opening:
    $ iwt_motif = None

    $ iwt_location = "04-B"
    $ iwt_enter("op01_terminal")
    # （純黑畫面。單色游標在左上角規律閃爍，伴隨陰極射線管的微弱電流聲。）
    $ save_name = "開場 01 ／ " + iwt_location
    $ iwt_motif = "terminal"
    $ iwt_set_page(1)
label iwt_page_01:
    iwt_voice "> 國立高等工業預科學院｜中央教務終端 04-B\n> 項目：寄宿生學期分流志願填報\n> 請依標準清單輸入您的預計去向：_"
    $ iwt_motif = None
    # （鍵盤敲擊聲停了下來。）
    $ save_name = "開場 02 ／ " + iwt_location
    $ iwt_set_page(2)
label iwt_page_02:
    iwt_voice "游標在螢幕上跳舞著。"
    $ save_name = "開場 03 ／ " + iwt_location
    $ iwt_set_page(3)
label iwt_page_03:
    iwt_voice "我憤恨地盯著那行工整的提示字，把剛才敲到一半的按期升學四個字全數刪掉。"
    $ save_name = "開場 04 ／ " + iwt_location
    $ iwt_set_page(4)
label iwt_page_04:
    iwt_voice "不是我對畢業或升學有什麼深仇大恨。"
    $ save_name = "開場 05 ／ " + iwt_location
    $ iwt_set_page(5)
label iwt_page_05:
    iwt_voice "我是說，這座寄宿學院裡，每到學期末，就有幾百個和我差不多大的人輪流坐進這間機房，把幾乎完全一致的詞彙填進同一個方格，再聽著頭頂的銅製氣送筒把單據抽走、歸檔、壓成一串誰也不會再翻開的編號。"
    $ save_name = "開場 06 ／ " + iwt_location
    $ iwt_set_page(6)
label iwt_page_06:
    iwt_voice "呵呵。"
    $ save_name = "開場 07 ／ " + iwt_location
    $ iwt_set_page(7)
label iwt_page_07:
    iwt_voice "我稍微傾身，對著那欄空白敲進三個系統手冊裡明文禁止的字元，按下確認鍵。"
    # （短促的蜂鳴警報聲。）
    $ iwt_enter("op01_error09")
    $ save_name = "開場 08 ／ " + iwt_location
    $ iwt_motif = "terminal"
    $ iwt_set_page(8)
label iwt_page_08:
    iwt_voice "> 錯誤代碼 09：輸入內容超出適宜範圍。"
    $ iwt_motif = None
    $ save_name = "開場 09 ／ " + iwt_location
    $ iwt_set_page(9)
label iwt_page_09:
    iwt_voice "很好。"
    $ save_name = "開場 10 ／ " + iwt_location
    $ iwt_set_page(10)
label iwt_page_10:
    iwt_voice "這台機器至少現在有趣多了，反應比指導教授誠實得多。"
    $ save_name = "開場 11 ／ " + iwt_location
    $ iwt_set_page(11)
label iwt_page_11:
    iwt_voice "說起來，我對大家公認的好東西向來反應遲鈍。"
    $ save_name = "開場 12 ／ " + iwt_location
    $ iwt_set_page(12)
label iwt_page_12:
    iwt_voice "不會出錯的穿搭、滿分的修業規劃、全校都在排隊借閱的熱門名作。"
    $ save_name = "開場 13 ／ " + iwt_location
    $ iwt_set_page(13)
label iwt_page_13:
    iwt_voice "呃，你知道的。"
    $ save_name = "開場 14 ／ " + iwt_location
    $ iwt_set_page(14)
label iwt_page_14:
    iwt_voice "我面對這些修剪得太整齊的東西，通常連敷衍的點頭都演不出來。"
    $ save_name = "開場 15 ／ " + iwt_location
    $ iwt_set_page(15)
label iwt_page_15:
    iwt_voice "真要逼我跟著稱讚兩句，大概還沒張口，臉上的表情就先替我把實話交代完畢了。"
    $ save_name = "開場 16 ／ " + iwt_location
    $ iwt_set_page(16)
label iwt_page_16:
    iwt_voice "真正會讓我停下腳步的，總是那些沒對齊的地方。"
    $ save_name = "開場 17 ／ " + iwt_location
    $ iwt_set_page(17)
label iwt_page_17:
    iwt_voice "我一直覺得，所謂品味，從來不是從目錄裡挑出最昂貴、最穩妥的那一項。"
    $ save_name = "開場 18 ／ " + iwt_location
    $ iwt_set_page(18)
label iwt_page_18:
    iwt_voice "而是整間屋子裡的人都在稱讚暖氣開得正好，你卻聞到了牆角縫隙裡鑽進來的那陣冷風。"
    $ save_name = "開場 19 ／ " + iwt_location
    $ iwt_set_page(19)
label iwt_page_19:
    iwt_voice "……"

    $ iwt_location = "舊終端機室"
    $ iwt_enter("op02_room")
    # （螢幕熄滅，玻璃面短暫映出模糊輪廓。鏡頭拉開，切入黃昏後的舊終端機室與高聳石造長廊。低飽和灰藍與鐵鏽色的建築裡，暖黃檯燈照亮桌面一角；窗外鍋爐煙囪緩緩吐出白霧，頭頂的氣送筒傳來沉悶撞擊聲。）
    $ save_name = "開場 20 ／ " + iwt_location
    $ iwt_set_page(20)
label iwt_page_20:
    iwt_voice "關掉終端機，我把宿舍的黃銅鑰匙塞回口袋，推門走進長廊。"
    $ save_name = "開場 21 ／ " + iwt_location
    $ iwt_set_page(21)
label iwt_page_21:
    iwt_voice "地下室的鍋爐正好開始晚間降壓，低沉的震動順著石磚一路傳到鞋底。"
    $ save_name = "開場 22 ／ " + iwt_location
    $ iwt_set_page(22)
label iwt_page_22:
    iwt_voice "有時候我會站在走廊轉角，隔著蒙塵的玻璃看著外頭的鐵管、煙囪，以及煙囪上方灰沉沉的天空，忍不住冒出一個不太合時宜的念頭。"
    $ save_name = "開場 23 ／ " + iwt_location
    $ iwt_set_page(23)
label iwt_page_23:
    iwt_voice "不管是這座靠齒輪與鐘聲運轉的學院，還是更外頭那個連回音都傳不過去的宇宙，對我們這群人在底下折騰些什麼，顯然毫無興趣。"
    $ save_name = "開場 24 ／ " + iwt_location
    $ iwt_set_page(24)
label iwt_page_24:
    iwt_voice "有人為了弄明白一個連名字都叫不出來的小問題，把自己關在角落裡耗掉幾年、甚至大半輩子，最後把前途攪得一團糟，連原來的路都找不著。"
    $ save_name = "開場 25 ／ " + iwt_location
    $ iwt_set_page(25)
label iwt_page_25:
    iwt_voice "外頭的天空不會因此多亮半分，明天清晨的早課鐘聲也不會為了誰慢下一秒。"
    $ save_name = "開場 26 ／ " + iwt_location
    $ iwt_set_page(26)
label iwt_page_26:
    iwt_voice "說穿了，就是一場明知沒有真理的遠行。"
    $ save_name = "開場 27 ／ " + iwt_location
    $ iwt_set_page(27)
label iwt_page_27:
    iwt_voice "實在殘忍。"
    $ save_name = "開場 28 ／ " + iwt_location
    $ iwt_motif = "rise"
    $ iwt_set_page(28)
label iwt_page_28:
    iwt_voice "但我卻如此欣喜。"
    $ iwt_motif = None
    $ save_name = "開場 29 ／ " + iwt_location
    $ iwt_set_page(29)
label iwt_page_29:
    iwt_voice "每次想到這裡，反而有點想笑。"
    $ save_name = "開場 30 ／ " + iwt_location
    $ iwt_set_page(30)
label iwt_page_30:
    iwt_voice "如果這幾千年來，人類折騰了這麼多毫無勝算的事，宇宙本身紋絲不動，那唯一被悄悄改寫的，大概也就只剩下人類自己了吧。"
    $ save_name = "開場 31 ／ " + iwt_location
    $ iwt_set_page(31)
label iwt_page_31:
    iwt_voice "我總在猜，歷史上第一個發現某種無用之美的人，當時心裡都在想些什麼。"
    $ save_name = "開場 32 ／ " + iwt_location
    $ iwt_set_page(32)
label iwt_page_32:
    iwt_voice "周圍所有人都在計算分流成績、挑揀最安穩的出路，只有他一個人盯著牆角某塊無人問津的東西出神。"
    $ save_name = "開場 33 ／ " + iwt_location
    $ iwt_set_page(33)
label iwt_page_33:
    iwt_voice "在第二個人也走過去點頭以前，他大概每天都在懷疑自己是不是發燒了，或者乾脆是腦袋壞了。"
    $ save_name = "開場 34 ／ " + iwt_location
    $ iwt_set_page(34)
label iwt_page_34:
    iwt_voice "我想當那個開頭的人。"
    $ save_name = "開場 35 ／ " + iwt_location
    $ iwt_set_page(35)
label iwt_page_35:
    iwt_voice "不過，如果哪天剛好被我撞見了。"
    $ save_name = "開場 36 ／ " + iwt_location
    $ iwt_set_page(36)
label iwt_page_36:
    iwt_voice "我也很樂意搬張椅子坐到旁邊，當那第二個點頭的人。"
    $ save_name = "開場 37 ／ " + iwt_location
    $ iwt_set_page(37)
label iwt_page_37:
    iwt_voice "……"

    $ iwt_location = "舊校舍長廊"
    $ iwt_enter("op03_corridor")
    # （鏡頭緩慢推進，經過半掩的舊書庫木門、堆滿廢棄講義的轉角長椅與老舊壁燈。遠處傳來零碎的翻頁聲。）
    $ save_name = "開場 38 ／ " + iwt_location
    $ iwt_set_page(38)
label iwt_page_38:
    iwt_voice "話說回來，要在這座規矩森嚴的寄宿學院裡找那樣的人，比想像中容易得多。"
    $ save_name = "開場 39 ／ " + iwt_location
    $ iwt_set_page(39)
label iwt_page_39:
    iwt_voice "只要別盯著那些忙著修補履歷的優等生，往沒人願意多待的舊校區看一眼就行了。"
    $ save_name = "開場 40 ／ " + iwt_location
    $ iwt_set_page(40)
label iwt_page_40:
    iwt_voice "不論是同級生、留校好幾年的重讀者，還是躲在檔案室後頭的怪人，總會有幾個把自己鎖進單一念頭裡、怎麼拉都拉不出來的傢伙。"
    $ save_name = "開場 41 ／ " + iwt_location
    $ iwt_set_page(41)
label iwt_page_41:
    iwt_voice "大家避開他們，覺得跟這種人聊天太費力，不管起頭談什麼，三句不到就會繞回他們腦子裡那件小得不能再小的執念上。"
    $ save_name = "開場 42 ／ " + iwt_location
    $ iwt_set_page(42)
label iwt_page_42:
    iwt_voice "偏偏到了這個階段，我的興致才剛被勾起來。"
    $ save_name = "開場 43 ／ " + iwt_location
    $ iwt_set_page(43)
label iwt_page_43:
    iwt_voice "我喜歡觀察他們，把他們袖口的磨損、借閱卡上的日期，以及說漏嘴的半句話串在一起，順藤摸瓜摸到他們藏得最深的那條底線。"
    $ save_name = "開場 44 ／ " + iwt_location
    $ iwt_set_page(44)
label iwt_page_44:
    iwt_voice "有時候，我還會故意往那條線旁邊輕輕踩上一腳。"
    $ save_name = "開場 45 ／ " + iwt_location
    $ iwt_set_page(45)
label iwt_page_45:
    iwt_voice "不是為了惹人討厭。"
    $ save_name = "開場 46 ／ " + iwt_location
    $ iwt_set_page(46)
label iwt_page_46:
    iwt_voice "我只是真心好奇。"
    $ save_name = "開場 47 ／ " + iwt_location
    $ iwt_motif = "seek"
    $ iwt_set_page(47)
label iwt_page_47:
    iwt_voice "好奇好奇好奇好奇，為什麼有些人能把自我的世界，從裡面變出多少我從沒見過的風景。"
    $ iwt_motif = None
    $ save_name = "開場 48 ／ " + iwt_location
    $ iwt_set_page(48)
label iwt_page_48:
    iwt_voice "奇怪的是，哪怕我問出的問題再怎麼不合時宜，這些平時防備心重得要命的傢伙，大多也不太對我動氣。"
    $ save_name = "開場 49 ／ " + iwt_location
    $ iwt_set_page(49)
label iwt_page_49:
    iwt_voice "大概是因為我不會撒謊吧。"
    $ save_name = "開場 50 ／ " + iwt_location
    $ iwt_set_page(50)
label iwt_page_50:
    iwt_voice "當我說你剛才那個說法挺有意思的，那就是真的有意思。"
    $ save_name = "開場 51 ／ " + iwt_location
    $ iwt_set_page(51)
label iwt_page_51:
    iwt_voice "哈。"
    $ save_name = "開場 52 ／ " + iwt_location
    $ iwt_set_page(52)
label iwt_page_52:
    iwt_voice "面對不合拍的人，我連多待一秒都嫌浪費；可一旦遇上真正讓我欣賞的對象，我總是把話說得太直接，防備卸得太快，快到連自己都來備忘。"
    $ save_name = "開場 53 ／ " + iwt_location
    $ iwt_set_page(53)
label iwt_page_53:
    iwt_voice "……"

    $ iwt_location = "拱窗"
    $ iwt_enter("op04_window")
    # （主角停在舊翼長廊盡頭的高大拱窗前。鍋爐轟鳴與遠處雜音驟然抽空，只剩清脆的一聲玻璃輕響。寫實石牆淡入深黑，畫面轉為莊嚴對稱的哥德式彩繪玻璃構圖——細密的黑色鉛條勾勒出繁複的聖像紋飾，所有窗格內部卻是一片純粹的透明無色。清冷的暮光毫無阻礙地穿過空窗，落在大廳石地上。）
    $ save_name = "開場 54 ／ " + iwt_location
    $ iwt_set_page(54)
label iwt_page_54:
    iwt_voice "我站在這扇空窗底下。"
    $ save_name = "開場 55 ／ " + iwt_location
    $ iwt_set_page(55)
label iwt_page_55:
    iwt_voice "多數人都會替自己挑好一種標準顏色，我卻討厭任何人替我決定該長成什麼模樣。"
    $ save_name = "開場 56 ／ " + iwt_location
    $ iwt_set_page(56)
label iwt_page_56:
    iwt_voice "所以直到今天，這塊玻璃上連半點多餘的顏料都沒沾過。"
    $ save_name = "開場 57 ／ " + iwt_location
    $ iwt_set_page(57)
label iwt_page_57:
    iwt_voice "只是我有個不算缺點、卻也不太好解釋的毛病。"
    $ save_name = "開場 58 ／ " + iwt_location
    $ iwt_set_page(58)
label iwt_page_58:
    iwt_voice "每當我靠近一個讓我覺得迷人的人，我總會不知不覺把對方身上那些古怪的小習慣接過來試試看。"
    $ save_name = "開場 59 ／ " + iwt_location
    $ iwt_set_page(59)
label iwt_page_59:
    iwt_voice "一開始只是覺得好玩，想借對方的眼睛看看這個世界到底藏著什麼我漏掉的細節。"
    $ save_name = "開場 60 ／ " + iwt_location
    $ iwt_set_page(60)
label iwt_page_60:
    iwt_voice "試著試著，有些痕跡就留了下來。"
    $ save_name = "開場 61 ／ " + iwt_location
    $ iwt_set_page(61)
label iwt_page_61:
    iwt_voice "留到後來，連我自己都分不清，那究竟是對方走過時落在這裡的印子，還是哪一天開始，早就被我當成了自己的東西。"
    $ save_name = "開場 62 ／ " + iwt_location
    $ iwt_set_page(62)
label iwt_page_62:
    iwt_voice "我低頭看著腳邊那片還沒染上顏色的冷光，忽然冒出一個沒什麼用處的念頭。"
    $ save_name = "開場 63 ／ " + iwt_location
    $ iwt_set_page(63)
label iwt_page_63:
    iwt_voice "假使有一天，這扇原本透明的窗戶上，每一格都被別人的顏色填滿了。"
    $ save_name = "開場 64 ／ " + iwt_location
    $ iwt_set_page(64)
label iwt_page_64:
    iwt_voice "就算那些人後來各自轉身離開，顏色依然好好地留在鉛條裡，一塊也沒褪掉。"
    $ save_name = "開場 65 ／ " + iwt_location
    $ iwt_set_page(65)
label iwt_page_65:
    iwt_voice "那麼，當外頭的光穿過這扇窗戶、落在地上的時候。"
    $ save_name = "開場 66 ／ " + iwt_location
    $ iwt_set_page(66)
label iwt_page_66:
    iwt_voice "這道光，究竟屬於誰呢？"
    $ save_name = "開場 67 ／ " + iwt_location
    $ iwt_set_page(67)
label iwt_page_67:
    iwt_voice "……"

    $ iwt_location = "長廊"
    $ iwt_enter("op05_return")
    # （遠處傳來宿舍熄燈前十分鐘的預備鐘聲，頭頂氣送筒咚地落下一枚銅質膠囊。鍋爐的低鳴與灰冷空氣湧回耳邊，拱窗恢復成普通的蒙塵玻璃。）
    $ save_name = "開場 68 ／ " + iwt_location
    $ iwt_set_page(68)
label iwt_page_68:
    iwt_voice "還沒開始上色，就先替以後操心，這聽起來確實有點蠢。"
    $ save_name = "開場 69 ／ " + iwt_location
    $ iwt_set_page(69)
label iwt_page_69:
    iwt_voice "晚風從沒關緊的窗縫鑽了進來，帶著舊紙、鐵鏽，還有一股說不上來、我從前沒聞過的新鮮冷空氣。"
    $ save_name = "開場 70 ／ " + iwt_location
    $ iwt_set_page(70)
label iwt_page_70:
    iwt_voice "我把背包往肩上提了提，沒有轉回宿舍，而是朝著那道燈光迎了過去。"
    $ save_name = "開場 71 ／ " + iwt_location
    $ iwt_set_page(71)
label iwt_page_71:
    iwt_voice "反正距離鎖門還有十分鐘。"
    $ save_name = "開場 72 ／ " + iwt_location
    $ iwt_set_page(72)
label iwt_page_72:
    iwt_voice "那麼今天晚上，會先踩到哪位親愛的地雷呢？"
    # （開場白結束／畫面淡出，進入第一章彩繪玻璃扉頁）
    $ iwt_enter(None)
    $ iwt_page = 0
    $ iwt_timepoint('扉頁')
    $ iwt_remember('opening', 'window_card')
    $ preferences.afm_enable = False
    $ renpy.stop_skipping()
label iwt_resume_chapter:
    $ save_name = "第一章 ／ 扉頁"
    scene iwt dark
    if not persistent.iwt_reduced:
        with fade
    call screen iwt_chapter_one
    if _return == "day":
        jump iwt_day
    return

# 僅供排演台取用。台詞仍只從 04-B 生成。
init python:
    iwt_page_index = {
        1: ('04-B', 'op01_terminal', 'terminal', '> 國立高等工業預科學院｜中央教務終端 04-B'),
        2: ('04-B', 'op01_terminal', None, '游標在螢幕上跳舞著。'),
        3: ('04-B', 'op01_terminal', None, '我憤恨地盯著那行工整的提示字，把剛才敲到一半的按期升學四個字'),
        4: ('04-B', 'op01_terminal', None, '不是我對畢業或升學有什麼深仇大恨。'),
        5: ('04-B', 'op01_terminal', None, '我是說，這座寄宿學院裡，每到學期末，就有幾百個和我差不多大的'),
        6: ('04-B', 'op01_terminal', None, '呵呵。'),
        7: ('04-B', 'op01_terminal', None, '我稍微傾身，對著那欄空白敲進三個系統手冊裡明文禁止的字元，按'),
        8: ('04-B', 'op01_error09', 'terminal', '> 錯誤代碼 09：輸入內容超出適宜範圍。'),
        9: ('04-B', 'op01_error09', None, '很好。'),
        10: ('04-B', 'op01_error09', None, '這台機器至少現在有趣多了，反應比指導教授誠實得多。'),
        11: ('04-B', 'op01_error09', None, '說起來，我對大家公認的好東西向來反應遲鈍。'),
        12: ('04-B', 'op01_error09', None, '不會出錯的穿搭、滿分的修業規劃、全校都在排隊借閱的熱門名作。'),
        13: ('04-B', 'op01_error09', None, '呃，你知道的。'),
        14: ('04-B', 'op01_error09', None, '我面對這些修剪得太整齊的東西，通常連敷衍的點頭都演不出來。'),
        15: ('04-B', 'op01_error09', None, '真要逼我跟著稱讚兩句，大概還沒張口，臉上的表情就先替我把實話'),
        16: ('04-B', 'op01_error09', None, '真正會讓我停下腳步的，總是那些沒對齊的地方。'),
        17: ('04-B', 'op01_error09', None, '我一直覺得，所謂品味，從來不是從目錄裡挑出最昂貴、最穩妥的那'),
        18: ('04-B', 'op01_error09', None, '而是整間屋子裡的人都在稱讚暖氣開得正好，你卻聞到了牆角縫隙裡'),
        19: ('04-B', 'op01_error09', None, '……'),
        20: ('舊終端機室', 'op02_room', None, '關掉終端機，我把宿舍的黃銅鑰匙塞回口袋，推門走進長廊。'),
        21: ('舊終端機室', 'op02_room', None, '地下室的鍋爐正好開始晚間降壓，低沉的震動順著石磚一路傳到鞋底'),
        22: ('舊終端機室', 'op02_room', None, '有時候我會站在走廊轉角，隔著蒙塵的玻璃看著外頭的鐵管、煙囪，'),
        23: ('舊終端機室', 'op02_room', None, '不管是這座靠齒輪與鐘聲運轉的學院，還是更外頭那個連回音都傳不'),
        24: ('舊終端機室', 'op02_room', None, '有人為了弄明白一個連名字都叫不出來的小問題，把自己關在角落裡'),
        25: ('舊終端機室', 'op02_room', None, '外頭的天空不會因此多亮半分，明天清晨的早課鐘聲也不會為了誰慢'),
        26: ('舊終端機室', 'op02_room', None, '說穿了，就是一場明知沒有真理的遠行。'),
        27: ('舊終端機室', 'op02_room', None, '實在殘忍。'),
        28: ('舊終端機室', 'op02_room', 'rise', '但我卻如此欣喜。'),
        29: ('舊終端機室', 'op02_room', None, '每次想到這裡，反而有點想笑。'),
        30: ('舊終端機室', 'op02_room', None, '如果這幾千年來，人類折騰了這麼多毫無勝算的事，宇宙本身紋絲不'),
        31: ('舊終端機室', 'op02_room', None, '我總在猜，歷史上第一個發現某種無用之美的人，當時心裡都在想些'),
        32: ('舊終端機室', 'op02_room', None, '周圍所有人都在計算分流成績、挑揀最安穩的出路，只有他一個人盯'),
        33: ('舊終端機室', 'op02_room', None, '在第二個人也走過去點頭以前，他大概每天都在懷疑自己是不是發燒'),
        34: ('舊終端機室', 'op02_room', None, '我想當那個開頭的人。'),
        35: ('舊終端機室', 'op02_room', None, '不過，如果哪天剛好被我撞見了。'),
        36: ('舊終端機室', 'op02_room', None, '我也很樂意搬張椅子坐到旁邊，當那第二個點頭的人。'),
        37: ('舊終端機室', 'op02_room', None, '……'),
        38: ('舊校舍長廊', 'op03_corridor', None, '話說回來，要在這座規矩森嚴的寄宿學院裡找那樣的人，比想像中容'),
        39: ('舊校舍長廊', 'op03_corridor', None, '只要別盯著那些忙著修補履歷的優等生，往沒人願意多待的舊校區看'),
        40: ('舊校舍長廊', 'op03_corridor', None, '不論是同級生、留校好幾年的重讀者，還是躲在檔案室後頭的怪人，'),
        41: ('舊校舍長廊', 'op03_corridor', None, '大家避開他們，覺得跟這種人聊天太費力，不管起頭談什麼，三句不'),
        42: ('舊校舍長廊', 'op03_corridor', None, '偏偏到了這個階段，我的興致才剛被勾起來。'),
        43: ('舊校舍長廊', 'op03_corridor', None, '我喜歡觀察他們，把他們袖口的磨損、借閱卡上的日期，以及說漏嘴'),
        44: ('舊校舍長廊', 'op03_corridor', None, '有時候，我還會故意往那條線旁邊輕輕踩上一腳。'),
        45: ('舊校舍長廊', 'op03_corridor', None, '不是為了惹人討厭。'),
        46: ('舊校舍長廊', 'op03_corridor', None, '我只是真心好奇。'),
        47: ('舊校舍長廊', 'op03_corridor', 'seek', '好奇好奇好奇好奇，為什麼有些人能把自我的世界，從裡面變出多少'),
        48: ('舊校舍長廊', 'op03_corridor', None, '奇怪的是，哪怕我問出的問題再怎麼不合時宜，這些平時防備心重得'),
        49: ('舊校舍長廊', 'op03_corridor', None, '大概是因為我不會撒謊吧。'),
        50: ('舊校舍長廊', 'op03_corridor', None, '當我說你剛才那個說法挺有意思的，那就是真的有意思。'),
        51: ('舊校舍長廊', 'op03_corridor', None, '哈。'),
        52: ('舊校舍長廊', 'op03_corridor', None, '面對不合拍的人，我連多待一秒都嫌浪費；可一旦遇上真正讓我欣賞'),
        53: ('舊校舍長廊', 'op03_corridor', None, '……'),
        54: ('拱窗', 'op04_window', None, '我站在這扇空窗底下。'),
        55: ('拱窗', 'op04_window', None, '多數人都會替自己挑好一種標準顏色，我卻討厭任何人替我決定該長'),
        56: ('拱窗', 'op04_window', None, '所以直到今天，這塊玻璃上連半點多餘的顏料都沒沾過。'),
        57: ('拱窗', 'op04_window', None, '只是我有個不算缺點、卻也不太好解釋的毛病。'),
        58: ('拱窗', 'op04_window', None, '每當我靠近一個讓我覺得迷人的人，我總會不知不覺把對方身上那些'),
        59: ('拱窗', 'op04_window', None, '一開始只是覺得好玩，想借對方的眼睛看看這個世界到底藏著什麼我'),
        60: ('拱窗', 'op04_window', None, '試著試著，有些痕跡就留了下來。'),
        61: ('拱窗', 'op04_window', None, '留到後來，連我自己都分不清，那究竟是對方走過時落在這裡的印子'),
        62: ('拱窗', 'op04_window', None, '我低頭看著腳邊那片還沒染上顏色的冷光，忽然冒出一個沒什麼用處'),
        63: ('拱窗', 'op04_window', None, '假使有一天，這扇原本透明的窗戶上，每一格都被別人的顏色填滿了'),
        64: ('拱窗', 'op04_window', None, '就算那些人後來各自轉身離開，顏色依然好好地留在鉛條裡，一塊也'),
        65: ('拱窗', 'op04_window', None, '那麼，當外頭的光穿過這扇窗戶、落在地上的時候。'),
        66: ('拱窗', 'op04_window', None, '這道光，究竟屬於誰呢？'),
        67: ('拱窗', 'op04_window', None, '……'),
        68: ('長廊', 'op05_return', None, '還沒開始上色，就先替以後操心，這聽起來確實有點蠢。'),
        69: ('長廊', 'op05_return', None, '晚風從沒關緊的窗縫鑽了進來，帶著舊紙、鐵鏽，還有一股說不上來'),
        70: ('長廊', 'op05_return', None, '我把背包往肩上提了提，沒有轉回宿舍，而是朝著那道燈光迎了過去'),
        71: ('長廊', 'op05_return', None, '反正距離鎖門還有十分鐘。'),
        72: ('長廊', 'op05_return', None, '那麼今天晚上，會先踩到哪位親愛的地雷呢？'),
    }
