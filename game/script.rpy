# I Wonder, Too ｜ 我也想知道
# 閱讀與演出校對用。歷版試作在 renpy/，保留各自的儲存空間。
define config.name = "我也想知道 ／ I Wonder, Too"
define config.version = "0.7-study"
define config.screen_width = 1280
define config.screen_height = 720
define config.save_directory = "IWT-Reading-Study-01"
default preferences.text_cps = 14
default lamp_step = 1
default classmate_pose = 0
default sister_pose = 0

define iwt_voice = Character(None, screen="iwt_read")
define classmate_name = "維拉"
define sister_name = "米拉"

transform iwt_stein_blink:
    alpha 1.0
    linear 0.75 alpha 0.24
    linear 0.75 alpha 1.0
    repeat

# 文字顯示完畢才交給引擎顯示翻頁游標。
define iwt_stein_turn = ConditionSwitch("iwt_host == 2", At(Transform(Solid("#60db9f"), xysize=(43, 4)), iwt_stein_blink), "iwt_host == 3", Transform(Solid("#ee3f50"), xysize=(20, 20)), "True", Null())
define classmate = Character(classmate_name, screen="lamp_say", ctc=iwt_stein_turn)
define sister = Character(sister_name, screen="lamp_say", ctc=iwt_stein_turn)
image lamp classroom = Transform("art/classroom.png", xysize=(1280, 720))
image iwt dark = Solid("#080909")

label main_menu:
    return

label start:
    jump iwt_menu

label iwt_menu:
    scene iwt dark
    call screen iwt_index
    if _return == "read":
        jump iwt_opening
    elif _return == "duo":
        call margins
    elif _return == "expressions":
        call screen iwt_expressions
    else:
        $ renpy.quit()
    jump iwt_menu

screen iwt_index():
    modal True
    add "art/classroom.png" xysize (1280, 720)
    add Solid("#050606cc")
    use iwt_stein_selector
    vbox:
        pos (110, 98)
        spacing 14
        text "I WONDER, TOO   /   IWT" font lamp_font size 21 color "#c1c4c1"
        text "我也想知道" font lamp_font size 55 color "#ffffff"
        null height 16
        for caption, result in (("01   開場獨白　／　教務終端 04-B", "read"), ("02   頁邊　　　／　姊妹同場試演", "duo"), ("03   姊妹　　　／　八種表情", "expressions"), ("00   離開", "exit")):
            textbutton caption:
                xsize 700
                padding (18, 12)
                text_font lamp_font
                text_size 26
                text_color "#eeeeee"
                text_hover_color "#090909"
                background Solid("#101111")
                hover_background Solid("#ededed")
                action Return(result)

        null height 8
        textbutton ("顯色方式　／　" + ("點線面" if iwt_geometry else "純字色")):
            padding (18, 8)
            text_font lamp_font
            text_size 21
            text_color "#d6dbdb"
            text_hover_color "#ffffff"
            action ToggleVariable("iwt_geometry")


screen iwt_read(who, what):
    $ motif = iwt_motif if iwt_geometry else None
    $ terminal = iwt_motif == "terminal"
    $ positioned = motif in ("seek", "rise")
    $ left, top = (137, 274) if motif == "seek" else ((132, 375) if motif == "rise" else (128, 207))
    if not terminal:
        text ("IWT   /   OPENING   01     " + iwt_location) font lamp_font size 23 color "#b7bcbf" pos (84, 51)
        add Solid("#606467") pos (84, 100) xysize (1112, 1)
        text ">" font lamp_font size 30 color "#a1a9a6" pos (82, top + (22 if positioned else 2))
    if positioned:
        use iwt_ink(motif)
    window:
        id "window"
        pos (left, top)
        xysize (1040, 310)
        padding (0, 0)
        margin (0, 0)
        background None
        text iwt_layout_text(what, motif):
            id "what"
            font lamp_font
            size (54 if motif == "rise" else 32)
            xmaximum 1030
            line_spacing (0 if positioned else 12)
            color iwt_ink_colors.get(iwt_motif, "#ffffff")
            slow_cps 14
            language "unicode"
            outlines []
    textbutton "回目錄":
        pos (1040, 605)
        text_font lamp_font
        text_size 21
        text_color "#c7c7c7"
        text_hover_color "#ffffff"
        action Jump("iwt_menu")
    text "點擊或按空白鍵繼續" font lamp_font size 20 color "#adadad" pos (84, 613)


screen iwt_chapter_one():
    modal True
    add Solid("#080909")
    add "art/ink/clear-window.png" align (0.5, 0.32)
    text "第一章" font lamp_font size 34 color "#eeeeee" xalign 0.5 ypos 533
    textbutton "回目錄":
        xalign 0.5
        ypos 611
        text_font lamp_font
        text_size 21
        text_color "#c7c7c7"
        text_hover_color "#ffffff"
        action Return()
    key "dismiss" action Return()
    key "game_menu" action Return()


label margins:
    scene lamp classroom
    # 句次、姊姊表情、妹妹表情。0 為平常，1 為遮掩，2 為笑。
    $ lamp_step, classmate_pose, sister_pose = 1, 0, 0
    sister "姊，這本妳怎麼又借了一次？"

    $ lamp_step, classmate_pose, sister_pose = 2, 2, 0
    classmate "我在等回信。"

    $ lamp_step, classmate_pose, sister_pose = 3, 0, 0
    sister "……在書裡？"

    $ lamp_step, classmate_pose, sister_pose = 4, 0, 1
    classmate "有人在這裡寫了「胡說」。我就在旁邊問，哪裡胡說？"

    $ lamp_step, classmate_pose, sister_pose = 5, 1, 1
    sister "妳把書倒過來看。"

    $ lamp_step, classmate_pose, sister_pose = 6, 1, 0
    classmate "……寫這麼小，誰看得見啊？"

    $ lamp_step, classmate_pose, sister_pose = 7, 2, 2
    sister "{color=#FFCA80}那妳下次多留一點空白給我嘛。{/color}"
    return
