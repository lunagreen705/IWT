define config.name = "IWT Logic Test"
define config.version = "0.0-test"
define config.save_directory = "IWT-Editor-Logic-Temporary"
define config.screen_width = 1280
define config.screen_height = 720
default preferences.text_cps = 0
screen main_menu():
    tag menu
    add Solid("#111111")
    textbutton "Start test" action Start() pos (100, 100)
screen say(who, what):
    window:
        id "window"
        pos (100, 400)
        vbox:
            if who:
                text who id "who"
            text what id "what"
    textbutton "Next" action Return() pos (900, 600)
    textbutton "Save test" action FileSave(1, confirm=False) pos (700, 50)
    textbutton "Load test" action FileLoad(1, confirm=False) pos (900, 50)
screen choice(items):
    vbox:
        pos (100, 300)
        for item in items:
            textbutton item.caption action item.action
label start:
    call iwt_logic_entry
    return

testcase logic_route:
    assert screen "say" timeout 4.0
    assert eval (iwt_logic_flags == {"met": True, "insight": 0} and iwt_logic_traces == ("vera",))
    click "Next"
    assert screen "say" timeout 4.0
    click "Next"
    assert screen "choice" timeout 4.0
    assert text "Wait one minute"
    assert not text "Skip"
    click "Wait one minute"
    assert screen "say" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 2 and iwt_logic_traces == ("vera", "mila"))
    click "Save test"
    assert eval FileLoadable(1) timeout 4.0
    keysym "rollback"
    assert screen "choice" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 0 and iwt_logic_traces == ("vera",))
    click "Wait one minute"
    assert screen "say" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 2 and iwt_logic_traces == ("vera", "mila"))
    click "Load test"
    assert screen "say" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 2 and iwt_logic_traces == ("vera", "mila"))

testcase logic_reopen:
    assert screen "say" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 0 and iwt_logic_traces == ("vera",))
    assert eval FileLoadable(1) timeout 4.0
    click "Load test"
    assert screen "say" timeout 4.0
    assert eval (iwt_logic_flags["insight"] == 2 and iwt_logic_traces == ("vera", "mila"))
