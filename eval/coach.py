"""Five deterministic answers about a game, from its records (docs/REFOCUS.md §3.5, Phase 1 step 9): no LLM, no
re-simulation, nothing that is not in the records. Each statement cites the record it comes from: [L<line> <time>] (the
records file's line, Gary's clock: frame / 24 as in the game's log) and #<id> on the trace's linked records
(gary/decision_log.py link). Each answer ends with the viewer command for its moment (viewer/watch.py; the viewer's
clock is the replay's, 42 ms a frame).

  1  Why this opening and build order?                 the style decision, the card held (or log-only), its milestones
                                                        against Gary's own decisions of them, up to the minute asked
  2  What did you think I was doing at minute M, and    the plan belief's last sample by M (its odds and what it
     from what evidence?                                read: seen, confirmed absent, unscouted) and the trunk's
                                                        branch score on it (P_pro, its cell, the contrast)
  3  Why did you build / tech / expand (or delay) at M?  the macro's decisions in [M, M + 1 min): who chose (the model's
                                                        dice, the card, the trunk, a rule), what was set aside and why,
                                                        each order's fate, a trunk item's chain up to its belief
  4  Why did your army attack / hold / pull back at M?   the commit model's decisions in [M - 30 s, M] (its odds, the
                                                        inputs they rest on), the army's sends, the role layer's orders
                                                        in contact; "no army decision" when there was none
  5  Why did you miss a defense / supply / timing at M?  a supply block at M (the depot's decisions and fates before it,
                                                        who had the hands, the macro's waits), a card milestone late,
                                                        own losses with no army near

The answers are written for a Brood War player, in plain words: no model ids, directive or milestone keys, or tags
(the tables of words below; a new key falls back to its name un-coded). The citations keep the records' own lines.

--baseline prints instead what eval/why.py shows for the same question and window (the pre-Phase-1 way of answering:
its records' kinds only, decision, order, hands, note, seen, belief, death), for the blind evaluation (eval/blind.py).

    python -m eval.coach runs/league/TK293a4/"Attitude SE 2.1"/<game>.records.jsonl --ask 2 --minute 7.5
    python -m eval.coach <game> --ask all --minute 6
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

PRE_PHASE1 = ("decision", "order", "hands", "note", "seen", "belief", "death")    # the record kinds before Phase 1
# each race's supply provider (Q5's supply block: the decisions and orders before it)
SUPPLY = {"T": "Supply Depot", "P": "Pylon", "Z": "Overlord"}
UNITS_T = {"SCV", "Marine", "Firebat", "Medic", "Ghost", "Vulture", "Siege Tank", "Goliath", "Wraith", "Dropship",
           "Science Vessel", "Battlecruiser", "Valkyrie", "Nuclear Missile"}
# (every race's units: Q3 lists buildings, research and expansions one by one and counts the units)
UNITS = UNITS_T | {"Probe", "Zealot", "Dragoon", "High Templar", "Dark Templar", "Archon", "Dark Archon", "Reaver",
                   "Shuttle", "Observer", "Scout", "Carrier", "Arbiter", "Corsair", "Interceptor", "Scarab",
                   "Drone", "Zergling", "Hydralisk", "Lurker", "Mutalisk", "Guardian", "Devourer", "Scourge", "Queen",
                   "Ultralisk", "Defiler", "Overlord", "Infested Terran"}
TECH_SEEN = ("Lair", "Spire", "Hydralisk Den", "Queen's Nest", "Hive", "Evolution Chamber", "Lurker", "Mutalisk",
             "Hydralisk", "Defiler Mound", "Greater Spire")
# the tech Q2 lists as seen, by the enemy's race (a Zerg Gary against the Terran: docs/ZVT_TRUNK.md §8)
TECH_SEEN_BY = {"Z": TECH_SEEN,
                "T": ("Factory", "Machine Shop", "Starport", "Control Tower", "Armory", "Academy", "Engineering Bay",
                      "Science Facility", "Medic", "Vulture", "Siege Tank", "Goliath", "Wraith", "Science Vessel"),
                "P": ("Cybernetics Core", "Stargate", "Robotics Facility", "Citadel of Adun", "Templar Archives",
                      "Forge", "Observatory", "Corsair", "Dark Templar", "Reaver", "High Templar")}
RACE_WORDS = {"T": "Terran", "Z": "Zerg", "P": "Protoss"}
MAX_LINES = 14             # an answer's decisions listed at most (the rest counted)

# The answers speak to a Brood War player: plain words for the records' internal names (model ids, directive and
# milestone keys, tags), every one with a fallback that only un-codes the name, so a new key still reads.
TECH_WORDS = {"spire first": "mutalisks first", "lurker first": "lurkers first", "hydralisks": "mass hydralisks",
              "zergling pressure": "zergling pressure", "other": "something else",
              # (the Terran's plans, TvZ_T: a Zerg Gary's guesses; docs/ZVT_TRUNK.md §8)
              "standard bio": "marines and medics", "Factory and vultures": "Factory play with vultures",
              "Factory and Starport": "Factory and Starport play (vultures and wraiths)",
              "two-Barracks marines": "a two-Barracks marine rush",
              "Factory and vultures+Factory and Starport": "Factory play (vultures, or vultures and wraiths)"}
DIRECTIVE_WORDS = {"PREP_VS_LURKER": ("the anti-lurker plan", "Siege Mode and tanks, then a Starport, a Science "
                                                              "Facility and Science Vessels to see burrowed lurkers"),
                   "PREP_VS_MUTA": ("the anti-mutalisk read", "watched only: the turrets and anti-air are the build "
                                                              "model's own"),
                   "PREP_VS_DEN": ("the anti-Hydralisk-Den read", "a Robotics Facility, an Observatory and an Observer to "
                                                                  "see burrowed lurkers"),
                   "PREP_VS_MECH": ("the anti-mech read", "a Spire, then Scourge against the Terran's Factory play"),
                   "PREP_VS_BIO": ("the anti-bio read", "a Hydralisk Den, then Lurker Aspect against marines and medics")}
RING_WORDS = ("no {first} yet", "fewer {unit}s than bases", "fewer {unit}s than twice the bases", "the {unit} ring had")
MILESTONE_WORDS = {"rax1": "first Barracks", "rax2": "second Barracks", "rax3": "third Barracks",
                   "gas1": "first Refinery", "cc2": "natural Command Center", "ebay": "Engineering Bay",
                   "bunker": "first Bunker", "factory": "first Factory", "factory2": "second Factory",
                   "starport": "first Starport", "academy": "Academy", "stim": "Stim Packs",
                   "range": "marine range (U-238 Shells)", "shop": "first Machine Shop"}
LATE_WORDS = {"odds": "Gary's build model kept choosing other things", "money": "it waited for money",
              "hands": "no worker was free to build it", "busy": "the building that makes it was busy"}
COMMIT_WORDS = {"keep": "keep its current orders", "engage": "attack", "move": "move"}
DOING_WORDS = {"none": "no orders", "engage": "attacking", "move": "moving"}
INTENT_WORDS = {"DEFEND_BASE": "defend its base", "ATTACK": "attack", "RETREAT": "pull back", "GATHER": "gather",
                "HOLD": "hold where it stood"}
LAYER_WORDS = {"roles": "fight micro", "army": "the army's orders", "calm": "out-of-fight movement"}
HANDS_WORDS = {"free": "idle", "macro": "production", "roles": "fight micro", "roles:queued": "fight micro",
               "executor:mine": "sending workers to mine", "executor:gas": "sending workers to gas",
               "executor:parked": "walking a builder ahead", "executor:transfer": "moving workers to a new base",
               "executor:hotkey": "hotkeys", "executor:rerally": "rally points", "motor:groups": "control groups",
               "army": "army orders", "army:calm": "moving units out of fights", "scout": "scouting",
               "army_order": "army orders", "build": "building", "gas": "sending workers to gas",
               "mine": "sending workers to mine", "fight_cmd": "fight micro"}
WHY_WORDS = {"the card's milestone is due (strict)": "a building of the build order was due",
             "its money: held in the card's reserve": "its money was set aside for the build order"}
FATE_WORDS = {"sent": "ordered", "handed": "handed to a worker", "retried": "tried again", "refused": "refused",
              "waiting": "waiting", "dropped": "dropped", "placed": "placed", "ordered": "started"}


def listing(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def directive(name: str) -> str:
    return DIRECTIVE_WORDS.get(name, (name.replace("_", " ").lower(), ""))[0]


def tech_words(k: str) -> str:
    """A tech in words; "A+B" (a table's merged tech, PvZ's Den): either (a merged tech with its own words: those)."""
    return TECH_WORDS[k] if "+" in k and k in TECH_WORDS else " or ".join(TECH_WORDS.get(x, x) for x in k.split("+"))


def foe(g: "Game") -> str:
    """The enemy's race in words ("Zerg", "Terran", "Protoss")."""
    return RACE_WORDS.get(g.enemy, "Zerg")


