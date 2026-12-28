# 只讀本次測試的實際截圖。取窗框內外兩側，避免半套圖或錯位的雙線蒙混過關。
init python:
    def iwt_check_sheet(view):
        import os
        import renpy.pygame as pygame
        path = os.path.join(config.basedir, "tests", "screenshots", "sheet_" + view + ".png")
        frame = pygame.image.load(path)

        # On llvmpipe the edges of two-pixel PNG strokes can blend with the
        # adjacent pixel by 1/8. The two fixture inks and line art stay distinct.
        tolerance = 34 if all(iwt_sheet_expected) else 3

        def check(x, y, expected):
            rgb = tuple(frame.get_at((83 + x, 210 + y)))[:3]
            if max(abs(a - b) for a, b in zip(rgb, expected)) > tolerance:
                raise AssertionError("W-17 %s (%d, %d) %r != %r" % (view, x, y, rgb, expected))

        def paper(x, y):
            grid = (x - 9) % 24 == 0 or (y - 10) % 24 == 0
            return (37, 48, 53) if grid else (16, 22, 25)

        # The shared strokes are dimmed by 0.41 in both mode.
        if all(iwt_sheet_expected):
            original = (248, 184, 144)
            common = {"old": original, "new": (164, 232, 240), "both": (59, 127, 135)}[view]
            guide = common
        else:
            original = (233, 238, 239)
            common = (121, 134, 140) if view == "both" else original
            guide = (137, 147, 153)
        for y in (49, 55, 237, 250):
            check(50, y, guide)
        for i in range(7):
            left = 85 + 144 * i
            ink = common if i != 4 else (None if view == "new" else original)
            for x in (left, left + 41, left + 82):
                for dx in (-1, 0, 1, 2):
                    check(x + dx, 100, ink if ink and dx in (0, 1) else paper(x + dx, 100))
            for y in (82, 123, 216, 221):
                for dy in (-1, 0, 1, 2):
                    check(left + 20, y + dy, ink if ink and dy in (0, 1) else paper(left + 20, y + dy))
        return True
