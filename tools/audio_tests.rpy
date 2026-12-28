testcase silent_wiring:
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
    click "選單"
    click "讀取進度"
    click id "slot_1"
    click "確認"
    assert eval (iwt_event == "op01_error09" and renpy.music.get_playing("iwt_room") == "audio/amb/amb_crt.ogg") timeout 2.0
    assert eval (renpy.music.get_playing("sound") is None) timeout 1.5
    advance until eval (iwt_event == "op03_corridor") timeout 20.0
    assert eval (renpy.music.get_playing("music") == "audio/bgm/bgm_old_wing.ogg") timeout 2.0
    advance until eval (iwt_event == "op04_window") timeout 15.0
    assert eval (renpy.music.get_playing("sound") == "audio/sfx/sfx_glass.ogg" and not renpy.music.is_playing("music") and not renpy.music.is_playing("iwt_room")) timeout 2.0
    advance until eval (iwt_event == "op05_return") timeout 12.0
    assert eval (renpy.music.get_playing("iwt_detail") == "audio/sfx/sfx_capsule.ogg" and renpy.music.get_playing("sound") == "audio/sfx/sfx_bell.ogg") timeout 2.0
    advance until screen "iwt_chapter_one" timeout 10.0
    assert eval (not any(renpy.music.is_playing(c) for c in ("sound", "music", "iwt_room", "iwt_detail"))) timeout 2.0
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
