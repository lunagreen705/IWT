# 所有色片依 tools/build_ink.cjs 的無色窗定位，繪在鉛條下方。
# 只讀當下存檔的留痕。主場游標、情緒與六人網頁轉折各自獨立。
init python:
    import math as iwt_math

    def iwt_polar(x, y, radius, angle):
        return (round(x + radius * iwt_math.cos(angle)), round(y + radius * iwt_math.sin(angle)))

    class IwtTraceFrame(renpy.Displayable):
        def __init__(self, traces, **kwargs):
            super().__init__(**kwargs)
            self.traces = traces

        def render(self, width, height, st, at):
            rv = renpy.Render(1280, 720)
            c = rv.canvas()
            if "vera" in self.traces:
                c.rect("#39b87e", (64, 637, 1152, 4))
            if "mila" in self.traces:
                for x, dx in ((64, 1), (1215, -1)):
                    for y, dy in ((76, 1), (633, -1)):
                        for n, ink in ((0, "#922438"), (7, "#d54857")):
                            tip = (x + dx*n, y + dy*n)
                            c.line(ink, tip, (x + dx*42, tip[1]), 2)
                            c.line(ink, tip, (tip[0], y + dy*42), 2)
                        c.rect("#ef5461", (x-4, y-4, 9, 9))
                        c.rect("#46101f", (x-2, y-2, 5, 5))
            if "laurent" in self.traces:
                # 告辭倒數屬於本人主場，埃斯特只留下刻度。
                for r in (58, 80):
                    points = [iwt_polar(1161, 77, r, i*iwt_math.pi/80) for i in range(40, 81)]
                    c.lines("#578fcf", False, points, 2)
                for i in range(1, 16):
                    angle = (16+i)*iwt_math.pi/32
                    c.line("#a2d1ff", iwt_polar(1161, 77, 63, angle),
                           iwt_polar(1161, 77, 75 if i % 4 == 0 else 69, angle), 2)
            if "gideon" in self.traces:
                c.lines("#ffda64", False, [(123,630),(206,630),(232,610),(225,630),
                        (290,630),(302,617),(301,628),(315,622),(311,630),(366,630)], 3)
                c.polygon("#fcbd42", [(192,624),(205,612),(202,624)])
            if "aurelia" in self.traces:
                for k in range(13):
                    x = 995 + k*12
                    c.line("#71458f", (x,584), (x,632))
                for k in range(5):
                    y = 584 + k*12
                    c.line("#865633", (995,y), (1139,y))
                c.line("#f29648", (1067,578), (1067,634), 2)
                c.line("#c58cff", (980,608), (1154,608), 2)
                c.circle("#ffaf60", (1067,608), 14, 2)
                c.circle("#eed7ff", (1067,608), 3)
            return rv

    # 兩倍尺寸繪製小窗格，縮小後再疊回原圖。每人的位置固定，無關取得順序。
    class IwtGlass(renpy.Displayable):
        def __init__(self, traces, **kwargs):
            super().__init__(**kwargs)
            self.traces = traces

        def render(self, width, height, st, at):
            rv = renpy.Render(800, 920)
            c = rv.canvas()
            pi = iwt_math.pi
            lead = "#10181e"

            def tiles(x, y, w, h, palette, phase):
                a, b, d, e = (x,y), (x+w,y), (x+w,y+h), (x,y+h)
                mid = x+w//2+(phase%3-1)*8, y+h//2+(phase%2*2-1)*6
                for i, (p, q) in enumerate(((a,b),(b,d),(d,e),(e,a))):
                    c.polygon(palette[(i+phase) % len(palette)], (p, q, mid))
                c.lines(lead, True, (a,b,d,e), 2)

            def jewel(x, y, r, palette, n=8):
                for i in range(n):
                    a, b = 2*pi*i/n, 2*pi*(i+1)/n
                    p, q = iwt_polar(x,y,r,a), iwt_polar(x,y,r,b)
                    tip = iwt_polar(x,y,r*0.54,(a+b)/2)
                    c.polygon(palette[i%len(palette)], ((x,y),p,tip,q))
                    c.polygon(palette[(i+2)%len(palette)], (p,q,tip))
                    c.line(lead, p, q, 2)
                c.circle(palette[1], (x,y), max(r//6,3))

            if "vera" in self.traces:
                green = ("#126e55","#67e0a5","#287c63","#164939","#32b781")
                for j, x in enumerate((142, 322, 502)):
                    for k in range(2):
                        for i, y in enumerate((739, 765, 797)):
                            tiles(x+78*k, y, 78, (26,32,26)[i], green, i+k+2*j)

            if "mila" in self.traces:
                red = ("#8a1a31","#fb7980","#b42142","#63152a","#dc3947")
                jewel(220,498,40,red)
                for s in (12,23):
                    c.rect("#ffd3b9", (220-s,498-s,2*s,2*s), 2)
                for x in (142,220):
                    for i, y in enumerate((652,691)):
                        tiles(x,y,78,(39,47)[i],red,i+int(x==220))
                    tiles(x+5,611,68,41,red,3)
                    for size in (50,30):
                        c.rect("#f47469", (x+39-size//2,691-size//2,size,size), 3)

            if "laurent" in self.traces:
                blue = ("#17487f","#b4e3ff","#225693","#437fc7","#0d2e59","#65baf2")
                c.circle("#0b2440", (400,316), 148)
                for i in range(64):
                    a = pi*i/32
                    c.line("#93bede", iwt_polar(400,316,138 if i%4 else 132,a),
                           iwt_polar(400,316,146,a), 2)
                for i in range(8):
                    a = pi*i/4
                    x,y = iwt_polar(400,316,90,a)
                    jewel(x,y,33,blue)
                    p = iwt_polar(400,316,44,a+pi/8)
                    q = iwt_polar(400,316,132,a+pi/8)
                    for sign in (-1,1):
                        edge = iwt_polar(400,316,81,a+pi/8+sign*0.115)
                        c.polygon(blue[0 if sign<0 else 3], (p,edge,q))
                jewel(400,316,37,blue,12)
                c.circle("#baebff", (400,316), 18, 2)

            if "gideon" in self.traces:
                gold = ("#ffcc40","#fff2a0","#d88212","#794a20","#f5a817")
                jewel(580,498,40,gold,6)
                c.lines("#fff4c5", True, ((580,470),(558,512),(602,512)), 3)
                for k, x in enumerate((502,580)):
                    tiles(x+5,611,68,41,gold,k)
                    tiles(x,652,78,86,gold,k+2)
                    c.lines(lead, False, ((x,711),(x+53,660),(x+37,701),(x+78,674)), 3)

            if "aurelia" in self.traces:
                violet = ("#592a86","#d7a5ff","#7443ba","#402460","#b467e2")
                orange = ("#bf4b1d","#ffe1a4","#ff8a34","#7f3520","#ffa957")
                jewel(400,568,40,orange[:3]+violet[:3],12)
                for x, direction, palette in ((322,1,orange),(400,-1,violet)):
                    tiles(x,652,78,86,palette,0)
                    inner = x if x==322 else x+78
                    c.polygon(palette[2], ((inner,732),(inner+direction*39,624),(inner+direction*78,732)))
                    c.polygon(palette[0], ((inner,732),(inner+direction*39,624),(inner+direction*33,710)))
                for j in (-1,1):
                    pts = [(400+round(j*50*iwt_math.sin(i*pi/32)),651+i) for i in range(87)]
                    c.lines(lead,False,pts,6)
                    c.lines(violet[1] if j>0 else orange[1],False,pts,3)
            return rv

screen iwt_trace_window(quiet=False):
    fixed:
        at Transform(alpha=0.14 if quiet else 1.0)
        pos (735, 113)
        xysize (400, 460)
        if iwt_traces:
            add Transform(IwtGlass(iwt_traces), zoom=0.5)
        add iwt_card()