def meta_foe(meta: dict | None) -> str:
    """The enemy's race in words from a table's meta (its matchup and race; older tables: Zerg)."""
    if meta and meta.get("matchup") and meta.get("race"):
        a, b = meta["matchup"].split("v")
        return RACE_WORDS.get(b if a == meta["race"] else a, "Zerg")
    return "Zerg"


def milestone(key: str) -> str:
    return MILESTONE_WORDS.get(key, key)


def late_words(tag: str) -> str:
    """A card tag in words: "on time", or "late: <why>" for delayed(<why>)."""
    if tag.startswith("delayed(") and tag.endswith(")"):
        why = tag[len("delayed("):-1]
        return "late: " + LATE_WORDS.get(why, why)
    return tag


def hands(owner: str) -> str:
    """Whose turn Gary's clicks were on, in words."""
    if owner.startswith("rule:"):
        return f"the {owner[len('rule:'):]} rule"
    return HANDS_WORDS.get(owner, owner.replace("_", " ").replace(":", " "))


def fate_words(fate: str, why: str) -> str:
    """An order's fate and its reason, in words."""
    why = "" if why.startswith("to the hands") else WHY_WORDS.get(why, why)
    return FATE_WORDS.get(fate, fate) + (f" {why}" if why.startswith("at ") else f" ({why})" if why else "")


def coded(s: str) -> str:
    """An intent or layer code in words (ARMY_ATTACK -> attack, rule:load -> load rule)."""
    s = s.replace("ARMY_", "").replace("_", " ").lower()
    return f"the {s[len('rule:'):]} rule" if s.startswith("rule:") else LAYER_WORDS.get(s, s)


def set_aside(why: str) -> str:
    """Why the macro passed an option over, in words (the decision's "over" reasons)."""
    if "the trunk's cap for this minute (" in why:        # (gary/agent/macro.py plan: option trunkcaps)
        cap, name = why.split("the trunk's cap for this minute (", 1)[1].rstrip(")").split(", ", 1)
        return f"held at the pros' {cap} for this minute under {directive(name)}"
    for pre, say in (("also waits: ", "waiting: "), ("waits: ", "waiting: "), ("can't now: ", "not possible: ")):
        if why.startswith(pre):
            return say + why[len(pre):]
    if why.startswith("under half the odds of "):
        return "much less likely than the " + why[len("under half the odds of "):].replace(", which it waits for",
                                                                                         ", which it was waiting to make")
    if why.startswith("rule: its money held for the trunk's "):     # (option trunkhold)
        return "its money kept for the trunk's " + why[len("rule: its money held for the trunk's "):]
    if why.startswith("rule: card:"):
        return "not in the build order it followed"
    if why.startswith("rule: "):
        return "a rule: " + why[len("rule: "):]
    return {"rule": "a rule", "queued already": "already queued"}.get(why, why)


def pixels_to_tiles(text: str) -> str:
    """The army's notes give map pixels; the answers give tiles, as the rest do."""
    import re
    return re.sub(r"\((\d+), (\d+)\)", lambda m: f"({int(m[1]) // 32},{int(m[2]) // 32})", text)


def clock(f: float) -> str:
    s = f / 24
    return f"{int(s // 60)}:{int(s % 60):02d}"


def rep_s(f: float) -> float:
    """The replay's clock (the viewer's): 42 ms a frame."""
    return f * 42 / 1000


@dataclass
class Answer:
    q: int
    title: str
    at_f: int
    lines: list[str] = field(default_factory=list)
    cites: list[dict] = field(default_factory=list)
    viewer: str = ""

    def say(self, text: str, *recs: dict) -> None:
        refs = " ".join(self.ref(r) for r in recs if r)
        self.lines.append(text + (f" {refs}" if refs else ""))

    def ref(self, r: dict) -> str:
        self.cites.append({"line": r["_line"], "f": r["f"], **({"id": r["id"]} if "id" in r else {})})
        return f"[{'#' + str(r['id']) + ' ' if 'id' in r else ''}L{r['_line']} {clock(r['f'])}]"

    def text(self) -> str:
        return "\n".join([f"Q{self.q} {self.title}"] + [f"  {s}" for s in self.lines]
                         + ([f"  watch: {self.viewer}"] if self.viewer else []))


