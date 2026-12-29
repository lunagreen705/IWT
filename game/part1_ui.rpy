# First Part rehearsal: independent from prototype save/trace progression.
init python:
    def iwt_part1_portrait(who):
        # Existing engine-approved A04 portraits only. Never identify the unknown speaker.
        key = {"埃斯特": "nora", "維拉": "vera", "米拉": "mila",
               "洛朗": "laurent", "基甸": "gideon", "奧蕾莉亞": "aurelia"}.get(who)
        return iwt_media("a05_engine_a04_portraits_" + key + "_base") if key else None

screen iwt_part1_say(who, what):
    # All authored paragraphs are shown in full without paging outside the script.
    add Solid("#11191c")
    add Solid("#57656d") pos (72, 102) xysize (1136, 1)
    text "第一部試讀    /    NARROW ISLANDS" pos (72, 28) size 18 color "#aeb9bb"
    text iwt_part1_title pos (72, 58) size 27 color "#e5e9e8"
    text ("敘事視角｜" + iwt_part1_view) xanchor 1.0 pos (1208, 32) size 18 color "#aeb9bb"
    $ portrait = iwt_part1_portrait(who)
    if portrait:
        add Transform(portrait, fit="contain", xysize=(160, 160)) pos (1040, 132)
    window:
        id "window"
        background Solid("#0c1114")
        pos (72, 140)
        xysize (948, 480)
        padding (40, 35)
        vbox:
            spacing 20
            if who is not None:
                text who id "who" size 25 color "#b4ded9"
            text what id "what" size 27 line_spacing 8
    text "CLICK / SPACE    繼續 · ESC    返回選單" pos (72, 665) size 18 color "#aeb9bb"

screen iwt_part1_choices(items):
    modal True
    add Solid("#11191c")
    text iwt_part1_title pos (72, 48) size 30 color "#e5e9e8"
    text ("敘事視角｜" + iwt_part1_view) pos (72, 90) size 20 color "#aeb9bb"
    vbox:
        pos (72, 160)
        spacing 25
        for index, item in enumerate(items):
            textbutton item.caption:
                id ("p1_choice_" + str(index))
                action item.action
                xsize 1136
                yminimum 130
                padding (28, 20)
                background Solid("#27373b")
                hover_background Solid("#435b61")
                text_font lamp_font
                text_size 25
                text_color "#e5e9e8"
