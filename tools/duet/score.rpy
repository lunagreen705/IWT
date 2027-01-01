# The event is saved by the reader. Recompute the mix on interaction, including
# after a jump/load. Never keep an independent cursor in persistent data.
define config.main_menu_music = "<volume 0.45>duet/ost/01.ogg"

init python:
    renpy.music.register_channel("duo_music_b", mixer="music", loop=True)
    renpy.music.register_channel("duo_ui", mixer="sfx", loop=False)
    duo_buses = ("music", "duo_music_b")
    # Inclusive starts. Zero is an intentional rest, including all three cuts.
    duo_score = (
        (0,2), (24,0), (55,5), (105,15), (119,0), (120,5), (125,0),
        (126,19), (129,5), (143,4), (164,0), (182,4), (188,10),
        (224,16), (312,6), (380,8),
        (401,7), (431,6), (558,15), (675,17), (720,19),
        (794,3), (834,11), (883,10), (905,16), (973,14), (990,12),
        (1050,10), (1061,7), (1091,16), (1135,15), (1161,8), (1254,11),
        (1329,5), (1424,14), (1449,8), (1542,12), (1577,16), (1680,13),
        (1704,21), (1805,10), (1818,18), (1857,17), (2000,19),
        (2124,0), (2135,20), (2141,3), (2199,2), (2274,16), (2319,10),
        (2337,14), (2391,21), (2422,14), (2429,17), (2494,7), (2524,9),
        (2532,16), (2581,11), (2628,13), (2636,21), (2689,18), (2717,9),
        (2724,12), (2787,18), (2796,12), (2805,14), (2869,20),
        (2904,9), (2920,3), (2941,4), (2962,6), (2979,13), (3012,21),
        (3047,13), (3052,10), (3110,18), (3120,17), (3168,16), (3213,21),
        (3230,8), (3247,2), (3286,16), (3329,10), (3336,9), (3343,18),
        (3433,21), (3442,0), (3449,20), (3518,18), (3549,0),
        (3555,19), (3587,22), (3697,21), (3712,22), (3716,0),
    )

    def duo_score_at(event):
        for start, number in reversed(duo_score):
            if start <= event:
                return number
        return 0

    def duo_score_stop(fade=0.0):
        for bus in duo_buses:
            renpy.music.stop(channel=bus, fadeout=fade)

    def duo_gain(bus, target, delay):
        renpy.music.set_volume(target, delay=delay, channel=bus)

    def duo_score_sync(event):
        number = duo_score_at(event)
        if not number:
            duo_score_stop(0.0 if event in (24,119,164,2124,3442,3549) else 0.25)
            return
        path = "duet/ost/%02d.ogg" % number
        playing = [(renpy.music.get_loop(channel=b) or [None])[0] for b in duo_buses]
        if number == 2 and event < 24:
            gain = max(0.055, 0.23 - 0.043 * len(ni_order))
        else:
            gain = 0.38
        # Hold the recess for the important line even during slow reading.
        duck = event in (105,161,182,312,975,1098,1111,1425,1461,1662,1941,3062)
        if duck:
            gain *= 0.46
        if path in playing:
            bus = duo_buses[playing.index(path)]
            duo_gain(bus, gain, 0.08 if duck else 0.75)
            return
        if not renpy.loadable(path):
            duo_score_stop()
            renpy.log("IWT | missing OST | " + path)
            return
        # Incoming and outgoing tracks overlap on separate music channels.
        incoming = int(bool(playing[0]))
        bus = duo_buses[incoming]
        renpy.music.stop(channel=duo_buses[1-incoming], fadeout=1.15)
        renpy.music.set_volume(gain, delay=0, channel=bus)
        renpy.music.play(path, channel=bus, loop=True, if_changed=True,
                         fadeout=0.0, fadein=0.38 if event in (120,182,188) else 1.15)

    # Only sustained room textures loop. Keep drips, taps and isolated bells dry.
    duo_extra_rooms = (
        (382,400,382), (419,431,419), (834,883,834), (909,973,909),
        (1165,1253,1165), (1262,1328,1262), (1364,1424,1364),
        (1543,1569,1543), (2495,2524,2495), (2639,2689,2639),
        (3256,3286,3256),
    )

    def duo_extra_at(event):
        for start, end, key in duo_extra_rooms:
            if start <= event < end:
                return duo_stage_sounds[key][1]
        return None

    def duo_loop_sync(bus, path, gain):
        current = (renpy.music.get_loop(channel=bus) or [None])[0]
        if path:
            duo_gain(bus, gain, 0.2)
            if current != path and renpy.loadable(path):
                renpy.music.play(path, channel=bus, loop=True, if_changed=True,
                                 fadein=0.3, fadeout=0.3)
        elif current:
            renpy.music.stop(channel=bus, fadeout=0.25)