class Game:
    """One game's records (with their file lines), its trace, replay and POV paths."""

    def __init__(self, path: str | Path, side: str | None = None):
        p = Path(path)
        if p.suffix == ".rep":
            p = p.with_name(p.stem + ".records.jsonl")
        self.path = p
        self.rows: list[dict] = []
        for i, s in enumerate(p.read_text(encoding="utf-8").splitlines(), start=1):
            r = json.loads(s)
            if "f" in r:
                r["_line"] = i
                self.rows.append(r)
        self.side = side or self._side()
        self.mine = [r for r in self.rows if r.get("side") == self.side]
        self.by_id = {r["id"]: r for r in self.mine if "id" in r}
        base = str(p)[:-len(".records.jsonl")]
        self.rep, self.pov, self.trace_path = Path(base + ".rep"), Path(base + ".pov.jsonl"), Path(base + ".trace.jsonl")
        self._trace = None
        self.end_f = max((r["f"] for r in self.rows), default=0)

    def _side(self) -> str:
        """Gary's side when not given: the one side in the records (a live game's), else the build's prefix in the
        file's name (gt, gz, gp: a league game's first player), else Terran."""
        sides = {r.get("side") for r in self.rows} - {None}
        if len(sides) == 1:
            return sides.pop()
        name = self.path.name.lower()
        for pre, race in (("gt", "T"), ("gz", "Z"), ("gp", "P")):
            if name.startswith(pre) and race in sides | {race}:
                return race
        return "T" if not sides or "T" in sides else sorted(sides)[0]

    @property
    def enemy(self) -> str:
        """The enemy's race: the other side in the records, else the trunk's belief model's matchup ("PvZ_P_..."), else
        the race of the units Gary saw, else Zerg."""
        other = {r.get("side") for r in self.rows} - {None, self.side}
        if other:
            return other.pop()
        for r in self.mine:
            m = str(r.get("model") or "")
            if r.get("kind") == "plan_belief" and len(m) > 3 and m[1] == "v":
                return m[2] if m[0] == self.side else m[0]
        from gary.races import ENEMY
        for r in self.mine:
            if r.get("kind") == "seen":
                for t in ([r["type"]] if r.get("type") else list(r.get("types") or {})):
                    races = [k for k, e in ENEMY.items() if t in e.names.values()]
                    if len(races) == 1:
                        return races[0]
        return "Z"

    @property
    def matchup(self) -> str:
        """The matchup as the styles and the pros' data name it: "TvZ", "PvZ", "PvT", "TvT" (P before T before Z)."""
        return "v".join(sorted((self.side, self.enemy)))

    def trace(self) -> list[dict]:
        if self._trace is None:
            self._trace = []
            if self.trace_path.exists():
                for s in self.trace_path.read_text(encoding="utf-8").splitlines()[1:]:
                    r = json.loads(s)
                    if "frame" in r:
                        self._trace.append(r)
        return self._trace

    def where(self, kind: str | tuple, f0: float = 0, f1: float = 1e12, **eq) -> list[dict]:
        kinds = (kind,) if isinstance(kind, str) else kind
        return [r for r in self.mine if r["kind"] in kinds and f0 <= r["f"] < f1
                and all(r.get(k) == v for k, v in eq.items())]

    def viewer(self, f: float, q: int) -> str:
        rel = lambda x: str(x.relative_to(REPO)) if x.is_relative_to(REPO) else str(x)
        s = max(0, int(rep_s(f)) - 10)
        pov = f' --pov "{rel(self.pov)}"' if self.pov.exists() else ""
        return f'python viewer/watch.py "{rel(self.rep)}"{pov} --record q{q}.mp4 --from {s} --to {s + 40}'


def _name(r: dict) -> str:
    return (r.get("choice") or "").rsplit(" (", 1)[0]


def is_building_or_tech(choice: str | None) -> bool:
    """A macro decision of a building (but a depot), research, an upgrade or an expansion (the predictions' "next")."""
    if not choice:
        return False
    c = choice.rsplit(" (", 1)[0]
    return c not in UNITS and c not in SUPPLY.values()


def _who(by: str) -> str:
    """Who chose, in words, from a decision's by."""
    import re
    if by.startswith("trunk:"):
        name, _, rest = by[len("trunk: "):].partition(" ")
        m = re.match(r"\(pros (\d+%) of (\d+) games\)", rest)
        return directive(name) + (f" ({m[1]} of {m[2]} pro games in that spot did it)" if m else
                                  f" {rest}" if rest else "")
    if by.startswith("card:"):
        m = re.search(r"style (\d+), (.+?) #\d+ due at (\d+) s", by)
        if m:
            s = int(m[3])
            return f"the pros' style-{m[1]} build order ({m[2]} due at {s // 60}:{s % 60:02d})"
        return "the pros' build order"
    if by in ("dice", "favorite", "draw"):
        return "Gary's build model"
    if by.startswith("rule: its odds summed to") or by.startswith("rule: expansion odds summed to"):
        return "Gary's build model, once its chances for it had added up over time"
    if by.startswith("rule:"):
        return "a fixed rule (" + by[len("rule: "):] + ")"
    return by


def _fates(g: Game, d: dict, f1: float) -> list[dict]:
    """A macro decision's orders: by the trace's ids where it has them, else the same item's order records within 40 s
    (the macro's own: handed, queued, waiting, dropped) and the executor's (dropped: couldn't be built)."""
    if "id" in d:
        kids = [r for r in g.mine if r.get("parent") == d["id"]]
        if kids:
            return kids
    name = _name(d)
    out = []
    for r in g.where("order", d["f"], min(f1, d["f"] + 40 * 24)):
        what = r["what"].rsplit(" (", 1)[0]
        if r.get("fate") != "sent" and what == name and r.get("by") in ("macro", "executor", "card"):
            out.append(r)
        elif r.get("fate") == "sent" and what in (f"place {name}", f"research {name}", f"upgrade {name}"):
            # (the order to the game: the building placed, the research or upgrade started)
            out.append({**r, "fate": "placed" if what.startswith("place") else "ordered", "why": f"at {clock(r['f'])}"})
            break
    return out


def _chain(g: Game, r: dict) -> list[dict]:
    """A linked record's ancestors (parent first)."""
    out, seen = [], set()
    while "parent" in r and r["parent"] in g.by_id and r["parent"] not in seen:
        seen.add(r["parent"])
        r = g.by_id[r["parent"]]
        out.append(r)
    return out


def sighting_words(g: Game, r: dict) -> str:
    """A late_sighting record (option trunklate, gary/agent/trunk.py LATE_SIGHT) in a player's words."""
    sel = next((x for x in g.mine if x.get("kind") == "branch_select" and x.get("parent") == r["id"]), None)
    st = next((x for x in g.mine if x.get("kind") == "strategy_state" and sel and x.get("parent") == sel["id"]), None)
    what = r.get("seen") or "unit"
    out = (f"At {clock(r['f'])} Gary saw {'an' if what[0] in 'AEIOU' else 'a'} {what} itself, after 10:00, when its "
           f"guess at the {foe(g)}'s plan has no more samples; it read that as {tech_words(r.get('tech') or '')} for certain "
           f"and asked the pros' table about {directive(r['directive'])} once more")
    if sel is not None and "p_pro" in sel:
        out += f": {sel['p_pro']:.0%} of {sel['n']} pro games in that spot did"
    if st is not None:
        out += f", so Gary began it ({listing([f'{k} {n}s' if k > 1 else n for n, k in st['items']])})"
    elif sel is not None:
        out += ", too few to begin it"
    return out + "."


def _table(name: str | None) -> dict | None:
    if not name:
        return None
    p = REPO / "runs" / "selector" / name
    return json.loads(p.read_text(encoding="utf-8"))["meta"] if p.exists() else None


def _style_name(meta: dict, style: str) -> str:
    """An own style by its name in the matchup's catalogue (gary/styles.py), else by its number."""
    try:
        from gary.styles import catalog
        c = catalog(meta.get("matchup", ""), meta.get("race", ""))
        return c["names"][int(style)] if c and int(style) in c["names"] else f"style {style}"
    except Exception:  # noqa: BLE001 - words only
        return f"style {style}"


