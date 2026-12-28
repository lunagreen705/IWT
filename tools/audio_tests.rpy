# B16 僅隨暫存音檔載入。用 Python deque 保留跨讀檔的紀錄，不隨劇情回退。
init python in iwt_probe:
    from collections import deque
    calls = deque()
    original_play = renpy.music.play

    def play(filenames, channel="music", loop=None, *args, **kwargs):
        calls.append((channel, filenames, loop))
        return original_play(filenames, channel, loop, *args, **kwargs)

    renpy.music.play = play

    # 獨立比對每頁的實際呼叫，含 if_changed 的循環請求。未列頁次應為零次。
    crt = ("iwt_room", "audio/amb/amb_crt.ogg", True)
    boiler = ("iwt_room", "audio/amb/amb_boiler.ogg", True)
    score = ("music", "audio/bgm/bgm_old_wing.ogg", True)
    opening = {
        1: (crt, ("sound", "audio/sfx/sfx_keys.ogg", False)),
        8: (crt, ("sound", "audio/sfx/sfx_error09.ogg", False)),
        20: (boiler, ("sound", "audio/sfx/sfx_tube.ogg", False)),
        38: (score, boiler, ("sound", "audio/sfx/sfx_page.ogg", False)),
        54: (("sound", "audio/sfx/sfx_glass.ogg", False),),
        68: (boiler, ("sound", "audio/sfx/sfx_bell.ogg", False), ("iwt_detail", "audio/sfx/sfx_capsule.ogg", False)),
    }

    def quiet():
        return not any(renpy.music.is_playing(c) for c in ("sound", "music", "iwt_room", "iwt_detail"))

    def matches(page):
        expected = opening.get(page, ())
        if tuple(calls) != expected:
            raise AssertionError("IWT | B16 | %02d | expected %r, got %r" % (page, expected, tuple(calls)))
        return True

testcase iwt_audio_pages:
    parameter preview = [False, True]
    run Preference("text speed", 0)
    $ iwt_probe.calls.clear()
    if eval preview:
        click "獨立試演"
        click "八鏡試看"
    else:
        click "新遊戲"
    assert screen "iwt_read" timeout 4.0
    assert eval (iwt_preview == preview and iwt_page == 1)
    move pos (582, 395)
    # iwt_enter 比 iwt_set_page 早，等當頁出現再結算，避免把聲音算到上一頁。
    for page in range(1, 73):
        if eval (page > 1):
            advance
            assert eval (iwt_page == page)
        if eval (page == 54):
            assert eval (not renpy.music.is_playing("music") and not renpy.music.is_playing("iwt_room")) timeout 2.0
        if eval (page == 65):
            # 留時間讓五秒測試檔自然播放完畢。
            assert eval iwt_probe.quiet() timeout 6.0
        if eval (page in (66, 67)):
            assert eval iwt_probe.quiet()
        assert eval iwt_probe.matches(page)
        $ iwt_probe.calls.clear()
    advance until screen "iwt_chapter_one" timeout 8.0
    assert eval iwt_probe.quiet() timeout 2.0
    assert eval (not iwt_probe.calls)
    click "回主選單"
    assert screen "main_menu" timeout 4.0

    # 在同一案例讀完全文後才開啟快轉。第一頁照常，之後只送循環。
    if eval (not preview):
        $ iwt_probe.calls.clear()
        click "新遊戲"
        assert screen "iwt_read" timeout 4.0
        assert eval iwt_probe.matches(1)
        $ iwt_probe.calls.clear()
        click "快轉"
        assert screen "iwt_chapter_one" timeout 25.0
        assert eval (tuple(iwt_probe.calls) == (iwt_probe.crt, iwt_probe.boiler, iwt_probe.score, iwt_probe.boiler, iwt_probe.boiler))
        assert eval iwt_probe.quiet() timeout 2.0
        click "回主選單"
        assert screen "main_menu" timeout 4.0

