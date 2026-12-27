# 兩側各自切換，使用與對話相同的立繪、灰階頭像和取景方式。
screen iwt_expressions():
    modal True
    default older = 0
    default younger = 0
    key "game_menu" action Return()

    add "art/classroom.png" xysize (1280, 720)
    add Solid("#07080a50")
    add lamp_actor("classmate", older) xpos 436 xanchor 0.5 ypos 8
    add lamp_actor("sister", younger) xpos 836 xanchor 0.5 ypos 79

    for x0, heading, actor_id, current, target in ((0, "02  維拉", "classmate", older, "older"), (1040, "03  米拉", "sister", younger, "younger")):
        fixed:
            xpos x0
            xysize (240, 720)
            add Solid("#080909f5")
            text heading xalign 0.5 ypos 14 font lamp_font size 27 color "#f5f4f1"
            add Solid("#d5d5d5") pos (51, 62) xysize (138, 138)
            add Solid("#0d0f10") pos (53, 64) xysize (134, 134)
            add lamp_portrait(actor_id, current) pos (53, 64)
            vbox:
                pos (15, 218)
                spacing 7
                for i, caption in enumerate(lamp_expressions):
                    textbutton ("%02d    %s" % (i + 1, caption)):
                        xysize (210, 51)
                        padding (0, 0)
                        background Solid("#e6e7e4" if current == i else "#212425")
                        hover_background Solid("#c4c8c8")
                        text_color ("#080909" if current == i else "#e6e7e4")
                        text_hover_color "#080909"
                        text_font lamp_font
                        text_size 23
                        text_xalign 0.5
                        text_yalign 0.5
                        action SetScreenVariable(target, i)
            text ("%02d  /  08" % (current + 1)) xalign 0.5 ypos 682 font lamp_font size 17 color "#999f9d"

    add Solid("#060707f5") pos (240, 644) xysize (800, 76)
    add Solid("#cacbca") pos (240, 644) xysize (800, 1)
    text "IWT   /   03     表情試看" pos (269, 667) font lamp_font size 21 color "#dbdfdc"
    hbox:
        pos (718, 656)
        spacing 12
        for title, task in (("重設", [SetScreenVariable("older", 0), SetScreenVariable("younger", 0)]), ("回目錄", Return())):
            textbutton title:
                xysize (142, 51)
                padding (0, 0)
                background Solid("#232626")
                hover_background Solid("#e4e7e6")
                text_font lamp_font
                text_size 22
                text_xalign 0.5
                text_yalign 0.5
                text_color "#f5f4f2"
                text_hover_color "#111313"
                action task
