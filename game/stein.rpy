# 主場與說話者分開。這裡只切換試演，不改變 01 的劇情狀態。
default iwt_host = 0

# 主場框線保留為可重用的對話介面。
screen iwt_stein_frame():
    if iwt_host == 2:
        add Solid("#39b87e") pos (0, 180) xysize (1280, 4)
    elif iwt_host == 3:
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
