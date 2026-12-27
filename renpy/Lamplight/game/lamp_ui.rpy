# 1280 × 720，黑白終端機。每張頭像由同一張 3 × 2 表情表擷取。
define lamp_font = "fonts/NotoSansMonoCJKtc-Regular.otf"

init python:
    def lamp_portrait(index):
        x = (index % 3) * 512 + 6
        y = (index // 3) * 512 + 6
        tile = Crop((x, y, 500, 500), "art/expressions.png")
        return Transform(tile, xysize=(134, 134), matrixcolor=SaturationMatrix(0.0))

screen lamp_say(who, what):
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
            add lamp_portrait(lamp_face) pos (40, 28)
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