def _eco_words(spec: dict, i: int) -> str:
    """A coarse economy bucket in words: "on 2 bases", "20-29 SCVs" (train/pro_branch.py ECO)."""
    b = spec["buckets"]
    unit = "base" if spec.get("name") == "bases" else spec["count"][0]
    lo, hi = ([None] + b)[i], (b + [None])[i]
    if spec.get("name") == "bases":
        n = lambda k: f"{k} base{'s' if k != 1 else ''}"
        if hi is None:
            return f"on {lo}+ bases"
        lo = 1 if lo is None else lo
        return f"on {n(lo)}" if hi == lo + 1 else f"on {lo}-{hi - 1} bases"
    return f"under {hi} {unit}s" if lo is None else f"{lo}+ {unit}s" if hi is None else f"{lo}-{hi - 1} {unit}s"


def _cell_words(cell: str | None, meta: dict | None) -> str:
    """A table cell's key in words: how likely the tech was thought, whether the main was scouted, what of each chain
    Gary had, the time; "" when there is no cell."""
    if not cell:
        return ""
    kv = dict(x.split("=") for x in cell.split("|"))
    out = []
    if meta:
        b = meta["buckets"]
        i = int(kv.get("belief", 0))
        lo, hi = ([0.0] + b)[i], (b + [1.0])[i]
        out.append(f"{tech_words(meta['tech'])} rated {lo:.0%}-{hi:.0%} likely")
        if "looked" in kv:
            out.append(f"the {meta_foe(meta)} main scouted" if kv["looked"] == "1" else f"the {meta_foe(meta)} main not scouted")
        own = meta.get("own_state") or {}
        if own.get("kind") == "ring" and "a" in kv:          # (the ring's position: train/pro_branch.py ring_position)
            out.append(RING_WORDS[min(int(kv["a"]), 3)].format(**own))
        for letter, chain in zip("abcdefgh", [] if own.get("kind") == "ring" else meta.get("chains", [])):
            if letter in kv:
                k = int(kv[letter])
                out.append(f"{listing(chain[:k])} built" if k else f"no {chain[0]} yet")
        if "style" in kv and kv["style"] != "?":          # (a v2 table's own style, docs/PHASE3_AUDIT.md §5)
            out.append(f"playing {_style_name(meta, kv['style'])}")
        if "eco" in kv and kv["eco"] != "?" and meta.get("eco"):
            out.append(_eco_words(meta["eco"], int(kv["eco"])))
        if "minute" in kv:
            m = [clock(x * 24) for x in meta["minutes"]]
            i = int(kv["minute"])
            out.append(f"before {m[0]}" if i == 0 else f"after {m[-1]}" if i == len(m) else
                       f"between {m[i - 1]} and {m[i]}")
    return ", ".join(out) or cell


# --- Q1 ------------------------------------------------------------------------------------------------------------

def q1(g: Game, minute: float | None = None) -> Answer:
    f1 = int((minute if minute is not None else 8.0) * 1440)
    a = Answer(1, "Why this opening and build order?", f1)
    st = next(iter(g.where("decision", layer="style")), None)
    if st:
        how = {"roll": "picked at random, as often as the pros play each style in this matchup",
               "told": "told to play it", "chosen": "chosen by its style selector"}.get(st["by"], st["by"])
        from gary.styles import catalog
        cat = catalog(g.matchup, g.side) or {"names": {}, "shares": {}}
        name, share = cat["names"].get(st["choice"]), cat["shares"].get(st["choice"])
        a.say(f"Gary played style {st['choice']}{f' ({name})' if name else ''}, {how}"
              + (f" ({share:.0%} of modern pro games)" if share else "") + ".", st)
    held = next(iter(g.where("strategy_state", transition="card")), None)
    tags = g.where("card")
    card, card_id = None, None
    if held:
        card = [{"item": i, "n": n, "t": t, "tol": tol} for i, n, t, tol in held["milestones"]]
        card_id = held["card_id"]
        src = held["source"] or "style"
        a.say("It followed a build order "
              + ("strictly: each building at its time, nothing else of the kind on the side"
                 if held["adherence"] == "strict" else "loosely: each building asked for when due, unlikely extras left out")
              + (f", the pros' build for style {card_id.rsplit(' ', 1)[1]}" if src == "style" and card_id else
                 f", taken from {src}") + ".", held)
    elif tags:
        card_id = tags[0]["card"]
        try:
            from gary.agent.strategy import from_style
            card = list(from_style(g.matchup, g.side, int(card_id.rsplit(" ", 1)[1])).card)
        except Exception:
            card = None
        a.say(f"Gary's build model chose every building itself; for the record each choice was compared with the "
              f"pros' build for style {card_id.rsplit(' ', 1)[1]} (on time, or late and why), which changed nothing.",
              tags[0])
    else:
        a.say("No build order in this game's records: Gary's build model decided the opening alone.")
    if card:
        decs = [d for d in g.where("decision", 0, f1, layer="macro") if d.get("choice")]
        counts: dict[str, int] = {}
        first: dict[tuple, dict] = {}
        for d in decs:
            n = _name(d)
            n = "Command Center" if n == "expand" else n
            counts[n] = counts.get(n, 0) + 1
            first.setdefault((n, counts[n]), d)
        shown = 0
        for m in card:
            if m["t"] * 1000 / 42 > f1 * 1.0 and shown >= 4:
                break
            d = first.get((m["item"], m["n"]))
            due = f"{int(m['t']) // 60}:{int(m['t']) % 60:02d}"
            if d is None:
                a.say(f"{m['item']} #{m['n']} (the pros' usual time {due}, 9 in 10 within {m['tol']:.0f} s): "
                      f"not chosen by {clock(f1)}.")
            else:
                tag = next((t for t in tags if t["f"] == d["f"] and t.get("item") == m["item"]), None)
                a.say(f"{m['item']} #{m['n']} (the pros' usual time {due}): chosen at {clock(d['f'])} by {_who(d['by'])}"
                      + (f", which rated it {d['p']:.0%}" if "p" in d else "") + ".", d, tag)
            shown += 1
        late = [t for t in tags if "milestone" in t and t["f"] < f1 and t["tag"] != "on time"]
        for t in late[:4]:
            due = int(t["due_s"])
            a.say(f"The {milestone(t['milestone'])}, due by {due // 60}:{due % 60:02d}, was "
                  + late_words(t["tag"]) + ".", t)
    a.viewer = g.viewer(min(f1, 180 * 24), 1)
    return a


# --- Q2 ------------------------------------------------------------------------------------------------------------

