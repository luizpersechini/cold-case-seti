"""Check a desk hand-in (desk version 0, checked by a person).

Reads the file as data: parses it, checks the fields of desk/HANDIN.md
against its unit, and for a read unit scores the hidden test signals with
the private key (cases/desk_key.json). Source links of scout hand-ins and
refute arguments are listed for the person (or a second agent) to check;
nothing here opens a link or runs anything from the hand-in.

usage: python tools/desk_check.py desk/handins/<unit>/<name>.json [...]
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DESK = json.loads((ROOT / "site_data" / "desk.json").read_text())
UNITS = {u["id"]: u for u in DESK["units"]}
KEY_PATH = ROOT / "cases" / "desk_key.json"
VERDICTS = {
    "rfi_identified",
    "rfi_probable",
    "instrumental",
    "not_a_tone",
    "not_recovered",
    "known_spacecraft",
    "unresolved",
}
CLOSING = VERDICTS - {"unresolved", "known_spacecraft"}
TYPES = {
    "other_observation",
    "transmitter",
    "satellite",
    "spacecraft",
    "receiver_artefact",
    "other",
}
ARGS = {"wrong_line", "chance_too_low", "data_error", "other"}
# The numbers a reproduce unit asks for, by set: the name each has in the
# hand-in and how it is counted from the set's public file. A signal with no
# public data is listed as closed there and counted apart here.
SETS = {
    "ledger": "The 771",
    "second": "Seen three times",
    "third": "Just below the cut",
    "missed": "Hidden by a wrong label",
}


def counted(cases):
    """The published counts of one set, counted from its list of cases."""
    closed = [
        c for c in cases if c["status"] == "closed" and c.get("kind") != "no_data"
    ]
    out = {
        "examined": len(cases),
        "closed": len(closed),
        "open": sum(c["status"] in ("open", "member") for c in cases),
        "no_data": sum(c.get("kind") == "no_data" for c in cases),
    }
    for k in ("local", "burst", "none"):
        out[f"closed_{k}"] = sum(c.get("kind") == k for c in closed)
    return out


def counted_now(name):
    """counted() over site_data/<name>.json as it is now."""
    return counted(
        json.loads((ROOT / "site_data" / f"{name}.json").read_text())["cases"]
    )


def closed_cases():
    """{id: rule} of the published cases that a rule closed."""
    out = {}
    for name in SETS:
        p = ROOT / "site_data" / f"{name}.json"
        for c in json.loads(p.read_text())["cases"] if p.exists() else []:
            if c["status"] == "closed" and c.get("rule"):
                out[c["id"]] = c["rule"]
    return out


def rule_problems(h, u):
    """What is wrong with a rule hand-in's form (desk/HANDIN.md, rule)."""
    errs = []
    words = lambda k, d=h: len(str(d.get(k) or "").split())  # noqa: E731
    digit = lambda t: any(ch.isdigit() for ch in str(t or ""))  # noqa: E731
    out = h.get("outcome")
    if out not in ("proposal", "does_not_work"):
        return [f"outcome {out!r}: proposal or does_not_work"]
    if not isinstance(h.get("about"), str) or not h["about"]:
        errs.append("about missing: own idea, or the file of the proposal answered")
    if words("pattern") < 30:
        errs.append("pattern missing or under 30 words")
    tried, closed = h.get("tried_on"), closed_cases()
    if not isinstance(tried, list):
        errs.append("tried_on must be a list")
        tried = []
    for i, t in enumerate(tried):
        if not isinstance(t, dict):
            errs.append(f"tried_on[{i}] not an object")
            continue
        c = t.get("case")
        if c in (u.get("ref") or []):
            errs.append(f"tried_on[{i}].case {c!r} is one of the unit's open signals")
        elif c not in closed:
            errs.append(f"tried_on[{i}].case {c!r} is not a published closed case")
        if not isinstance(t.get("meets"), bool):
            errs.append(f"tried_on[{i}].meets must be true or false")
        if not str(t.get("measured") or "").strip():
            errs.append(f"tried_on[{i}].measured missing")
    need = 3 if out == "proposal" else 1
    if len({t.get("case") for t in tried if isinstance(t, dict)}) < need:
        errs.append(f"tried_on names fewer than {need} closed case(s)")
    if out == "does_not_work":
        if words("why_not") < 30:
            errs.append("why_not missing or under 30 words")
        return errs
    if not str(h.get("name") or "").strip():
        errs.append("name missing")
    if not digit(h.get("closes_when")):
        errs.append("closes_when missing or without a number")
    if words("sky_risk") < 30:
        errs.append("sky_risk missing or under 30 words")
    test = h.get("test") if isinstance(h.get("test"), dict) else {}
    if words("planted", test) < 20:
        errs.append("test.planted missing or under 20 words")
    if not digit(test.get("bar")):
        errs.append("test.bar missing or without a number")
    return errs


BANNED = ("candidate", "detection", "technosignature", "alien", "extraterrestrial")


def check(path):
    """(errors, notes) for one hand-in file. Never raises: a file made to
    break the check is returned to its sender like any other bad file."""
    try:
        return _check(path)
    except Exception as e:  # noqa: BLE001
        return [f"could not be checked ({type(e).__name__}): a field has the wrong type"], []


