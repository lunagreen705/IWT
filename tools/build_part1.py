"""Render an isolated, authored-only Ren'Py reading script from supplied JSON."""
from pathlib import Path
import argparse
from hashlib import sha256
import csv
import io
import json
import re
from dos_010 import AUTO, resolved_opening
import part1_vfx_cues as vfx_cues
import part1_vfx_completion as completion_cues

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "writing/part1-source.json"
TARGET = ROOT / "game/part1_reading.rpy"
CUES = ROOT / "docs/part1-cues.tsv"
MENU_HEADER = re.compile(r"▸ 選項 ([AB])｜(.+?)\s+\$ (flag_[a-z0-9_]+) = True$")
DIALOGUE = re.compile(r"^([^\s「]+)\s+(「.+)$")
VIEW = re.compile(r"【視角切換｜(\d\d .+?)】")
ACTORS = {"埃斯特": "esther", "奧蕾莉亞": "aurelia", "維拉": "vera", "米拉": "mira",
          "基甸": "gideon", "洛朗": "laurent", "？？？": "unknown", "評議會書記官": "clerk", "教務主任": "director", "女學生甲": "student_a", "女學生乙": "student_b", "結構科教授": "professor", "高年級首席助教": "assistant", "核心區女生甲": "core_student_a", "核心區女生乙": "core_student_b"}
# Direction script is source data, never executed. Exact comments retain every cue.
STAGED = {"vera": "vera", "mira": "mila", "laurent": "laurent", "gideon": "gideon", "aurelia": "aurelia"}
SCENE_SYMBOL = re.compile(r"^scene ([a-z][a-z0-9_]*)(?: with [a-z]+)?$")
SHOW_BASE = re.compile(r"^show ([a-z]+)_default at (left|center|right)(?: with [a-z]+)?$")
HIDE_BASE = re.compile(r"^hide ([a-z]+)_default(?: with [a-z]+)?$")
DIRECTION_LINE = re.compile(r"^(?:play |stop |show |hide |scene |with |#|pause\b)")


def is_duo30(root):
    game = Path(root) / "game"
    entry = game / "script.rpy"
    story = game / "part1_reading.rpy"
    return ((entry.is_file() and re.search(r'^define config\.version = "[^"\n]*-DUO30"', entry.read_text(encoding="utf-8"), re.M) is not None)
            or (story.is_file() and re.search(r'^label duo_chapter_00:', story.read_text(encoding="utf-8"), re.M) is not None))


def require_legacy(root):
    if is_duo30(root):
        raise ValueError("目前是 DUO30 三十章正式工程；十三章工具只能在獨立歷史副本執行。請勿覆寫正篇。")


def quote(text):
    # Escape Ren'Py interpolation and text tags before JSON quoting.
    return json.dumps(text.replace("[", "[[").replace("{", "{{"), ensure_ascii=False)


def menu_parts(text):
    lines = text.splitlines()
    if lines[0] != "menu:  # 玩家互動選項分支":
        raise ValueError("Unknown menu header")
    parts = []
    for line in lines[1:]:
        m = MENU_HEADER.fullmatch(line)
        if m:
            parts.append((m[1], m[2], m[3], []))
        elif parts:
            parts[-1][3].append(line)
        else:
            raise ValueError("Orphan menu response")
    if [p[0] for p in parts] != ["A", "B"] or any(not p[3] for p in parts):
        raise ValueError("Expected A/B and reactions")
    return parts


# Only menu flags that have already occurred are legal. Parse names and
# literal responses, never interpret the imported manuscript as Python.
def recall_parts(text, known):
    result = []
    for row in text.splitlines():
        m = re.fullmatch(r"(if|elif) (flag_[a-z0-9_]+(?: and flag_[a-z0-9_]+)*):", row)
        if m:
            names = m[2].split(" and ")
            if m[1] != ("elif" if result else "if") or not set(names) <= known:
                raise ValueError("條件引用尚未出現的選項或缺少 if")
            result.append((tuple(names), []))
        elif (not result or not row.strip() or row != row.strip()
              or DIRECTION_LINE.match(row) or row.startswith(("$", "if ", "elif ", "else:", "menu:", "▸"))):
            raise ValueError("不合法的條件回應")
        else:
            result[-1][1].append(row)
    if not result or any(not lines for _, lines in result):
        raise ValueError("條件回應不可空白")
    return result


