# Only copied to private QA, never distributed.
init python:
    def iwt_b62_fallback():
        key="a05_engine_a04_patches_vera_scarf"
        old=iwt_catalog.pop(key)
        try:
            return iwt_character_resolve("vera","scarf")=="base"
        finally:
            iwt_catalog[key]=old

    def iwt_b62_pixel_review():
        import os
        import renpy.pygame as pygame
        root=os.path.join(config.basedir,"tests","screenshots")
        a=pygame.image.load(os.path.join(root,"vera_b62_base.png"))
        b=pygame.image.load(os.path.join(root,"vera_b62_scarf.png"))
        # Foot/lower body remains byte-for-byte stable outside the patch.
        lower=[(x,y) for x in range(300,556,12) for y in range(470,571,10)]
        assert all(max(abs(i-j) for i,j in zip(tuple(a.get_at(p))[:3],tuple(b.get_at(p))[:3]))<=3 for p in lower)
        upper=[(x,y) for x in range(300,556,8) for y in range(195,434,8)]
        assert sum(max(abs(i-j) for i,j in zip(tuple(a.get_at(p))[:3],tuple(b.get_at(p))[:3]))>8 for p in upper)>10
        return True

testcase iwt_b62_character_switches:
    assert screen "main_menu" timeout 4.0
    click "獨立試演"
    click "角色立繪試看"
    assert screen "iwt_character_art_study" timeout 4.0
    assert eval (iwt_character_resolve("vera","missing")=="base" and iwt_b62_fallback())
    assert eval (not iwt_character_crop("nora","base",0) and iwt_character_frames("nora")["base"]["only_head"])
    click id "char_actor_vera"
    click id "char_shot_0"
    screenshot "vera_b62_base"
    click id "char_frame_scarf"
    screenshot "vera_b62_scarf"
    assert eval iwt_b62_pixel_review()
    click id "char_actor_nora"
    click id "char_frame_base"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="nora" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="base" and iwt_character_resolve("nora","base")=="base")
    click id "char_frame_noticed"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="nora" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="noticed" and iwt_character_resolve("nora","noticed")=="noticed")
    click id "char_frame_deadpan"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="nora" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="deadpan" and iwt_character_resolve("nora","deadpan")=="deadpan")
    click id "char_actor_vera"
    click id "char_frame_base"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="vera" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="base" and iwt_character_resolve("vera","base")=="base")
    click id "char_frame_scarf"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="vera" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="scarf" and iwt_character_resolve("vera","scarf")=="scarf")
    click id "char_frame_resolve"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="vera" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="resolve" and iwt_character_resolve("vera","resolve")=="resolve")
    click id "char_frame_relief"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="vera" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="relief" and iwt_character_resolve("vera","relief")=="relief")
    click id "char_shot_1"
    click id "char_shot_2"
    click id "char_shot_3"
    click id "char_shot_0"
    screenshot "vera_b62_final"
    click id "char_actor_mila"
    click id "char_frame_base"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="mila" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="base" and iwt_character_resolve("mila","base")=="base")
    click id "char_frame_courtesy"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="mila" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="courtesy" and iwt_character_resolve("mila","courtesy")=="courtesy")
    click id "char_frame_book"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="mila" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="book" and iwt_character_resolve("mila","book")=="book")
    click id "char_frame_edge"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="mila" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="edge" and iwt_character_resolve("mila","edge")=="edge")
    click id "char_shot_1"
    click id "char_shot_2"
    click id "char_shot_3"
    click id "char_shot_0"
    screenshot "mila_b62_final"
    click id "char_actor_laurent"
    click id "char_frame_base"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="laurent" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="base" and iwt_character_resolve("laurent","base")=="base")
    click id "char_frame_glance"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="laurent" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="glance" and iwt_character_resolve("laurent","glance")=="glance")
    click id "char_frame_close"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="laurent" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="close" and iwt_character_resolve("laurent","close")=="close")
    click id "char_frame_memory"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="laurent" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="memory" and iwt_character_resolve("laurent","memory")=="memory")
    click id "char_shot_1"
    click id "char_shot_2"
    click id "char_shot_3"
    click id "char_shot_0"
    screenshot "laurent_b62_final"
    click id "char_actor_gideon"
    click id "char_frame_base"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="gideon" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="base" and iwt_character_resolve("gideon","base")=="base")
    click id "char_frame_grin"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="gideon" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="grin" and iwt_character_resolve("gideon","grin")=="grin")
    click id "char_frame_alert"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="gideon" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="alert" and iwt_character_resolve("gideon","alert")=="alert")
    click id "char_frame_probe"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="gideon" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="probe" and iwt_character_resolve("gideon","probe")=="probe")
    click id "char_shot_1"
    click id "char_shot_2"
    click id "char_shot_3"
    click id "char_shot_0"
    screenshot "gideon_b62_final"
    click id "char_actor_aurelia"
    click id "char_frame_base"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="aurelia" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="base" and iwt_character_resolve("aurelia","base")=="base")
    click id "char_frame_write"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="aurelia" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="write" and iwt_character_resolve("aurelia","write")=="write")
    click id "char_frame_pause"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="aurelia" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="pause" and iwt_character_resolve("aurelia","pause")=="pause")
    click id "char_frame_answer"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="aurelia" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="answer" and iwt_character_resolve("aurelia","answer")=="answer")
    click id "char_frame_soft"
    assert eval (renpy.get_screen_variable("actor",screen="iwt_character_art_study")=="aurelia" and renpy.get_screen_variable("frame",screen="iwt_character_art_study")=="soft" and iwt_character_resolve("aurelia","soft")=="soft")
    click id "char_shot_1"
    click id "char_shot_2"
    click id "char_shot_3"
    click id "char_shot_0"
    screenshot "aurelia_b62_final"
    click id "char_back"
    assert screen "iwt_studies" timeout 4.0
    click "返回"
    assert screen "main_menu" timeout 4.0
