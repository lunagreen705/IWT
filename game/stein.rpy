# 主場與說話者分開。這裡只切換試演，不改變 01 的劇情狀態。
default iwt_host = 0

screen iwt_stein_selector():
    vbox:
        pos (880, 288)
        spacing 12
        text "頁邊　／　主場" font lamp_font size 23 color "#eeeeee"
        for num, title in ((0, "原版"), (2, "02　維拉"), (3, "03　米拉")):
            textbutton title:
                xysize (251, 53)
                padding (16, 5)
                text_font lamp_font
                text_size 23
                text_color ("#090a0a" if iwt_host == num else "#dfe1df")
                text_hover_color "#090a0a"
                background Solid("#e8e9e5" if iwt_host == num else "#101111")
                hover_background Solid("#c1c6c7")
                action SetVariable("iwt_host", num)


# 加在對話窗的最上層，避免第七句的琥珀色圖集遮住底線。
screen iwt_stein_frame():
    if iwt_host == 2:
        add Solid("#39b87e") pos (0, 180) xysize (1280, 4)
    elif iwt_host == 3:
        # 〈頁邊〉沒有自動試震。網頁提供獨立測試鍵。
        for inset, weight, shade in ((2, 6, "#8e2033"), (12, 2, "#c33848")):
            for y in (inset, 188 - inset - weight):
                add Solid(shade) pos (inset, y) xysize (1280 - 2 * inset, weight)
            for x in (inset, 1280 - inset - weight):
                add Solid(shade) pos (x, inset) xysize (weight, 188 - 2 * inset)
        for x in (11, 1269):
            for y in (11, 177):
                add Solid("#9e2138") pos (x - 10, y - 10) xysize (20, 20)
                add Solid("#21090e") pos (x - 6, y - 6) xysize (12, 12)
                add Solid("#f0535a") pos (x - 3, y - 3) xysize (6, 6)