testcase silent_wiring:
    $ iwt_probe.calls.clear()
    click "新遊戲"
    assert eval (renpy.music.get_playing("iwt_room") == "audio/amb/amb_crt.ogg") timeout 2.0
    advance until eval (iwt_event == "op01_error09") timeout 8.0
    assert eval (renpy.music.get_playing("sound") == "audio/sfx/sfx_error09.ogg") timeout 2.0
    click "存檔"
    assert screen "save" timeout 3.0
    click id "slot_1"
    assert eval FileLoadable(1, page=1) timeout 3.0
    pause 0.25
    click "返回"
    assert screen "iwt_read" timeout 3.0
    move pos (582, 395)
    advance until eval (iwt_event == "op02_room") timeout 10.0
    assert eval (renpy.music.get_playing("iwt_room") == "audio/amb/amb_boiler.ogg") timeout 2.0
    assert eval (tuple(iwt_probe.calls) == iwt_probe.opening[1] + iwt_probe.opening[8] + iwt_probe.opening[20])
    $ iwt_probe.calls.clear()
    click "選單"
    click "讀取進度"
    click id "slot_1"
    click "確認"
    assert eval (iwt_event == "op01_error09" and renpy.music.get_playing("iwt_room") == "audio/amb/amb_crt.ogg") timeout 2.0
    assert eval (renpy.music.get_playing("sound") is None) timeout 1.5
    assert eval (iwt_page == 8 and tuple(iwt_probe.calls) == (iwt_probe.crt,))
    advance until eval (iwt_event == "op03_corridor") timeout 20.0
    assert eval (renpy.music.get_playing("music") == "audio/bgm/bgm_old_wing.ogg") timeout 2.0
    # 非事件起點也要能恢復兩路循環，並保留再次正常進入 54 時的玻璃聲。
    advance until eval (iwt_page == 40) timeout 6.0
    keysym "K_F5"
    assert eval (FileJson(1, "iwt_page", page="quick") == 40) timeout 3.0
    advance until eval (iwt_page == 54) timeout 20.0
    $ iwt_probe.calls.clear()
    keysym "K_F9"
    click "確認"
    assert eval (iwt_page == 40 and renpy.music.get_playing("music") == iwt_probe.score[1] and renpy.music.get_playing("iwt_room") == iwt_probe.boiler[1]) timeout 4.0
    assert eval (tuple(iwt_probe.calls) == (iwt_probe.score, iwt_probe.boiler))
    $ iwt_probe.calls.clear()
    advance until eval (iwt_event == "op04_window") timeout 15.0
    assert eval (renpy.music.get_playing("sound") == "audio/sfx/sfx_glass.ogg" and not renpy.music.is_playing("music") and not renpy.music.is_playing("iwt_room")) timeout 2.0
    assert eval iwt_probe.matches(54)
    $ iwt_probe.calls.clear()
    keysym "K_F5"
    assert eval (FileJson(1, "iwt_page", page="quick") == 54) timeout 3.0
    advance until eval (iwt_page == 67) timeout 15.0
    keysym "K_F9"
    click "確認"
    assert eval (iwt_page == 54 and iwt_probe.quiet()) timeout 4.0
    assert eval (not iwt_probe.calls)
    advance until eval (iwt_event == "op05_return") timeout 15.0
    assert eval (renpy.music.get_playing("iwt_detail") == "audio/sfx/sfx_capsule.ogg" and renpy.music.get_playing("sound") == "audio/sfx/sfx_bell.ogg") timeout 2.0
    assert eval iwt_probe.matches(68)
    $ iwt_probe.calls.clear()
    keysym "K_F5"
    assert eval (FileJson(1, "iwt_page", page="quick") == 68) timeout 3.0
    advance until eval (iwt_page == 70) timeout 5.0
    keysym "K_F9"
    click "確認"
    assert eval (iwt_page == 68 and renpy.music.get_playing("iwt_room") == "audio/amb/amb_boiler.ogg") timeout 4.0
    assert eval (not renpy.music.is_playing("sound") and not renpy.music.is_playing("iwt_detail")) timeout 2.0
    advance until screen "iwt_chapter_one" timeout 10.0
    assert eval (tuple(iwt_probe.calls) == (iwt_probe.boiler,))
    assert eval iwt_probe.quiet() timeout 2.0
    click "回主選單"
    click "回顧"
    click id "review_music"
    assert eval ("bgm_old_wing" in iwt_collection("bgm_"))
    click "播放"
    assert eval (renpy.music.get_playing("music") == "audio/bgm/bgm_old_wing.ogg") timeout 3.0
    click "停止"
    assert eval (not renpy.music.is_playing("music")) timeout 3.0
    click "播放"
    click "返回"
    assert screen "main_menu" timeout 4.0
    assert eval (not renpy.music.is_playing("music")) timeout 3.0