def q2(g: Game, minute: float) -> Answer:
    f = int(minute * 1440)
    a = Answer(2, f"What did you think the {foe(g)} was doing at {clock(f)}, and from what evidence?", f)
    pb = [r for r in g.where(("plan_belief", "plan"), 0, f + 1)]
    if not pb:
        a.say(f"Gary had no guess at the {foe(g)}'s plan by {clock(f)} (it makes its first at 2:30).")
    else:
        b = max(pb, key=lambda r: (r["f"], r["kind"] == "plan_belief"))
        odds = "; ".join(f"{'something else' if k == 'other' else k} {p:.0%}" for k, p in b["odds"][:3])
        tech = ", ".join(f"{tech_words(k)} {p:.0%}" for k, p in sorted(b["tech"].items(), key=lambda kv: -kv[1])
                         if p >= 0.02)
        a.say(f"At {clock(b['f'])} Gary's guess at the {foe(g)}'s plan: {odds}. By what comes first: {tech}.", b)
        ev = b.get("evidence") or {}
        tech_seen = TECH_SEEN_BY.get(g.enemy, TECH_SEEN)
        seen = [r for r in g.where("seen", 0, f + 1) if r.get("type") in tech_seen
                or any(t in tech_seen for t in (r.get("types") or {}))]
        firsts: dict[str, dict] = {}
        for r in seen:
            for t in ([r["type"]] if r.get("type") else [t for t in r["types"] if t in tech_seen]):
                firsts.setdefault(t, r)
        if firsts:
            a.say("What Gary had seen: " + "; ".join(f"{'an' if t[:1] in 'AEIOU' else 'a'} {t} at {clock(r['f'])} "
                                                     + ("at a base" if str(r.get("near", "")).startswith("base") else
                                                        "out on the map")
                                                     for t, r in firsts.items()) + ".", *firsts.values())
        if ev.get("plan_tech_first_f") is not None:
            a.say(f"Gary first saw that plan's tech at {clock(ev['plan_tech_first_f'])}.")
        if ev:
            cover = ev.get("main_cover") or 0.0
            saw = (f"saw {cover:.0%} of it" if cover >= 0.01 else "only glimpsed its edge")
            if not ev.get("main_known"):
                a.say(f"Gary did not yet know where the {foe(g)}'s main was, so it had not scouted it.")
            elif ev.get("main_look_f") is None:
                a.say(f"Gary knew where the {foe(g)}'s main was but had never looked inside it.")
            elif b.get("looked"):
                if not firsts:
                    a.say(f"Gary's last look at the {foe(g)} main, at {clock(ev['main_look_f'])}, {saw} and found none of "
                          "that tech, so it counted it as not there.")
                else:
                    a.say(f"Gary's last look at the {foe(g)} main was at {clock(ev['main_look_f'])} ({saw}).")
            else:
                a.say(f"Gary had not really scouted the {foe(g)} main: its last look, at {clock(ev['main_look_f'])}, {saw}, "
                      "so tech it had not seen could still be there.")
        sel = [r for r in g.where("branch_select", 0, f + 1) if r.get("parent") == b.get("id") and "p_pro" in r]
        for s in sel:
            meta = _table(s.get("table"))
            took = s["chosen"] != "none"
            name, what = DIRECTIVE_WORDS.get(s["branch"], (directive(s["branch"]), ""))
            tech = tech_words(meta["tech"]) if meta else "that tech"
            here = _cell_words(s["cell"], meta)
            line = (f"Should Gary start {name}" + (f" ({what})" if what else "") + f"? In {s['n']} pro games in the "
                    f"same spot ({here}), the pros started it within 2 minutes {s['p_pro']:.0%} of the time "
                    f"(likely {s['interval'][0]:.0%}-{s['interval'][1]:.0%}).")
            low = s.get("contrast_cell")
            if low and _cell_words(low, meta) != here and s.get("contrast_p") is not None:
                i = int(dict(x.split("=") for x in low.split("|")).get("belief", 0))
                lo, hi = (([0.0] + meta["buckets"])[i], (meta["buckets"] + [1.0])[i]) if meta else (0.0, 0.0)
                line += (f" Pros who rated {tech} only {lo:.0%}-{hi:.0%} likely did so {s['contrast_p']:.0%} of the "
                         f"time, at most {s['contrast_hi']:.0%}.")
            bar = s["threshold"]
            if s.get("mode") == "observe":                   # (re-scored every 30 s, no goals: gary/agent/trunk.py)
                if what and "watched only" not in what:      # (a directive that can be goals too: PvZ's PREP_VS_DEN)
                    line = line.replace(f" ({what})", f" ({what}; watched only, the build model's own)", 1)
                line = line.replace(f"Should Gary start {name}", f"Is {name} on", 1).replace("started it within",
                                                                                              "took that branch within", 1)
                line += (f" Over Gary's {bar:.0%} bar and above those pros, so the read is on." if took else
                         " So the read is off.")
                a.say(line, s)
                continue
            line += (f" Over Gary's {bar:.0%} bar and well above those pros, so Gary started it." if took else
                     f" Under Gary's {bar:.0%} bar, so it did not start it." if s["p_pro"] < bar else
                     f" Over Gary's {bar:.0%} bar, but not clearly above what pros do without the {tech} read, so "
                     "it did not start it.")
            a.say(line, s)
            if took:
                st = next((r for r in g.mine if r.get("parent") == s["id"] and r["kind"] == "strategy_state"), None)
                if st:
                    a.say(f"So Gary began {directive(st['directive'])}: " + listing([f"{k} {n}s" if k > 1 else n
                                                                                    for n, k in st["items"]]) + ".", st)
        active = [r for r in g.where("strategy_state", 0, f + 1, transition="start")]
        # (option trunklate: a directive scored on a direct sighting after the belief's last sample)
        for ls in g.where("late_sighting", 0, f + 1):
            a.say(sighting_words(g, ls), ls)
        if active and not any(s["chosen"] != "none" for s in sel):
            a.say(f"Already under way: {directive(active[-1]['directive'])}, since {clock(active[-1]['f'])}.", active[-1])
    a.viewer = g.viewer(f, 2)
    return a


# --- Q3 ------------------------------------------------------------------------------------------------------------