STAINS = {"ch05": "orange", "ch06": "green", "ch07": "amber", "ch09": "red", "ch11": "blue"}


def render(data, bindings=None, *, opening=AUTO, vfx=vfx_cues.AUTO, completion=completion_cues.AUTO):
    import dos_010 as dos
    opening = resolved_opening(opening)
    from part1_bindings import cue_rows, ID, PLAY, STOP
    from part1_performance import Performance, REVISION, script_op, BLUEPRINTS
    performance = Performance()
    bindings = bindings or {}
    cue_list = cue_rows(data)
    if any(k not in {r["id"] for r in cue_list} or not isinstance(v, str) or not ID.fullmatch(v) for k,v in bindings.items()):
        raise ValueError("Invalid compiled cue binding")
    cue_iter = iter(cue_list)
    stage_plan = vfx_cues.Plan(data, opening, vfx_cues.resolve_config(vfx) if opening is not None else None, cue_list, bindings)
    extra_config = (completion_cues.resolve_config(completion)
                    if opening is not None and (vfx is not None or completion is not completion_cues.AUTO) else None)
    completion_plan = completion_cues.Plan(data, extra_config, cue_list, bindings, menu_parts)
    current_scene_cue = None
    chapters = data["chapters"]
    assert len(chapters) == 14 and data["schema"] == 1
    flags = [flag for c in chapters for b in c["blocks"] if b["kind"] == "menu"
             for _, _, flag, _ in menu_parts(b["text"])]
    assert len(flags) == 18 and len(set(flags)) == 18
    lines = ["# Generated by tools/build_part1.py; source: writing/part1-source.json.",
             "# Unapproved stage/audio cues remain comments. Never run source commands.",
             "default iwt_part1_title = \"\"", "default iwt_part1_view = \"\"", "default iwt_part1_stage = ()",
             "default iwt_part1_bg = None", "default iwt_part1_prop = None",
             "default iwt_part1_scene_symbol = None", "default iwt_part1_scene_speakers = ()",
             "default iwt_part1_special_actor = None", "default iwt_part1_stains = ()",
             "define iwt_part1_performance_revision = " + quote(REVISION)]
    lines += [f"default {flag} = False" for flag in flags]
    lines += ["", 'define iwt_p1_narrator = Character(None, screen="iwt_part1_say")',
              'define iwt_p1_shot = Character(None, screen="iwt_part1_say")',
              'define iwt_p1_system = Character("系統", screen="iwt_part1_say")']
    for actor, key in ACTORS.items():
        lines.append(f'define iwt_p1_{key} = Character({quote(actor)}, screen="iwt_part1_say")')
    lines += ["", "label iwt_part1_reading:", '    $ iwt_begin("part1")', '    $ renpy.block_rollback()', '    $ iwt_part1_ambient = None', '    $ iwt_part1_restore_pending = False', '    $ iwt_event = None',
              '    $ save_name = "第一部試讀／Narrow Islands"',
              "    $ iwt_audio_pending = False",
              '    $ renpy.music.stop(channel="music")',
              '    $ renpy.music.stop(channel="sound")',
              '    $ renpy.music.stop(channel="iwt_room")',
              '    $ renpy.music.stop(channel="iwt_detail")',
              "    scene iwt dark", "    $ iwt_part1_stains = ()",
              "    $ iwt_part1_performance_reset()"]
    if extra_config is not None:
        lines += ["    $ iwt_part1_visited_echo = ()", "    $ iwt_part1_reverse_marks = ()"]
    lines += [f"    $ {flag} = False" for flag in flags]
    lines += ["    jump iwt_p1_" + chapters[0]["id"], ""]
    if opening is not None:
        lines = [line[:-1] + ", ctc=iwt_p1_dos_caret, callback=iwt_part1_dos_callback)" if line.startswith("define iwt_p1_") and 'screen="iwt_part1_say")' in line else line for line in lines]
    def emit_vfx(ops, indent):
        lines.extend(indent + vfx_cues.op_script(op) for op in ops)
    def emit_extra(ops, indent):
        lines.extend(indent + completion_cues.op_script(op) for op in ops)
    def direction(text, indent, *, opening_page=None, chapter_id=None):
        nonlocal current_scene_cue
        for line in text.splitlines():
            lines.append(indent + "# 原演出備忘｜" + line)
            cue = next(cue_iter)
            assert cue["text"] == line
            asset = bindings.get(cue["id"])
            color = STAINS.get((chapter_id or "")[:4])
            if color and line == "$ ui_stain_" + color + " = True":
                lines.append(indent + "if " + quote(color) + " not in iwt_part1_stains:")
                lines.append(indent + "    $ iwt_part1_stains += (" + quote(color) + ",)")
            if line.startswith("# 【無旁白冷鏡頭演出") and chapter_id == "ch13_optics_clash_and_early_notice":
                lines.append(indent + '$ iwt_part1_view = "無旁白鏡頭"')
            if opening is not None and opening_page == 8 and line == "with vpunch":
                lines.append(indent + "# DOS 0.10｜舊序章僅蜂鳴；0.11 震動備忘保留，不執行")
                continue
            if opening is not None and chapter_id == dos.CH1 and line == dos.CH1_FRAME:
                lines.append(indent + "# DOS 0.10｜暖橙框僅在指定邀請原句顯現")
                continue
            if opening is not None and opening_page == 68 and dos.paired_capsule(bindings):
                if cue["id"] == dos.BELL_CUE:
                    continue
                if cue["id"] == dos.CAPSULE_CUE:
                    lines.append(indent + "$ iwt_part1_dos_capsule_pair()")
                    continue
            if opening is not None and chapter_id == dos.CH1 and dos.paired_door(bindings):
                if cue["id"] == dos.DOOR_CUE:
                    continue
                if cue["id"] == dos.ROLL_CUE:
                    lines.append(indent + "$ iwt_part1_dos_door_pair()")
                    continue
            if line.startswith("scene "):
                current_scene_cue = cue["id"]
                scene = SCENE_SYMBOL.fullmatch(line)
                lines.append(indent + "$ iwt_part1_scene_symbol = " + (quote(scene[1]) if scene else "None"))
                lines.append(indent + "$ iwt_part1_scene_speakers = ()")
                lines.append(indent + "$ iwt_part1_special_actor = None")
                lines.append(indent + "$ iwt_part1_bg = " + (quote(asset) if asset else "None"))
                lines.append(indent + "$ iwt_part1_prop = None")
            elif cue["kind"] == "prop" and line not in BLUEPRINTS:
                lines.append(indent + "$ iwt_part1_prop = " + (quote(asset) if asset else "None"))
            elif line.startswith("hide prop_"):
                lines.append(indent + "$ iwt_part1_prop = None")
            elif cue["kind"] in ("ambient","sound"):
                # Audio domain is fixed; never execute the author's raw line.
                play = PLAY.fullmatch(line)
                fade = min(5.0,float(play[2] or 0))
                if cue["kind"] == "ambient" or asset:
                    lines.append(indent + "$ iwt_part1_audio(" + quote(cue["kind"]) + ", " + (quote(asset) if asset else "None") + ", " + str(fade) + ")")
            elif STOP.fullmatch(line):
                stop = STOP.fullmatch(line)
                lines.append(indent + "$ iwt_part1_audio_stop(" + quote(stop[1]) + ", " + str(min(5.0,float(stop[2] or 0))) + ")")
            show = SHOW_BASE.fullmatch(line)
            hide = HIDE_BASE.fullmatch(line)
            if line.startswith("scene "):
                lines.append(indent + "$ iwt_part1_stage = ()")
            elif show and show[1] in STAGED:
                lines.append(indent + "$ iwt_part1_stage = iwt_part1_place(iwt_part1_stage, " + quote(STAGED[show[1]]) + ", " + quote(show[2]) + ")")
            elif hide and hide[1] in STAGED:
                actor = STAGED[hide[1]]
                lines.append(indent + "$ iwt_part1_stage = iwt_part1_hide(iwt_part1_stage, " + quote(actor) + ")")
                lines.append(indent + "$ iwt_part1_scene_speakers = tuple(a for a in iwt_part1_scene_speakers if a != " + quote(actor) + ")")
            elif line == "show aurelia_evening at center with dissolve":
                lines.append(indent + '$ iwt_part1_special_actor = "aurelia"')
            ops, _audit = performance.compile(line, asset, bool((show and show[1] in STAGED) or (hide and hide[1] in STAGED)))
            lines.extend(indent + script_op(op) for op in ops)
        if "prop_early_review_notice" in text:
            notice = re.search(r"印著「(.+?)」", text)
            if notice:
                lines.append(indent + "iwt_p1_system " + quote(notice[1]))
                lines.append(indent + "$ iwt_part1_performance_beat_done()")
        for view in VIEW.findall(text):
            lines.append(indent + "$ iwt_part1_view = " + quote(view.split("（", 1)[0]))
    def reuse_hall(indent):
        nonlocal current_scene_cue
        if opening is not None and dos.hall_reuse(bindings):
            # This is a plate reuse, not a fresh authored scene-cue anchor.
            current_scene_cue = None
            lines.extend((
                indent + '# DOS 0.10｜同位元核准走廊 plate；不新增素材',
                indent + '$ iwt_part1_scene_symbol = "bg_old_wing_archive_hall"',
                indent + '$ iwt_part1_bg = "bg_old_wing_archive_hall"',
                indent + "$ iwt_part1_prop = None",
                indent + "$ iwt_part1_perform('scene', False, False)",
            ))
    def say(text, indent, kind="narration", chapter_id=None, branch_flag=None, menu_sha=None):
        event = vfx_cues.key(chapter_id, kind, text)
        extra_event = completion_cues.key(chapter_id,kind,text,branch_flag,menu_sha)
        emit_vfx(stage_plan.stop_ops(event), indent)
        emit_vfx(stage_plan.start_ops(event, current_scene_cue), indent)
        if kind=="direction" or DIRECTION_LINE.match(text):
            direction(text,indent,chapter_id=chapter_id)
            if (opening is not None and chapter_id == dos.CH1
                    and 'play sound "audio/door_swing_sudden.ogg"' in text.splitlines()
                    and 'play sound "audio/capsule_roll.ogg"' in text.splitlines()):
                reuse_hall(indent)
        elif kind == "shot":
            # Private text reader displays camera descriptions without a speaker,
            # portrait or inner voice. The final motion has its own exact cue.
            ops, _ = stage_plan.beat(event, current_scene_cue)
            emit_vfx(ops, indent)
            lines.append(indent + "iwt_p1_shot " + quote(text))
        elif kind=="system":
            emit_extra(completion_plan.before(extra_event,current_scene_cue),indent)
            lines.append(indent + "iwt_p1_system " + quote(text))
        else:
            match = DIALOGUE.match(text)
            if match and (kind=="dialogue" or match[1].split("［")[0] in ACTORS):
                speaker = match[1].split("［")[0]
                if speaker not in ACTORS:
                    raise ValueError("Unrecognised dialogue actor: "+speaker)
                if speaker != match[1]:
                    lines.append(indent + "# 原顯色標記｜" + match[1])
                # Only directly attributed main-cast dialogue reveals a speaker.
                # Explicit source menu response labels use the same strict parser.
                # Narration/memory/quotes and unknowns cannot reveal identities.
                actor = STAGED.get(ACTORS[speaker])
                if actor is None and ACTORS[speaker] == "esther":
                    actor = "esther"
                if actor is not None and kind in ("dialogue", "menu-response"):
                    lines.append(indent + "if " + quote(actor) + " not in iwt_part1_scene_speakers:")
                    lines.append(indent + "    $ iwt_part1_scene_speakers += (" + quote(actor) + ",)")
                amber = opening is not None and chapter_id == dos.CH1 and kind == "dialogue" and text == dos.CH1_AMBER
                beat_ops, scoped_color = stage_plan.beat(event, current_scene_cue)
                emit_vfx(beat_ops, indent)
                # Target-specific extra cues see the actual known speaker/POV,
                # never substitute a mark on the player or another speaker.
                emit_extra(completion_plan.before(extra_event,current_scene_cue),indent)
                color = "amber" if amber else scoped_color
                if color:
                    lines.append(indent + "$ iwt_part1_text_fx(" + quote(color) + ")")
                elif opening is not None and chapter_id == dos.CH1 and match[1] == "奧蕾莉亞［顯色：暖橙］":
                    lines.append(indent + "# DOS 0.10｜原邀請句已修訂，暖橙 VFX 暫停待重核")
                elif match[1] in ("奧蕾莉亞［顯色：暖橙］", "奧蕾莉亞［顯色：冷紫］") and stage_plan.beats:
                    lines.append(indent + "# 原顯色錨點待核；不對改寫或缺少對應場次的句子染色")
                lines.append(indent + "iwt_p1_" + ACTORS[speaker] + " " + quote(match[2]))
                if color:
                    lines.append(indent + "$ iwt_part1_text_fx(None)")
            elif kind=="dialogue":
                raise ValueError("Unparsed dialogue: "+text)
            else:
                emit_extra(completion_plan.before(extra_event,current_scene_cue),indent)
                lines.append(indent + "iwt_p1_narrator " + quote(text))
        if kind!="direction" and not DIRECTION_LINE.match(text):
            # Commit narrative evidence only after the exact line is read.
            # It is ordinary rollback/save store data, no plot flags.
            emit_extra(completion_plan.after(extra_event,current_scene_cue),indent)
            lines.append(indent + "$ iwt_part1_performance_beat_done()")
    known_flags = set()
    for i,c in enumerate(chapters):
        current_scene_cue = None
        performance.chapter()
        lines += ["label iwt_p1_"+c["id"]+":",
                  "    $ iwt_part1_performance_reset()",
                  "    $ iwt_part1_stage = ()",
                  "    $ iwt_part1_bg = None",
                  "    $ iwt_part1_prop = None",
                  "    $ iwt_part1_scene_symbol = None",
                  "    $ iwt_part1_scene_speakers = ()",
                  "    $ iwt_part1_special_actor = None",
                  "    $ iwt_part1_title = "+quote(c["title"]),
                  "    $ save_name = "+quote("第一部 ／ "+c["title"]),
                  "    $ iwt_part1_view = "+quote(c["view"].split("｜",1)[1].split(" → ",1)[0].split("（",1)[0])]
        if opening is not None:
            lines += ["    $ iwt_part1_opening_page = 0", "    $ iwt_part1_text_fx(None)"]
        if i == 0 and opening is not None:
            # The selected text is immutable and has independently matched
            # both A's source ZIP and the legacy Git blob, 72 pages exactly.
            # The original 0.11 dialogue remains in the protected archive.
            cues_by_page = dos.directions(c)
            for page, text in enumerate(opening["pages"], 1):
                event = vfx_cues.key(c["id"], "opening", text, page)
                emit_vfx(stage_plan.stop_ops(event), "    ")
                lines.append("    $ iwt_part1_opening_page = " + str(page))
                for original in cues_by_page.get(page, ()):
                    direction(original, "    ", opening_page=page, chapter_id=c["id"])
                if page == 70:
                    reuse_hall("    ")
                emit_vfx(stage_plan.start_ops(event, current_scene_cue), "    ")
                effect = dos.PAGE_FX.get(page)
                if effect:
                    lines.append("    $ iwt_part1_text_fx(" + quote(effect) + ")")
                character = "iwt_p1_system" if page in (1, 8) else "iwt_p1_narrator"
                lines.append("    " + character + " " + quote(text))
                if effect:
                    lines.append("    $ iwt_part1_text_fx(None)")
                lines.append("    $ iwt_part1_performance_beat_done()")
            for original in cues_by_page[73]:
                direction(original, "    ", opening_page=73, chapter_id=c["id"])
            lines += ["    $ iwt_part1_opening_page = 0", "    $ iwt_part1_text_fx(None)",
                      "    if not renpy.is_skipping():",
                      "        call screen iwt_part1_dos_chapter_card(" + quote(chapters[1]["title"]) + ")"]
        for b in (() if i == 0 and opening is not None else c["blocks"]):
            if b["kind"] == "menu":
                lines.append('    menu (screen="iwt_part1_choices"):')
                for _letter, prompt, flag, responses in menu_parts(b["text"]):
                    known_flags.add(flag)
                    lines += ["        "+quote(prompt)+":", "            $ "+flag+" = True"]
                    for response in responses:
                        say(response, "            ", "menu-response", chapter_id=c["id"], branch_flag=flag, menu_sha=completion_cues.sha(b["text"]))
            elif b["kind"] == "recall":
                for index, (names, responses) in enumerate(recall_parts(b["text"], known_flags)):
                    lines.append("    " + ("elif " if index else "if ") + " and ".join(names) + ":")
                    for response in responses:
                        say(response, "        ", "menu-response", chapter_id=c["id"])
            else:
                say(b["text"], "    ", b["kind"], chapter_id=c["id"])
        if i+1<len(chapters):
            lines.append("    jump iwt_p1_"+chapters[i+1]["id"])
        else:
            lines.append('    iwt_p1_narrator "CD /Narrow Islands — END"')
            lines.append('    iwt_p1_narrator "NEXT DIRECTORY: /Forgotten Ruins"')
            lines.append('    $ iwt_part1_audio_stop("ambient", 0.0)')
            lines.append('    $ iwt_part1_audio_stop("sound", 0.0)')
            lines.append("    return")
        lines.append("")
    assert next(cue_iter, None) is None
    # Native slot names are tied to the exact generated performance, not mutable
    # source formatting or the original prototype save slots. Any different text
    # or cue binding produces a different namespace; no old slot is overwritten.
    payload = "\n".join(lines)
    revision = sha256(payload.encode("utf-8")).hexdigest()
    lines.insert(2, "define iwt_part1_save_revision = " + quote(revision))
    return "\n".join(lines)


