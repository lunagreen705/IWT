# 1280 × 720。頭像與立繪共用同一張透明原稿。
define lamp_font = "fonts/NotoSansMonoCJKtc-Regular.otf"

init python:
    lamp_art = {
        "A": ("art/A.png", 258, 68, 462),
        "B": ("art/B.png", 219, 84, 460),
        "C": ("art/C.png", 305, 102, 465),
        "O": ("art/O.png", 246, 29, 440),
    }

    def lamp_portrait(key):
        source, x, y, side = lamp_art[key]
        tile = Transform(source, crop=(x, y, side, side))
        return Transform(tile, xysize=(134, 134), matrixcolor=SaturationMatrix(0.0))

    def lamp_actor(key, full):
        source = lamp_art[key][0]
        return Transform(source, xysize=(310, 465) if full else (456, 684))

screen lamp_study():
    $ actor_x = 368 if lamp_step in (2, 3, 4) else 625
    add lamp_actor(lamp_variant, lamp_full) xpos actor_x xanchor 0.5 ypos 67
    add Solid("#545454") pos (0, 0) xysize (1280, 55)
    hbox:
        pos (0, 0)
        spacing 1
        for key, title in (("A", "A 回眸"), ("B", "B 挑眉"), ("C", "C 銀杏"), ("O", "原版"), ("full", "全貌")):
            $ active = lamp_full if key == "full" else lamp_variant == key
            textbutton title:
                xysize (256 if key == "full" else 255, 54)
                padding (0, 0)
                text_font lamp_font
                text_size 23
                text_xalign 0.5
                text_yalign 0.5
                text_color ("#080808" if active else "#e5e5e5")
                text_hover_color ("#080808" if active else "#ffffff")
                background Solid("#ebebeb" if active else "#111111")
                hover_background Solid("#ffffff" if active else "#333333")
                action (ToggleVariable("lamp_full") if key == "full" else SetVariable("lamp_variant", key))

screen lamp_say(who, what):
    use lamp_study
    window:
        id "window"
        pos (0, 532)
        xysize (1280, 188)
        padding (0, 0)
        margin (0, 0)
        background Solid("#060707")
        fixed:
            add Solid("#e1e1e1") pos (0, 0) xysize (1280, 2)
            add Solid("#a0a0a0") pos (0, 5) xysize (1280, 1)
            add Solid("#c2c2c2") pos (36, 24) xysize (142, 142)
            add Solid("#080808") pos (37, 25) xysize (140, 140)
            add lamp_portrait(lamp_variant) pos (40, 28)
            add Solid("#e6e6e5") pos (208, 24) xysize (94, 36)
            text who:
                id "who"
                font lamp_font
                size 24
                color "#080808"
                outlines []
                align (0.0, 0.0)
                pos (231, 24)
            add Solid("#777777") pos (322, 42) xysize (795, 1)
            text ("%02d / 06" % lamp_step):
                pos (1140, 24)
                font lamp_font
                size 23
                color "#e1e1e1"
                outlines []
            text ">":
                pos (208, 78)
                font lamp_font
                size 32
                color "#aaaaaa"
                outlines []
            text what:
                id "what"
                pos (246, 78)
                xmaximum 971
                font lamp_font
                size 32
                slow_cps 14
                color "#ffffff"
                outlines []
                line_spacing 1
                language "unicode"

screen lamp_finish():
    modal True
    use lamp_study
    add Solid("#060707") pos (0, 532) xysize (1280, 188)
    add Solid("#dddddd") pos (0, 532) xysize (1280, 2)
    hbox:
        align (0.5, 0.90)
        spacing 32
        for caption, result in (("重讀", "again"), ("離開", "exit")):
            textbutton caption:
                padding (48, 12)
                text_font lamp_font
                text_size 29
                text_color "#f4f4f4"
                text_hover_color "#040404"
                background Solid("#222222")
                hover_background Solid("#eaeaea")
                action Return(result)
