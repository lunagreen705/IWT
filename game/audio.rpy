# 事件在腳本中觸發一次。畫面預測、游標閃動和重繪都不呼叫播放。
default iwt_audio_pending = False

init python:
    renpy.music.register_channel("iwt_room", mixer="iwt_amb", loop=True, tight=True)
    renpy.music.register_channel("iwt_detail", mixer="sfx", loop=False)

    # 配樂、環境、單次音效。兩個單次聲道分開，預備鐘可以和膠囊同時響。
    iwt_cues = {
        "op01_terminal": (None, "amb_crt", ("sfx_keys",)),
        "op01_error09": (None, "amb_crt", ("sfx_error09",)),
        "op02_room": (None, "amb_boiler", ("sfx_tube",)),
        "op03_corridor": ("bgm_old_wing", "amb_boiler", ("sfx_page",)),
        "op04_window": (None, None, ("sfx_glass",)),
        "op05_return": (None, "amb_boiler", ("sfx_bell", "sfx_capsule")),
    }

    def iwt_audio_file(asset):
        if not asset:
            return None
        return iwt_media(asset)

    def iwt_audio(event, restore=False):
        if iwt_audio_pending:
            return
        score, room, shots = iwt_cues.get(event, (None, None, ()))
        fade = 0.0 if event == "op04_window" or not event or restore else 0.32
        for channel, asset in (("music", score), ("iwt_room", room)):
            path = iwt_audio_file(asset)
            if path:
                renpy.music.play(path, channel=channel, loop=True, if_changed=True, fadeout=fade, fadein=fade)
            else:
                renpy.music.stop(channel=channel, fadeout=fade)

        for i, channel in enumerate(("sound", "iwt_detail")):
            renpy.music.stop(channel=channel, fadeout=0.0)
            if i < len(shots) and not (restore or renpy.is_skipping() or renpy.in_rollback()):
                path = iwt_audio_file(shots[i])
                if path:
                    renpy.music.play(path, channel=channel, loop=False, fadeout=0.0)

    # after_load 可能還在上一頁。等腳本重走到存檔的互動點，再只還原當頁循環。
    def iwt_resume_audio():
        if iwt_audio_pending:
            store.iwt_audio_pending = False
            iwt_audio(iwt_event, restore=True)

    config.start_interact_callbacks.append(iwt_resume_audio)

label after_load:
    $ iwt_restore()
    return