def q3(g: Game, minute: float) -> Answer:
    f0, f1 = int(minute * 1440), int((minute + 1) * 1440)
    a = Answer(3, f"Why did you build, tech or expand (or wait) at {clock(f0)}-{clock(f1)}?", f0)
    decs = g.where("decision", f0, f1, layer="macro")
    watched = _watched_units(g)
    tags = {(t["f"], t.get("item")): t for t in g.where("card", f0, f1) if "item" in t}
    if not decs:
        a.say("Gary's build model chose nothing in this minute.")
    units: dict[str, int] = {}
    listed = 0
    for d in decs:
        c = d.get("choice")
        if c is None:
            if d.get("then") and listed < MAX_LINES:
                a.say(f"{clock(d['f'])}: nothing chosen: {d['then']}.", d)
                listed += 1
            continue
        if not is_building_or_tech(c) and not d["by"].startswith(("trunk:", "card:")):
            units[_name(d)] = units.get(_name(d), 0) + 1
            continue
        if listed >= MAX_LINES:
            continue
        listed += 1
        sa = [f"{n} ({set_aside(why)})" for n, why in (d.get("over") or [])[:3]]
        sa += [f"{n} ({set_aside(why)})" for n, why in (d.get("over") or [])[3:] if "the trunk's cap" in why]
        fates = _fates(g, d, f1 + 40 * 24)
        last = fates[-1] if fates else None
        tag = tags.get((d["f"], _name(d)))
        fate = fate_words(last["fate"], last.get("why") or "") if last else None
        a.say(f"{clock(d['f'])}: {_name(d)}, chosen by {_who(d['by'])}"
              + (f", which rated it {d['p']:.0%}" if "p" in d and not d["by"].startswith("trunk:") else "")
              + (f", with {d['in']['m']} minerals and {d['in']['gas']} gas" if d.get("in") else "")
              + (f"; passed over first: {'; '.join(sa)}" if sa else "")
              + (f"; then {fate}" if fate else "; not ordered yet")
              + ({"on_card": "; it is in the pros' build for this style",
                  "off_card": "; it is not in the pros' build for this style"}.get(tag["tag"], f"; {late_words(tag['tag'])}")
                 if tag else "") + ".",
              d, last, tag)
        if _name(d) in watched and not d["by"].startswith("trunk:"):
            reads = _trunk_reads(g, d["f"])
            if reads:
                a.say("   the trunk then: " + "; ".join(t for t, _ in reads), *[r for _, r in reads])
        for anc in _chain(g, d):
            if anc["kind"] == "strategy_state" and anc.get("transition") == "start":
                a.say(f"   part of {directive(anc['directive'])}, begun at {clock(anc['f'])} ({anc['p_pro']:.0%} of "
                      f"{anc['n']} pro games in that spot did)", anc)
            elif anc["kind"] == "branch_select":
                a.say(f"   because at {clock(anc['f'])}: {_cell_words(anc['cell'], _table(anc.get('table')))}", anc)
            elif anc["kind"] == "late_sighting":
                a.say("   " + sighting_words(g, anc), anc)
            elif anc["kind"] == "plan_belief":
                lf = anc["tech"].get("lurker first")
                if lf is None and anc.get("tech"):           # (another enemy's plans: its likeliest, in words)
                    k, p = max(anc["tech"].items(), key=lambda kv: kv[1])
                    guess = f": {tech_words(k)} {p:.0%}"
                else:
                    guess = f": lurkers first {lf:.0%}" if lf is not None else ""
                a.say(f"   Gary's guess at {clock(anc['f'])}" + guess
                      + (f", with the {foe(g)} main scouted" if anc.get("looked") else f", without the {foe(g)} main scouted"), anc)
            elif anc["kind"] == "strategy_state" and anc.get("transition") == "card":
                a.say(f"   the build order it followed ({anc['adherence']}: the pros' style "
                      f"{anc['card_id'].rsplit(' ', 1)[1]})", anc)
    caps = g.where("unit_cap", 0, f1)
    held = [(d, why) for d in decs for n, why in (d.get("over") or []) if "the trunk's cap" in why]
    if held:
        c = caps[-1] if caps else None
        a.say(f"The trunk's cap held back {len(held)} choice{'s' if len(held) > 1 else ''} of "
              + listing(sorted({n for d in decs for n, why in (d.get('over') or []) if "the trunk's cap" in why}))
              + (f": at most {c['cap']} {c['unit']}s by {c['minute']}:00"
                 + (", the table's last minute, held after" if c["minute"] < int(minute) else "")
                 + f", the pros' {c['q']:.0%} quantile while "
                 f"{directive(c['directive'])} runs" + (f" and {listing([directive(x) for x in c['unless_active']])} is off"
                                                        if c.get("unless_active") else "") if c else "") + ".",
              *([c] if c else []), *[d for d, _ in held[:3]])
    if units:
        a.say(f"Units and {SUPPLY.get(g.side, 'Supply Depot')}s, chosen by Gary's build model: " + ", ".join(f"{n} x{k}" for n, k in sorted(units.items(), key=lambda kv: -kv[1])) + ".")
    delayed = [t for t in g.where("card", f0, f1) if str(t.get("tag", "")).startswith("delayed")]
    if delayed:
        a.say("Behind the pros' build: " + "; ".join(f"the {milestone(t['milestone'])} {late_words(t['tag'])}"
                                                     if "milestone" in t else f"{t['item']} {late_words(t['tag'])}"
                                                     for t in delayed[:4]) + ".", *delayed[:4])
    waits = [w for w in g.trace() if w.get("kind") == "wait" and w.get("layer") == "macro" and f0 <= w["frame"] < f1]
    if waits:
        s = sum(w["frames"] for w in waits) / 24
        a.say(f"Building waited {s:.0f} s in this minute for Gary's clicks, busy with "
              + listing(sorted({hands(h) for w in waits for h in w.get('hands_on', [])}) or ["other things"])
              + f" ({len(waits)} time{'s' if len(waits) > 1 else ''}).")
    a.viewer = g.viewer(f0, 3)
    return a


def _watched_units(g: Game) -> set[str]:
    """The units the trunk's tables watch (a ring's building and unit, a capped unit), by the race's names: their
    decisions cite the trunk's reads."""
    out = set()
    for s in g.where("branch_select"):
        meta = _table(s.get("table")) or {}
        own = meta.get("own_state") or {}
        out |= {own[k] for k in ("first", "unit") if k in own}
        out |= set((meta.get("unit_caps") or {}).get("units", {}))
        if s.get("mode") == "observe" and not own:   # (an observed chain's items: PvZ's PREP_VS_DEN)
            out |= {item for chain in meta.get("chains", []) for item in chain}
    return out


def _trunk_reads(g: Game, f: int) -> list[tuple[str, dict]]:
    """Each directive's latest scored read at or before f (its branch_select), in words, with its record."""
    last = {}
    for s in g.where("branch_select", 0, f + 1):
        if "p_pro" in s:
            last[s["branch"]] = s
    out = []
    for b, s in sorted(last.items()):
        meta = _table(s.get("table"))
        on = s["chosen"] != "none"
        if s.get("mode") == "observe":
            state = "on" if on else "off"
        else:
            started = g.where("strategy_state", 0, f + 1, transition="start", directive=b)
            state = f"under way since {clock(started[0]['f'])}" if started else "not started"
        out.append((f"{directive(b)} {state} (at {clock(s['f'])}: the pros {s['p_pro']:.0%} of {s['n']} games, "
                    f"{_cell_words(s['cell'], meta)})", s))
    return out


# --- Q4 ------------------------------------------------------------------------------------------------------------

