# 《我也想知道》0.6 · 只在腳本指定的整句上顯色。圖集沒有烘入文字。
default iwt_motif = None
default iwt_location = "04-B"

init python:
    iwt_ink_colors = {"seek": "#A3E5C1", "rise": "#FFE383", "margin": "#FFCA80"}
    # 檔名、畫面左上角、單格寬高、欄數及張數。橫版以 1280 × 720 製作。
    iwt_sheets = {
        "seek": ("art/ink/seek.png", 170, 128, 1010, 452, 4, 28),
        "rise": ("art/ink/rise.png", 506, 116, 692, 466, 5, 26),
        "margin": ("art/ink/margin.png", 360, 584, 856, 136, 4, 32),
    }

    def iwt_ink_frame(st, at, motif):
        path, left, top, w, h, columns, count = iwt_sheets[motif]
        if not renpy.loadable(path):
            return Null(width=w, height=h), None
        index = min(int(st * 12), count - 1)
        bounds = ((index % columns) * w, (index // columns) * h, w, h)
        wait = None if index == count - 1 else (index + 1) / 12.0 - st
        return Transform(path, crop=bounds), wait

    def iwt_layout_text(what):
        if what and what.startswith("> ") and what.endswith("_") and not persistent.iwt_reduced:
            return what[:-1]  # 等提示打完才由 ctc 接手閃動。
        # 在進入對話系統前排版，讓逐字顯示、快轉和畫面共用同一段文字。
        if not what or not what.startswith("好奇" * 4 + "，"):
            return what
        if getattr(store, "iwt_motif", None) != "seek" or not persistent.iwt_geometry or persistent.iwt_reduced:
            return what
        parts = ["{size=54}"]
        for i, (cps, gap) in enumerate(((5, 65), (7, 33), (10, 11), (14, 0))):
            pair = what[2*i:2*i+2]
            speed = preferences.text_cps
            if speed:
                pair = "{cps=%d}%s{/cps}" % (max(1, round(cps * speed / 14)), pair)
            parts.append(pair)
            if gap:
                parts.append("{space=%d}" % gap)
        first, comma, last = what[9:].partition("，")
        parts.extend([what[8], "{/size}{vspace=80}", first, comma, "{vspace=18}", last])
        return "".join(parts)

    config.say_menu_text_filter = iwt_layout_text

screen iwt_ink(motif):
    $ sheet = iwt_sheets[motif]
    add DynamicDisplayable(iwt_ink_frame, motif) pos (sheet[1], sheet[2])