def cue_inventory(data, bindings=None, *, opening=AUTO):
    import dos_010 as dos
    opening = resolved_opening(opening)
    from part1_bindings import cue_rows, STOP, PLAY
    from part1_performance import Performance
    performance = Performance()
    bindings = bindings or {}
    cue_iter = iter(cue_rows(data))
    opening_map = {}
    if opening is not None:
        # Duplicate exact cues are possible in other chapters. Here the immutable
        # prologue spine is exact; use its ordered line IDs rather than text lookup.
        ordered = [page for page, texts in dos.directions(data["chapters"][0]).items()
                   for text in texts for _line in text.splitlines()]
        opening_map = dict(zip((row["id"] for row in cue_rows(data) if row["chapter"] == dos.PROLOGUE), ordered, strict=True))
    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter="\t", lineterminator="\n")
    writer.writerow(("chapter","block","branch","author_cue","status"))
    def emit(chapter, block, branch, line):
        cue = next(cue_iter)
        assert cue["text"] == line
        asset = bindings.get(cue["id"])
        show, hide = SHOW_BASE.fullmatch(line), HIDE_BASE.fullmatch(line)
        if asset:
            state = "已接入核准素材｜" + asset + "；原轉場／同步效果待審"
        elif STOP.fullmatch(line):
            state = "已接入聲道停止；音檔仍須各自核准綁定"
        elif (show and show[1] in STAGED) or (hide and hide[1] in STAGED):
            state = "已接入基礎立繪／位置；動畫待審"
        elif line.startswith("scene black"):
            state = "暗底／清空立繪；原轉場待審"
        elif line.startswith("scene "):
            state = "暗底；原背景／CG 待素材匹配與核准"
        elif line.startswith(("play ", "stop ")):
            state = "靜音；A01/A02 等原素材待匹配與審核"
        elif "prop_early_review_notice" in line or "印著「因本年度" in line:
            state = "公告可讀文字已接入；道具圖待審"
        else:
            state = "原演出備忘；待核准實作"
        _ops,audit=performance.compile(line, asset, bool((show and show[1] in STAGED) or (hide and hide[1] in STAGED)))
        if audit:
            # A bound plate remains traceable by exact ID; for unbound cues
            # explicitly report that the programmatic effect has not filled media.
            state = (("已接入核准素材｜" + asset + "；") if asset else "") + audit
        if opening is not None and chapter == dos.PROLOGUE:
            page = opening_map[cue["id"]]
            if line == "with vpunch":
                state = "0.11 震動備忘保留；0.10 不執行"
            elif cue["id"] in (dos.BELL_CUE, dos.CAPSULE_CUE) and dos.paired_capsule(bindings):
                state = "已接入核准素材｜" + asset + "；第68頁雙聲道同時播放"
            state += "；DOS 0.10 " + ("72頁後扉頁轉場" if page == 73 else f"第{page}頁")
        elif opening is not None and chapter == dos.CH1 and line == dos.CH1_FRAME:
            has_exact = any(b["kind"] == "dialogue" and b["text"] == dos.CH1_AMBER for c in data["chapters"] if c["id"] == dos.CH1 for b in c["blocks"])
            state = ("已接入單句琥珀色文字與暖橙框；選項復原黑白" if has_exact else "原邀請句已修訂；暖橙 VFX 暫停待重核")
        elif opening is not None and chapter == dos.CH1 and cue["id"] in (dos.DOOR_CUE, dos.ROLL_CUE) and dos.paired_door(bindings):
            state = "已接入核准素材｜" + asset + "；雙聲道開門後0.46秒膠囊連戲"
        if chapter[:4] in STAINS and line == "$ ui_stain_" + STAINS[chapter[:4]] + " = True":
            state = "已接入本輪五色留痕，與原型分開"
        if line.startswith("# UI 幻影演出："):
            state = "已接入 0.3 秒殘句，無第三選項"
        writer.writerow((chapter,block,branch,line,state))
    for c in data["chapters"]:
        performance.chapter()
        for n,b in enumerate(c["blocks"],1):
            if b["kind"]=="direction":
                for line in b["text"].splitlines():
                    emit(c["id"],n,"",line)
            elif b["kind"]=="menu":
                for branch,_,_,responses in menu_parts(b["text"]):
                    for line in responses:
                        if DIRECTION_LINE.match(line):
                            emit(c["id"],n,branch,line)
    assert next(cue_iter, None) is None
    return out.getvalue()


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--apply-bindings",type=Path,help="Explicitly install a validated authored cue mapping and rebuild")
    args=parser.parse_args()
    try:
        require_legacy(ROOT)
    except ValueError as exc:
        parser.error(str(exc))
    data=json.loads(SOURCE.read_text(encoding="utf-8"))
    from part1_bindings import reference, read_mapping, validate, canonical
    installed = ROOT / "writing/part1-bindings.json"
    if args.check and args.apply_bindings:
        parser.error("--check and --apply-bindings cannot be combined")
    selected = args.apply_bindings or (installed if installed.exists() else None)
    mapping = read_mapping(selected) if selected else None
    compiled = validate(mapping, reference(data)) if mapping is not None else {}
    output=render(data, compiled)
    cues=cue_inventory(data, compiled)
    if args.check:
        assert TARGET.read_bytes()==output.encode("utf-8"), "Part1 generated script differs"
        assert CUES.read_bytes()==cues.encode("utf-8"), "Part1 cue inventory differs"
    else:
        # Validate and render everything before touching files. Each write is
        # atomic; --check detects any interrupted multi-file update.
        def write(path, content):
            import os
            import tempfile
            fd, tmp = tempfile.mkstemp(prefix="."+path.name,dir=path.parent)
            try:
                with os.fdopen(fd,"wb") as f:
                    f.write(content)
                os.replace(tmp,path)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        if args.apply_bindings:
            write(installed, (canonical(mapping)+"\n").encode("utf-8"))
        write(TARGET,output.encode("utf-8"))
        write(CUES,cues.encode("utf-8"))