def q4(g: Game, minute: float) -> Answer:
    f = int(minute * 1440)
    f0 = f - 30 * 24
    a = Answer(4, f"Why did your army attack, hold or pull back at {clock(f)}?", f)
    ints = g.where("decision", 0, f + 1, layer="intent")     # (option intent: the army's intent, gary/agent/tactical.py)
    main = [d for d in ints if d["choice"] in INTENT_WORDS]
    if main:
        d = main[-1]
        ins = d.get("in") or {}
        why = d.get("by", "")
        pros = ", ".join(f"{INTENT_WORDS[k].split(' ')[0]} {p:.0%}" for k, p in sorted(d.get("top") or [], key=lambda kp: -kp[1])[:3])
        a.say(f"From {clock(d['f'])} the army's plan was to {INTENT_WORDS[d['choice']]}"
              + (f" toward tile {ins['target']}" if ins.get("target") else "")
              + f": its main group of {ins.get('units')} units ({ins.get('army', 0):.0%} of the army's supply) at tile "
              f"{ins.get('at')}" + (f", with {ins['threat']:g} supply of {foe(g)} at its bases" if ins.get("threat") else "")
              + ". " + (f"When it changed, the intent model (learned from the pros' armies) gave {pros}." if pros
                        else "It was forced (a test)." if why.startswith("forced")
                        else f"The pros' armies defend in that state {ins.get('p_send', d.get('p', 0)):.0%} of the time, and "
                             f"with about {ins.get('size', 0):g} supply, half its main group or more, so the whole group went "
                             f"rather than a part of it." if "the main defends" in why
                        else "It was chosen by the intent model."),
              d)
    dets = [d for d in ints if (d["choice"].startswith("DEFEND_BASE (") or d["choice"].endswith("nobody goes"))
            and f0 <= d["f"] <= f]                      # (the main defending is the plan above, not a detachment)
    for d in dets[-2:]:
        ins = d.get("in") or {}
        if d["choice"].endswith("nobody goes"):
            a.say(f"{clock(d['f'])}: {ins.get('threat')} supply of {foe(g)} at tile {ins.get('at')}, and nobody went: the pros' "
                  f"armies defend in that state {ins.get('p_send', 0):.0%} of the time, and the draw said no.", d)
        else:
            a.say(f"{clock(d['f'])}: {ins.get('units')} units ({ins.get('supply')} supply) were sent to defend tile "
                  f"{ins.get('at')} against {ins.get('threat')} supply of {foe(g)}, about what the pros send there; the rest "
                  f"kept the plan.", d)
    com = g.where("decision", f0, f + 1, layer="commit")
    if not com:
        a.say(f"No army decision in {clock(f0)}-{clock(f)}: Gary's army model was not asked (no group of units due).")
    for d in com[-4:]:
        top = ", ".join(f"{COMMIT_WORDS.get(n, n).split(' ')[0]} {p:.0%}" for n, p in d.get("top", []))
        why = ", ".join(f"{gname} (without it {q:.0%})" for gname, q in (d.get("why") or [])[:3])
        ins = d.get("in") or {}
        verb, _, where = (d["choice"] or "").partition(" to ")
        doing, _, since = str(ins.get("commitment", "")).partition(", ")
        a.say(f"{clock(d['f'])}: Gary's army model chose to {COMMIT_WORDS.get(verb, verb)}"
              + (f" toward tile {where}" if where else "") + f" ({d.get('p', 0):.0%}; {top}) for {ins.get('units')} "
              f"units at tile {ins.get('at')}, {DOING_WORDS.get(doing, doing)}" + (f" for {since}" if since else "")
              + (f"; what weighed most: {why}" if why else "")
              + ({"sent": "; the order went out", "its commitment stands": "; so its units kept their orders",
                  "no cell on that side: its commitment stands": "; but it found no place to send them, so its units "
                                                                 "kept their orders"}
                 .get(d.get("then"), f"; {d['then']}") if d.get("then") else "") + ".",
              d)
    sends = [r for r in g.where("note", f0, f + 1) if r["text"].startswith("army (")]
    for r in sends[-3:]:
        a.say(f"{clock(r['f'])}: the order: {pixels_to_tiles(r['text'])}.", r)
    hunt = g.where("decision", f0, f + 1, layer="hunt advice")
    if hunt:
        a.say(f"The hunt rule would have said {hunt[-1]['choice'].replace('engage', 'attack')} (logged only, not "
              "carried out in this build).", hunt[-1])
    roles: dict[str, int] = {}
    for r in g.where("note", f0, f + 1):
        if r["text"].startswith("fight: ") and "->" in r["text"]:
            role = r["text"].rsplit("-> ", 1)[1]
            roles[role] = roles.get(role, 0) + 1
    if roles:
        a.say("In the fight, its units' micro: " + ", ".join(f"{k} {v} time{'s' if v > 1 else ''}"
                                                            for k, v in sorted(roles.items(), key=lambda kv: -kv[1])) + ".")
    deaths = g.where("death", f0, f + 1)
    if deaths:
        alone = sum(1 for d in deaths if d.get("alone"))
        a.say(f"Lost {len(deaths)} units ({alone} with no other unit of Gary's near).", deaths[-1])
    conf = [w for w in g.trace() if w.get("kind") == "lease_conflict" and f0 <= w["frame"] <= f]
    if conf:
        def held(h: str) -> str:
            who, _, what = h.partition(" ")
            return f"{coded(who)} ({coded(what)})"
        kinds: dict[str, int] = {}
        for w in conf:
            k = f"{coded(w['taker'])} ({coded(w['intent'])}) over {', '.join(held(h) for h in w['held_by'])}"
            kinds[k] = kinds.get(k, 0) + 1
        a.say(f"{len(conf)} times one part of Gary overrode another's order on the same units: "
              + "; ".join(f"{k}" + (f" x{n}" if n > 1 else "") for k, n in sorted(kinds.items(), key=lambda kv: -kv[1])[:3])
              + ".")
    a.viewer = g.viewer(f, 4)
    return a


# --- Q5 ------------------------------------------------------------------------------------------------------------

def blocked(d: dict) -> bool:
    s = (d.get("in") or {}).get("supply")
    if not s:
        return False
    u, m = (float(x) for x in s.split("/"))
    return u >= m and m < 200


def q5(g: Game, minute: float) -> Answer:
    f = int(minute * 1440)
    a = Answer(5, f"Why did you miss a defense, supply or timing at {clock(f)}?", f)
    found = False
    decs = g.where("decision", f - 10 * 24, f + 1, layer="macro")
    blk = next((d for d in reversed(decs) if blocked(d)), None)
    if blk:
        found = True
        a.say(f"Supply blocked: {blk['in']['supply']} at {clock(blk['f'])}, with {blk['in']['m']} minerals.", blk)
        sup = SUPPLY.get(g.side, "Supply Depot")
        dep = [d for d in g.where("decision", f - 90 * 24, f + 1, layer="macro") if _name(d) == sup]
        if not dep:
            a.say(f"No {sup} decided in the 90 s before it.")
        for d in dep[-3:]:
            fates = _fates(g, d, f + 1)
            fw = fate_words(fates[-1]["fate"], fates[-1].get("why") or "") if fates else None
            a.say(f"{clock(d['f'])}: {'an' if sup[0] in 'AEIOU' else 'a'} {sup}, chosen by {_who(d['by'])}"
                  + (f", which rated it {d['p']:.0%}" if "p" in d else "")
                  + (f", then {fw}" if fw else ", not ordered by then") + ".", d, fates[-1] if fates else None)
        placed = [r for r in g.where("order", f - 90 * 24, f + 1)
                  if r["what"].startswith((f"place {sup}", f"morph {sup}"))]
        if placed:
            a.say(f"Last {sup} {'morphed' if sup == 'Overlord' else 'placed'} at {clock(placed[-1]['f'])}.", placed[-1])
        clicks: dict[str, float] = {}
        h = [r for r in g.where("hands", 0, f + 1)]
        cur = None
        for r in h:
            if r["f"] < f - 30 * 24:
                cur = r
                continue
            if cur is not None:
                k = hands(cur["owner"].split(" (")[0])
                clicks[k] = clicks.get(k, 0) + (r["f"] - max(cur["f"], f - 30 * 24)) / 24
            cur = r
        if cur is not None:
            k = hands(cur["owner"].split(" (")[0])
            clicks[k] = clicks.get(k, 0) + (f - max(cur["f"], f - 30 * 24)) / 24
        if clicks:
            a.say("Gary's clicks in the 30 s before: " + ", ".join(f"{k} {v:.0f} s" for k, v in sorted(clicks.items(), key=lambda kv: -kv[1]) if v >= 1) + ".")
        waits = [w for w in g.trace() if w.get("kind") == "wait" and f - 30 * 24 <= w["frame"] <= f]
        if waits:
            a.say("Building waited for Gary's clicks: " + "; ".join(
                f"{w['wanted'] or 'its next step'} {w['frames'] / 24:.1f} s (busy with "
                f"{', '.join(hands(h) for h in w.get('hands_on', [])) or 'other things'})" for w in waits[:3]) + ".")
    late = [t for t in g.where("card", f - 30 * 24, f + 1) if "milestone" in t and t.get("tag") not in ("on time",)]
    for t in late[:3]:
        found = True
        due = int(t["due_s"])
        a.say(f"The {milestone(t['milestone'])} of the pros' build, due by {due // 60}:{due % 60:02d}, was "
              f"{late_words(t['tag'])}.", t)
    drops = [r for r in g.where("order", f - 30 * 24, f + 1, fate="dropped") if r.get("by") in ("macro", "executor", "card")]
    for r in drops[-3:]:
        found = True
        why = WHY_WORDS.get(r.get("why") or "", r.get("why") or "")
        a.say(f"{clock(r['f'])}: {r['what']} dropped" + (f": {why}" if why else "") + ".", r)
    # (option trunkretry: a trunk goal asked again after failing, paused, and the spots its buildings kept off)
    for r in [r for r in g.where("fate", f - 120 * 24, f + 1) if r.get("fate") in ("asked again", "paused")][-3:]:
        found = True
        last = {"never started": "its last ask never started",
                "started, then lost": "its last one was placed or ordered, then never built"}.get(r.get("last"), "")
        if r["fate"] == "paused":
            a.say(f"{clock(r['f'])}: the trunk stopped asking for its {r['item']} ({directive(r['directive'])}) after "
                  f"{r['asks']} asks in a row with none kept ({last}); it is left to Gary's build model.", r)
        else:
            a.say(f"{clock(r['f'])}: the trunk asked for its {r['item']} again, try {r['attempt']} ({last}); the next "
                  f"try waits {r['next_wait_s']} s.", r)
    for r in [r for r in g.where("order", f - 120 * 24, f + 1, fate="avoided")][-2:]:
        found = True
        a.say(f"{clock(r['f'])}: {r['what']} avoided: {r['why']}.", r)
    deaths = g.where("death", f - 30 * 24, f + 1)
    if deaths:
        found = True
        alone = [d for d in deaths if d.get("alone")]
        a.say(f"Lost {len(deaths)} units in the 30 s before ({len(alone)} with no other unit of Gary's within 6 tiles).",
              deaths[-1])
    if not found:
        a.say(f"No supply block, late building, dropped build or loss in the records at {clock(f - 720)}-{clock(f)}.")
    a.viewer = g.viewer(f, 5)
    return a


