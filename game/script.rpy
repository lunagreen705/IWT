# I, Written Twice ｜ 寫了兩遍的我
# 閱讀與演出校對用。歷版試作在 renpy/，保留各自的儲存空間。
define config.name = "I, Written Twice"
define config.version = "0.5-study"
define config.screen_width = 1280
define config.screen_height = 720
define config.save_directory = "IWT-Reading-Study-01"
default preferences.text_cps = 14
default lamp_step = 1
default classmate_pose = 0
default sister_pose = 0

define iwt_voice = Character(None, screen="iwt_read")
define classmate_name = "同學"
define sister_name = "妹妹"
define classmate = Character(classmate_name, screen="lamp_say")
define sister = Character(sister_name, screen="lamp_say")
image lamp classroom = Transform("art/classroom.png", xysize=(1280, 720))
image iwt dark = Solid("#080909")

label main_menu:
    return

label start:
    scene iwt dark
    call screen iwt_index
    if _return == "read":
        call iwt_opening
    elif _return == "duo":
        call margins
    elif _return == "expressions":
        call screen iwt_expressions
    else:
        $ renpy.quit()
    jump start

screen iwt_index():
    modal True
    add "art/classroom.png" xysize (1280, 720)
    add Solid("#050606cc")
    vbox:
        pos (110, 98)
        spacing 14
        text "I, WRITTEN TWICE   /   IWT" font lamp_font size 21 color "#c1c4c1"
        text "寫了兩遍的我" font lamp_font size 55 color "#ffffff"
        null height 25
        for caption, result in (("01   開場獨白　／　試寫稿 01", "read"), ("02   頁邊　　　／　姊妹同場試演", "duo"), ("03   姊妹　　　／　八種表情", "expressions"), ("00   離開", "exit")):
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

screen iwt_read(who, what):
    text "IWT    /    OPENING    01" font lamp_font size 20 color "#aaaaaa" pos (130, 112)
    add Solid("#636563") pos (130, 166) xysize (1020, 1)
    window:
        id "window"
        pos (130, 205)
        xysize (1020, 315)
        padding (0, 0)
        margin (0, 0)
        background None
        text what:
            id "what"
            font lamp_font
            size 32
            xmaximum 1010
            line_spacing 12
            color "#ffffff"
            slow_cps 14
            language "unicode"
            outlines []
    textbutton "回目錄":
        pos (982, 569)
        text_font lamp_font
        text_size 21
        text_color "#c7c7c7"
        text_hover_color "#ffffff"
        action Jump("start")
    text "點擊或按空白鍵繼續" font lamp_font size 20 color "#adadad" pos (130, 577)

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
