"""Check the actual trace rules and the writer's six lines without an SDK."""
import ast
from itertools import permutations
import re
import textwrap

from build_opening import ROOT
from check_runtime import table


def check_traces(check):
    cards = table("traces.rpy", "iwt_cards")
    identity = {
        "vera": ("維拉", "V.STEIN"),
        "mila": ("米拉", "M.STEIN"),
        "laurent": ("洛朗", "T.LAURENT"),
        "gideon": ("基甸", "G.VOSS"),
        "aurelia": ("奧蕾莉亞", "A.WEBER"),
    }
    check({k: (v["name"], v["code"]) for k, v in cards.items()} == identity, "trace identities")
    check(len({c["note"] for c in cards.values()}) == 5, "distinct notebook entries")
    play = (ROOT / "docs/play.md").read_text(encoding="utf-8")
    lines = play.split("## 同一個選擇", 1)[1].split("## ", 1)[0]
    phrases = dict(re.findall(r"^\| (\S+) \| ([^|]+) \|$", lines, re.M))

    # Test the pure functions from the engine file, without evaluating screens.
    path = ROOT / "game/traces.rpy"
    block = path.read_text(encoding="utf-8").split("init python:", 1)[1].split("\nscreen ", 1)[0]
    tree = ast.parse(textwrap.dedent(block))
    tree.body = [s for s in tree.body if isinstance(s, ast.FunctionDef)
                 and s.name in {"iwt_learn", "iwt_stay_line", "iwt_revisit", "iwt_night_line"}]
    namespace = {"iwt_stay_lines": table("traces.rpy", "iwt_stay_lines"), "__builtins__": {"len": len, "tuple": tuple, "ValueError": ValueError, "str": str}}
    exec(compile(tree, str(path), "exec"), namespace)
    remember, line = namespace["iwt_revisit"], namespace["iwt_night_line"]
    count = 0
    for length in range(len(cards) + 1):
        for state in permutations(cards, length):
            count += 1
            speaker = identity[state[-1]][0] if state else "起初"
            check(line(state) == phrases[speaker], "stay phrase " + speaker)
            if length > 1:
                check(namespace["iwt_stay_line"](state) == phrases["起初"], "implicit multiple voices")
            for key in cards:
                updated = remember(state, key)
                prior = list(state)
                if key in prior:
                    prior.remove(key)
                check(updated == tuple(prior + [key]), f"trace order {state} + {key}")
                check(line(updated) == phrases[identity[key][0]], "trace voice " + key)
    try:
        remember(("vera",), "back")
    except ValueError:
        pass
    else:
        raise ValueError("unknown card accepted")
    print(f"OK 6 phrases, {count} ordered trace states, {count * len(cards)} transitions")
