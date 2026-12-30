"""Completion of the selected first-part VFX, separate from prior 7 modes.

Exact full-text anchors, approved original scene cues, identity and branch
guards. Witnesses and reverse marks are narrative evidence only; no existing
iwt_traces or plot flags are written. Source text remains immutable.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = Path("writing/part1-vfx-completion.json")
AUTO = object()
HEX64 = re.compile(r"[a-f0-9]{64}")
HEX40 = re.compile(r"[a-f0-9]{40}")
IDENT = re.compile(r"[a-z][a-z0-9_]{0,127}")
CUEID = re.compile(r"cue_[a-f0-9]{32}")
FLAG = re.compile(r"flag_[a-z0-9_]+")
REVERSE = {
    ("aurelia","attic_tea_response"): None,
    ("aurelia","review_vow_button"): None,
    ("aurelia","review_vow_w17"): None,
    ("vera","safe_to_speak"): "01 埃斯特・魏斯",
    ("laurent","exchange_choice"): "04 洛朗",
}
ROUTE_EVENTS = {"review_vow_button":"flag_ch06_button_vow", "review_vow_w17":"flag_ch06_w17_vow"}
ECHO = ("aurelia","first_tea_invite")
TALKERS = {"aurelia":"奧蕾莉亞", "vera":"維拉", "laurent":"洛朗"}

def sha(text):
    return sha256(text.encode("utf-8")).hexdigest()

def read_config(root=ROOT):
    path = Path(root)/CONFIG_PATH
    return validate_config(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else None

def resolve_config(config=AUTO):
    return read_config() if config is AUTO else (validate_config(config) if config is not None else None)

def is_match(regex,value):
    return isinstance(value,str) and bool(regex.fullmatch(value))

def anchor_valid(a):
    if not isinstance(a,dict) or not is_match(HEX64,a.get("sha256")):
        return False
    if a.get("kind") == "menu-response":
        return set(a)=={"kind","sha256","flag","menuSha256"} and is_match(FLAG,a["flag"]) and is_match(HEX64,a["menuSha256"])
    return set(a)=={"kind","sha256"} and a.get("kind") in ("inner","narration","dialogue")

def scene_valid(scene):
    return (isinstance(scene,dict) and set(scene)=={"cueId","symbol","asset"} and is_match(CUEID,scene["cueId"])
            and is_match(IDENT,scene["symbol"]) and scene["symbol"].startswith(("bg_","cg_"))
            and (scene["asset"] is None or is_match(IDENT,scene["asset"])))

def validate_config(cfg):
    if (not isinstance(cfg,dict) or set(cfg)!={"schema","reference","sourceBlob","rules","snow"} or cfg["schema"]!=1
            or not is_match(HEX40,cfg["reference"]) or not is_match(HEX40,cfg["sourceBlob"])):
        raise ValueError("剩餘 VFX 設定來源識別錯誤")
    rules=cfg["rules"]
    if not isinstance(rules,list) or len(rules)>200:
        raise ValueError("剩餘 VFX 列表錯誤")
    ids=set(); modes=set()
    for r in rules:
        common={"id","mode","chapter","anchor","scene","context","note"}
        extra = {"observe":{"strength"},"anomaly":{"strength"},"witness":{"actor","event"},"trace":{"actor","event"},
                 "reverse":{"actor","event","pov"}}
        if (not isinstance(r,dict) or r.get("mode") not in extra or set(r)!=common|extra[r["mode"]]
                or not is_match(IDENT,r["id"]) or r["id"] in ids or not is_match(IDENT,r["chapter"])
                or not anchor_valid(r["anchor"]) or not scene_valid(r["scene"])
                or not isinstance(r["context"],list) or any(not anchor_valid(c) for c in r["context"])
                or not isinstance(r["note"],str) or not r["note"]):
            raise ValueError("剩餘 VFX 精確 cue 格式錯誤")
        ids.add(r["id"])
        mode=r["mode"];a=r["anchor"];sc=r["scene"]
        k=(r["chapter"],a["kind"],a["sha256"],a.get("flag"))
        if k in modes:
            raise ValueError("同一句不得重疊額外 VFX")
        modes.add(k)
        if mode in ("observe","anomaly"):
            strength=r["strength"]
            if (type(strength) not in (int,float) or strength!=(.20 if mode=="observe" else .15)
                    or a["kind"]!="inner" or sc["symbol"].startswith("cg_")
                    or (mode=="observe" and sc["asset"] is None) or (mode=="anomaly" and sc["asset"] is not None)):
                raise ValueError("觀察／認知錯位的固定強度或核准場次錯誤")
        elif mode in ("witness","trace"):
            if ((r["actor"],r["event"])!=ECHO or a["kind"]!="dialogue"
                    or (mode=="trace" and (sc["asset"] is None or not sc["symbol"].startswith("bg_")))):
                raise ValueError("回想證據錯誤；不可臆造顏色或背景")
        else:
            pair=(r["actor"],r["event"])
            if pair not in REVERSE or r["pov"] != REVERSE[pair] or sc["symbol"].startswith("cg_"):
                raise ValueError("反向印記角色／事件錯誤")
            if pair[1] in ROUTE_EVENTS:
                if a["kind"]!="menu-response" or a["flag"]!=ROUTE_EVENTS[pair[1]] or sc["asset"] is None:
                    raise ValueError("反向印記分支必須使用原旗標和核准背景")
            elif pair[0]=="aurelia":
                if a["kind"]!="dialogue" or sc["asset"] is None:
                    raise ValueError("奧蕾莉亞反向敘事必須使用核准場次")
            elif pair[0]=="vera":
                if a["kind"]!="dialogue" or sc["asset"] is not None:
                    raise ValueError("維拉須親口回應，沿用無背景場次")
            elif a["kind"] not in ("inner","narration") or sc["asset"] is not None:
                raise ValueError("角色 POV 反向印記只允許已知目標 UI")
    if len(ids)!=len(rules):
        raise ValueError("重複 VFX 規則")
    snow=cfg["snow"]
    if (not isinstance(snow,dict) or set(snow)!={"effect","scope","canon","note"} or snow["effect"]!="snow"
            or snow["scope"]!="rehearsal_only" or snow["canon"] is not False or not isinstance(snow["note"],str)):
        raise ValueError("第一部雪景只可獨立非正史試演")
    return cfg

def key(chapter,kind,text,flag=None,menu_sha=None):
    return chapter,kind,sha(text),flag,menu_sha

def akey(chapter,a):
    return chapter,a["kind"],a["sha256"],a.get("flag"),a.get("menuSha256")

class Plan:
    def __init__(self,data,config,cues,bindings,menu_parts):
        self.rules=[];self.disabled=[]
        if not config:
            return
        events={}; counts=Counter(); positions={}; chapter_by_id={c["id"]:c for c in data["chapters"]}
        for c in data["chapters"]:
            for n,b in enumerate(c["blocks"]):
                if b["kind"] == "menu":
                    msha=sha(b["text"])
                    for _,_,flag,responses in menu_parts(b["text"]):
                        for m,t in enumerate(responses):
                            k=key(c["id"],"menu-response",t,flag,msha)
                            counts[k]+=1;events[k]=t;positions[k]=(n,m)
                else:
                    k=key(c["id"],b["kind"],b["text"])
                    counts[k]+=1;events[k]=b["text"];positions[k]=(n,-1)
        by_id={c["id"]:c for c in cues}
        for r in config["rules"]:
            cid=r["chapter"];sc=r["scene"];k=akey(cid,r["anchor"]);mode=r["mode"]
            scene=by_id.get(sc["cueId"])
            if (not scene or scene["chapter"]!=cid
                    or not re.fullmatch("scene "+re.escape(sc["symbol"])+r"(?: with [a-z]+)?",scene["text"])
                    or scene["kind"]!=("cg" if sc["symbol"].startswith("cg_") else "background")):
                self.disabled.append((r["id"],"場次不符"));continue
            if counts[k]!=1:
                self.disabled.append((r["id"],"原句缺失或重複"));continue
            parents=[akey(cid,a) for a in r["context"]]
            if any(counts[p]!=1 or positions[p]>=positions[k] for p in parents):
                self.disabled.append((r["id"],"敘事先決證據缺失或順序錯誤"));continue
            if sc["asset"] is not None and bindings.get(sc["cueId"])!=sc["asset"]:
                self.disabled.append((r["id"],"沒有精確核准背景綁定"));continue
            if mode in ("witness","reverse"):
                actor=r["actor"];text=events[k]
                if mode=="reverse" and r["pov"]:
                    if actor=="vera" and not re.match(r"^維拉\s+「", text):
                        self.disabled.append((r["id"],"回應者不是維拉"));continue
                    if not chapter_by_id[cid]["view"].startswith("敘事視角｜"+r["pov"]):
                        self.disabled.append((r["id"],"視角不是受影響者"));continue
                elif not re.match("^"+re.escape(TALKERS[actor])+r"(?:［[^］]+］)?\s+「",text):
                    self.disabled.append((r["id"],"發言者不是受影響者"));continue
            self.rules.append(r)
        if not any(r["mode"]=="witness" for r in self.rules):
            self.rules=[r for r in self.rules if r["mode"]!="trace"]
        # No inferred gameplay trace or remembered trait is granted by a witness.

    def before(self,event,scene):
        ops=[]
        for r in self.rules:
            if akey(r["chapter"],r["anchor"]) != event or r["scene"]["cueId"] != scene:
                continue
            mode=r["mode"]
            if mode in ("observe","anomaly"):
                ops.append(("beat_fx","nora_observe" if mode=="observe" else "anomaly",r["strength"]))
            elif mode=="trace":
                ops.append(("trace_fx",r["actor"],r["event"]))
            elif mode=="reverse":
                ops.append(("reverse_fx",r["actor"],r["event"]))
        return ops

    def after(self,event,scene):
        ops=[]
        for r in self.rules:
            if akey(r["chapter"],r["anchor"]) != event or r["scene"]["cueId"] != scene:
                continue
            if r["mode"]=="witness":
                ops.append(("memory_fx",r["actor"],r["event"]))
            elif r["mode"]=="reverse":
                ops.append(("reverse_mark",r["actor"],r["event"]))
        return ops

def op_script(op):
    if op==("beat_fx","nora_observe",.20) or op==("beat_fx","anomaly",.15):
        pass
    elif len(op)==3 and op[0] in ("memory_fx","trace_fx") and op[1:]==ECHO:
        pass
    elif len(op)==3 and op[0] in ("reverse_fx","reverse_mark") and op[1:] in REVERSE:
        pass
    else:
        raise ValueError("未核准剩餘 VFX operation")
    return "$ iwt_part1_perform("+", ".join(repr(v) for v in op)+")"