QUESTIONS = {1: q1, 2: q2, 3: q3, 4: q4, 5: q5}


# --- the baseline: eval/why.py's listing of the same window -----------------------------------------------------

# Each question's eval/why.py view (the pre-Phase-1 way of answering it): its window, the decision layers and record
# kinds a reader would ask it for, and its default order lines (eval/why.py --orders fates: every order that wasn't
# simply sent, and the production orders sent), with its hands column; trimmed to the CAP records nearest the moment.
BASE_VIEW = {
    1: {"win": (0, 0), "layers": ("style", "macro"), "kinds": (), "notes": ()},
    2: {"win": (-120, 0), "layers": (), "kinds": ("seen", "belief"), "notes": ()},
    3: {"win": (0, 60), "layers": ("macro",), "kinds": (), "notes": ()},
    4: {"win": (-30, 0), "layers": ("commit", "hunt advice"), "kinds": ("death",), "notes": ("army (", "fight: ")},
    5: {"win": (-30, 0), "layers": ("macro",), "kinds": ("death",), "notes": ()},
}
BASE_CAP = 16


def baseline(g: Game, q: int, minute: float, cap: int = BASE_CAP) -> Answer:
    """What eval/why.py shows for the question's window (its own lines, through eval/why.py show), over the pre-Phase-1
    record kinds only, trimmed to the cap records nearest the moment (Q1: up to it; Q3: the minute's middle)."""
    import contextlib
    import io
    from types import SimpleNamespace as NS
    from eval.why import PRODUCTION, show
    f = int(minute * 1440)
    v = BASE_VIEW[q]
    f0, f1 = (0, f + 1) if q == 1 else (max(0, f + v["win"][0] * 24), f + v["win"][1] * 24 + 1)
    titles = {1: "Why this opening and build order?", 2: f"What did you think the {foe(g)} was doing at {clock(f)}, and from what evidence?",
              3: f"Why did you build, tech or expand (or wait) at {clock(f)}-{clock(f + 1440)}?",
              4: f"Why did your army attack, hold or pull back at {clock(f)}?",
              5: f"Why did you miss a defense, supply or timing at {clock(f)}?"}
    a = Answer(q, titles[q], f)

    def keep(r):
        k = r["kind"]
        if k not in PRE_PHASE1:
            return False
        if k == "hands":
            return True                                     # (why.py's hands column)
        if k == "decision":
            return r["layer"] in v["layers"]
        if k == "order":
            return r["fate"] != "sent" or r["what"].startswith(PRODUCTION)
        if k == "note":
            return bool(v["notes"]) and r["text"].startswith(v["notes"])
        return k in v["kinds"]
    rows = [r for r in g.mine if r["f"] < f1 and keep(r)]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        show(rows, f0, f1, NS(side=g.side, slot=None, layer=None, orders="fates", notes="on"))
    groups = []                                             # (frame, the record's lines)
    for s in buf.getvalue().splitlines():
        if not s.strip() or s.startswith(("decisions:", "orders:")):
            continue
        head = s.lstrip()
        if head[:1].isdigit() and ":" in head.split(" ", 1)[0]:
            mm, ss = head.split(" ", 1)[0].split(":")
            groups.append([int((int(mm) * 60 + float(ss)) * 24), [s.rstrip()]])
        elif groups:
            groups[-1][1].append(s.rstrip())
    at = (f0 + f1) / 2 if q == 3 else f
    if len(groups) > cap:
        near = sorted(range(len(groups)), key=lambda i: abs(groups[i][0] - at))[:cap]
        kept = sorted(near)
        a.lines.append(f"(the {cap} records nearest {clock(at)} of {len(groups)} in {clock(f0)}-{clock(f1)})")
        groups = [groups[i] for i in kept]
    for _, ls in groups:
        a.lines.extend(ls)
    if not groups:
        a.lines.append("(no records of these layers in the window)")
    a.viewer = g.viewer(f, q)
    return a


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("game", help="a .records.jsonl or its .rep")
    ap.add_argument("--ask", default="all", help="1-5, or all")
    ap.add_argument("--minute", type=float, default=6.0)
    ap.add_argument("--side", default=None, help="T, Z or P (default: the records' one side, else the file's build)")
    ap.add_argument("--baseline", action="store_true", help="eval/why.py's listing of the same window instead")
    ap.add_argument("--json", action="store_true", help="the answers with their citations as JSON")
    args = ap.parse_args()
    g = Game(args.game, args.side)
    qs = range(1, 6) if args.ask == "all" else [int(args.ask)]
    out = [baseline(g, q, args.minute) if args.baseline else QUESTIONS[q](g, args.minute) for q in qs]
    if args.json:
        print(json.dumps([{"q": a.q, "title": a.title, "lines": a.lines, "cites": a.cites, "viewer": a.viewer}
                          for a in out], indent=1))
    else:
        print("\n\n".join(a.text() for a in out))


if __name__ == "__main__":
    main()
