"""First-part restrained VFX rules, anchored by exact authored text and scene.

This module never executes source text. An absent/edited/duplicate text anchor,
wrong scene, or missing/mismatched approved background disables that effect.
Text-only authored color can be independent of a missing background; persistent
stage effects still reset at every scene/chapter and stop before authored scope.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CUE_PATH = Path("writing/part1-vfx-cues.json")
AUTO = object()
STAGE_CAPS = {"rain": 0.40, "paper_dust": 0.55, "window_light": 0.60, "grain": 0.30}
BEAT_CAPS = {"aurelia_outward": 0.35, "aurelia_inward": 0.35, "nora_reciprocal": 0.30}
HEX64 = re.compile(r"[a-f0-9]{64}")
CUE_ID = re.compile(r"cue_[a-f0-9]{32}")
IDENT = re.compile(r"[a-z][a-z0-9_]{0,127}")
HASH40 = re.compile(r"[a-f0-9]{40}")

def sha(text):
    return sha256(text.encode("utf-8")).hexdigest()

def read_config(root=ROOT):
    path = Path(root) / CUE_PATH
    return validate_config(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else None

def resolve_config(config=AUTO):
    return read_config() if config is AUTO else (validate_config(config) if config is not None else None)

def good_anchor(anchor):
    return (isinstance(anchor, dict)
            and isinstance(anchor.get("sha256"), str) and bool(HEX64.fullmatch(anchor["sha256"]))
            and ((anchor.get("kind") == "opening" and set(anchor) == {"kind", "page", "sha256"}
                  and type(anchor["page"]) is int and 1 <= anchor["page"] <= 72)
                 or (anchor.get("kind") in {"narration", "inner", "dialogue", "direction", "system", "shot"}
                     and set(anchor) == {"kind", "sha256"})))

def good_scene(scene):
    return (isinstance(scene, dict) and set(scene) == {"cueId", "symbol", "asset"}
            and isinstance(scene["cueId"], str) and CUE_ID.fullmatch(scene["cueId"])
            and isinstance(scene["symbol"], str) and IDENT.fullmatch(scene["symbol"])
            and scene["symbol"].startswith("bg_")
            and (scene["asset"] is None or isinstance(scene["asset"], str) and IDENT.fullmatch(scene["asset"])))

def good_strength(effect, strength, caps):
    return (isinstance(effect, str) and effect in caps
            and type(strength) in (int, float) and 0.0 < strength <= caps[effect])

def validate_config(config):
    if (not isinstance(config, dict)
            or set(config) != {"schema", "source", "referenceOpening", "stage", "beats", "continuity"}
            or config["schema"] != 1
            or not isinstance(config["source"], str) or not HASH40.fullmatch(config["source"])
            or not isinstance(config["referenceOpening"], str) or not HEX64.fullmatch(config["referenceOpening"])):
        raise ValueError("VFX 配置格式／來源識別錯誤")
    seen = set()
    for group, fields in (
        ("stage", {"id", "chapter", "start", "stop", "scene", "effect", "strength", "note"}),
        ("beats", {"id", "chapter", "start", "scene", "textFx", "effect", "strength", "note"}),
        ("continuity", {"id", "chapter", "start", "scene", "op", "note"}),
    ):
        rows = config[group]
        if not isinstance(rows, list) or len(rows) > 1000:
            raise ValueError("VFX 配置列表錯誤")
        anchors = set()
        for row in rows:
            if (not isinstance(row, dict) or set(row) != fields or not isinstance(row["id"], str)
                    or not IDENT.fullmatch(row["id"]) or row["id"] in seen
                    or not isinstance(row["chapter"], str) or not IDENT.fullmatch(row["chapter"])
                    or not isinstance(row["note"], str) or not row["note"]
                    or not good_anchor(row["start"]) or not good_scene(row["scene"])):
                raise ValueError("VFX cue 格式錯誤")
            seen.add(row["id"])
            a = (row["chapter"], row["start"]["kind"], row["start"].get("page"), row["start"]["sha256"])
            if a in anchors:
                raise ValueError("同一原文錨點不可重疊同類 VFX")
            anchors.add(a)
            if group == "stage":
                if not good_anchor(row["stop"]) or row["scene"]["asset"] is None or not good_strength(row["effect"], row["strength"], STAGE_CAPS):
                    raise ValueError("VFX 環境演出強度、核准背景或關閉點錯誤")
                if row["start"]["kind"] not in ("opening", "narration", "inner", "dialogue", "system"):
                    raise ValueError("環境演出只能由可讀頁的精確原文觸發")
            elif group == "beats":
                text_fx, effect, strength = row["textFx"], row["effect"], row["strength"]
                shot = (row["start"]["kind"] == "shot" and row["chapter"] == "ch13_optics_clash_and_early_notice"
                        and row["scene"]["symbol"] == "bg_old_attic_dark_alone"
                        and effect == "aurelia_inward" and text_fx is None)
                if (row["start"]["kind"] != "dialogue" and not shot) or text_fx not in (None, "amber", "violet"):
                    raise ValueError("VFX 單句顯色 cue 錯誤")
                if effect is None:
                    if not text_fx or type(strength) not in (int,float) or strength != 0.0:
                        raise ValueError("純文字 cue 不含舞台強度")
                elif not good_strength(effect,strength,BEAT_CAPS) or row["scene"]["asset"] is None:
                    raise ValueError("VFX 精神呼應強度或核准背景錯誤")
            elif (row["op"] != "close_blueprints" or row["start"]["kind"] != "narration"):
                raise ValueError("VFX 連戲操作錯誤")
    return config

def key(chapter, kind, text, page=None):
    return (chapter, kind, page, sha(text))

def anchor_key(row, field):
    a = row[field]
    return row["chapter"], a["kind"], a.get("page"), a["sha256"]

class Plan:
    """Compile safe operations from reviewed data; a missing cue fails closed."""
    def __init__(self, data, opening, config, cues, bindings):
        self.stage, self.beats, self.continuity = [], [], []
        self.disabled = []
        if not config or opening is None:
            return
        if config["referenceOpening"] != opening["source"]["pagesSha256"]:
            raise ValueError("VFX 配置對應的 DOS 序章版本不同")
        events = {}
        event_text = {}
        counts = Counter()
        for c in data["chapters"]:
            if c["id"] == "prologue_terminal_04b":
                values = [(key(c["id"], "opening", t, i),t) for i,t in enumerate(opening["pages"],1)]
            else:
                values = [(key(c["id"], b["kind"], b["text"]),b["text"]) for b in c["blocks"]]
            for n,(k,t) in enumerate(values):
                counts[k] += 1
                events[k] = n
                event_text[k] = t
        self.bindings = bindings
        by_id = {c["id"]: c for c in cues}
        for group in ("stage", "beats", "continuity"):
            active = getattr(self, group)
            for row in config[group]:
                start = anchor_key(row, "start")
                scene = row["scene"]
                cue = by_id.get(scene["cueId"])
                if (not cue or cue["chapter"] != row["chapter"] or cue["kind"] != "background"
                        or not re.fullmatch("scene " + re.escape(scene["symbol"]) + r"(?: with [a-z]+)?", cue["text"])):
                    self.disabled.append((row["id"], "場次 cue 不符"));continue
                if counts[start] != 1:
                    self.disabled.append((row["id"], "原文錨點缺失或重複"));continue
                if group == "stage":
                    stop = anchor_key(row, "stop")
                    if counts[stop] != 1 or events[stop] <= events[start]:
                        self.disabled.append((row["id"], "關閉錨點缺失、重複或順序錯誤"));continue
                    if bindings.get(scene["cueId"]) != scene["asset"]:
                        self.disabled.append((row["id"],"缺少精確核准背景綁定"));continue
                if group == "beats" and row["textFx"]:
                    mark = {"amber":"暖橙","violet":"冷紫"}[row["textFx"]]
                    if not event_text[start].startswith("奧蕾莉亞［顯色：" + mark + "］"):
                        self.disabled.append((row["id"], "正文無作者原顯色標記"));continue
                active.append(row)
        # Outward is a human-interaction shot, never a layer over W-17.
        # If a later author revision changes/removes the turn back to people,
        # keep the marked narration color but do not emit the extra beat.
        self.blocked_beats = set()
        for r in self.beats:
            if r["effect"] == "aurelia_outward":
                before = [c for c in self.continuity if c["op"] == "close_blueprints"
                          and c["chapter"] == r["chapter"] and c["scene"] == r["scene"]
                          and events[anchor_key(c,"start")] < events[anchor_key(r,"start")]]
                if not before:
                    self.blocked_beats.add(r["id"])

    @staticmethod
    def at(row, field, event):
        return anchor_key(row, field) == event

    @staticmethod
    def matches_scene(row, scene):
        return row["scene"]["cueId"] == scene

    def stop_ops(self, event):
        return [("stage_fx", "off", 0.0) for r in self.stage if self.at(r,"stop",event)]

    def start_ops(self, event, scene):
        ops = [("stage_fx", r["effect"], r["strength"]) for r in self.stage
               if self.at(r,"start",event) and self.matches_scene(r,scene)]
        for row in self.continuity:
            if self.at(row,"start",event) and self.matches_scene(row,scene):
                ops.append(("blueprints",None))
        return ops

    def beat(self, event, scene):
        ops, color = [], None
        for r in self.beats:
            if not self.at(r,"start",event) or not self.matches_scene(r,scene):
                continue
            if color and r["textFx"] and color != r["textFx"]:
                raise ValueError("同一句不能有兩種文字顯色")
            color = r["textFx"] or color
            sc = r["scene"]
            if r["effect"] and r["id"] not in self.blocked_beats and self.bindings.get(sc["cueId"]) == sc["asset"]:
                ops.append(("beat_fx",r["effect"],r["strength"]))
        return ops,color

def op_script(op):
    """Only our typed stage and beat vocabulary is allowed into generated code."""
    if op[0] == "blueprints" and op[1:] == (None,):
        return "$ iwt_part1_perform('blueprints', None)"
    if op[0] == "stage_fx" and op[1:] == ("off",0.0):
        return "$ iwt_part1_perform('stage_fx', 'off', 0.0)"
    caps = STAGE_CAPS if op[0] == "stage_fx" else BEAT_CAPS if op[0] == "beat_fx" else {}
    if len(op) != 3 or not good_strength(op[1],op[2],caps):
        raise ValueError("未核准 VFX 操作")
    return "$ iwt_part1_perform(" + ", ".join(repr(v) for v in op) + ")"