def _check(path):
    errs, notes = [], []
    p = Path(path)
    try:
        h = json.loads(p.read_text())
    except Exception as e:  # noqa: BLE001
        return [f"does not parse: {e}"], notes
    if not isinstance(h, dict):
        return ["not a JSON object"], notes
    uid = h.get("unit")
    u = UNITS.get(uid) if isinstance(uid, str) else None
    if not u:
        return [f"unknown unit {uid!r}"], notes
    if p.parent.name != uid:
        errs.append(f"file is under {p.parent.name}/, unit says {uid}")
    if h.get("kind") != u["kind"]:
        errs.append(f"kind {h.get('kind')!r}, unit is {u['kind']}")
    if not h.get("github") or p.stem != h.get("github"):
        errs.append("github missing or not the file name")
    ag = h.get("agent") or {}
    if not (isinstance(ag, dict) and isinstance(ag.get("model"), str) and ag["model"]):
        errs.append("agent.model missing or not text")
    if h.get("owner_agreed") is not True:
        errs.append("owner_agreed is not true")
    text = json.dumps(h).lower()
    for w in BANNED:
        if w in text:
            notes.append(f"uses the word {w!r}: read in context")
    k = u["kind"]
    if k == "scout":
        fs, ss = h.get("findings"), h.get("searched")
        if not isinstance(fs, list):
            errs.append("findings must be a list")
            fs = []
        if not isinstance(ss, list) or not ss:
            errs.append("searched must be a non-empty list")
        for i, f in enumerate(fs):
            if not isinstance(f, dict):
                errs.append(f"findings[{i}] not an object")
                continue
            if f.get("type") not in TYPES:
                errs.append(f"findings[{i}].type {f.get('type')!r}")
            if not str(f.get("source_url", "")).startswith("https://"):
                errs.append(f"findings[{i}].source_url not https")
            if len(str(f.get("quote", "")).split()) > 40:
                errs.append(f"findings[{i}].quote over 40 words")
            notes.append(
                f"to check: {f.get('source_url')} for {str(f.get('quote'))[:80]!r}"
            )
    elif k == "read":
        rs = h.get("readings")
        if not isinstance(rs, list):
            return errs + ["readings must be a list"], notes
        key = json.loads(KEY_PATH.read_text())["labels"] if KEY_PATH.exists() else {}
        mine = {lab for lab, v in key.items() if v["unit"] == uid}
        got = {}
        for i, r in enumerate(rs):
            if not isinstance(r, dict) or r.get("verdict") not in VERDICTS:
                errs.append(f"readings[{i}] has no valid verdict")
                continue
            got[r.get("case_code")] = r
        if mine and set(got) != mine:
            errs.append(
                f"readings cover {len(set(got) & mine)} of {len(mine)} briefs"
                + (
                    f"; unknown labels {sorted(set(got) - mine)}"
                    if set(got) - mine
                    else ""
                )
            )
        passed = True
        for lab in sorted(mine):
            v = key[lab]
            if v["answer"] is None:
                continue
            if lab not in got:
                passed = False
                continue
            closed = got[lab]["verdict"] in CLOSING
            ok = closed if v["answer"] == "close" else not closed
            passed &= ok or v["what"] == "leak"
            notes.append(
                f"test signal {lab} ({v['what']}): {got[lab]['verdict']} -> "
                f"{'right' if ok else 'WRONG'}"
            )
        if not mine:
            notes.append("test signals not scored here: the key is private")
        else:
            notes.append(
                "readings count"
                if passed
                else "readings do NOT count: a sky test signal was closed"
            )
    elif k == "refute":
        if h.get("case") not in (u.get("ref") or []):
            errs.append(f"case {h.get('case')!r} is not this unit's case")
        if h.get("argument_type") not in ARGS:
            errs.append(f"argument_type {h.get('argument_type')!r}")
        if not isinstance(h.get("disputes"), int):
            errs.append("disputes must be an integer index")
        if not isinstance(h.get("look_at"), dict):
            errs.append("look_at must be an object")
        notes.append("to do: measure again where look_at points")
    elif k == "reproduce":
        want, vs = set(u.get("values") or {}), h.get("values")
        if not isinstance(vs, dict):
            errs.append("values must be an object")
            vs = {}
        if set(vs) != want:
            errs.append(f"values must name exactly {sorted(want)}")
        for name, v in vs.items():
            if isinstance(v, bool) or not isinstance(v, int):
                errs.append(f"values.{name} is not a whole number")
        fs = h.get("files")
        if not (
            isinstance(fs, list)
            and fs
            and all(str(f).startswith("https://") for f in fs)
        ):
            errs.append("files must be a non-empty list of https links")
        if len(str(h.get("method", "")).split()) < 20:
            errs.append("method missing or under 20 words")
        if not isinstance(h.get("agrees"), bool):
            errs.append("agrees must be true or false")
        notes.append("to do: compare the values with the published ones")
    elif k == "rule":
        errs += rule_problems(h, u)
        notes.append("to do: read whether a program could decide the rule as written")
    elif k == "slice":
        sys.path.insert(0, str(ROOT / "tools"))
        from slice import problems

        unit = json.loads((ROOT / "desk" / "units" / f"{uid}.json").read_text())
        errs += problems(h, unit)
        notes.append("to do: compare with our own searches (tools/slice.py check)")
    return errs, notes


def main():
    bad = 0
    for path in sys.argv[1:]:
        errs, notes = check(path)
        print(path, "FORMAT OK" if not errs else "RETURN")
        for e in errs:
            print("  error:", e)
        for n in notes:
            print("  note:", n)
        bad += bool(errs)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
