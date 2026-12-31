"""The site's counts and wording against its own case data (the review of
29 December 2026: a count on /rules/, the table of /blind/ and a word the
site forbids had drifted from the case pages). No network, no ledger.

    uv run pytest -q tests/test_site_texts.py
"""

import json

from coldcase import site


def data(name):
    return json.loads((site.DATA / f"{name}.json").read_text())


def test_rules_page_counts_are_the_ledgers():
    """rules.json feeds /rules/ and rules.csv. D2's row holds D6 too, and D4's
    holds its bursts: no tone and a burst elsewhere counts as not found."""
    cases = [c for c in data("ledger")["cases"] if c["status"] == "closed"]
    n = lambda **kw: sum(all(c.get(k) == v for k, v in kw.items()) for c in cases)  # noqa: E731
    want = {
        "D2": n(rule="D2") + n(rule="D6"),
        "D4": n(rule="D4", kind="burst"),
    }
    for r in site.CLOSING:
        if r["closed"] is None:
            continue
        assert r["closed"] == want.get(r["id"], n(rule=r["id"])), r["id"]
    # /rules/ counts its cards from the cases themselves (coldcase/rulespage.py):
    # the page's own counts are the published totals, set by set
    from coldcase import rulespage

    page = (site.TPL / "rules.html").read_text()
    for mark in ("<!--RULES-SUMMARY-->", "<!--RULES-->", "<!--RULES-LEFT-OUT-->"):
        assert mark in page, mark
    sets = {name: data(name) for name in site.SETS}
    every = data("ledger")["cases"] + [c for d in sets.values() for c in d["cases"]]
    got = rulespage.counts(every)
    assert got["D1"]["first"] == n(rule="D1")
    assert got["D4"]["first"] == want["D4"]
    t = data("ledger")["totals"]
    total = t["closed"] + sum(d["totals"]["closed"] for d in sets.values())
    assert sum(sum(v.values()) for v in got.values()) == total
    none = t["none"] + sum(d["totals"]["none"] for d in sets.values())
    assert sum(got["none"].values()) == none
    # the flags the pages cite are explained there, and are not closing rules
    ids = {r["id"] for g in rulespage.load() for r in g["rules"]}
    assert {"D12", "D13"} <= ids
    assert not {"D12", "D13"} & {r["id"] for r in site.CLOSING}


def test_published_reasons_do_not_call_a_signal_a_candidate():
    text = "D1: a line at the candidate's drift within 300 Hz of the predicted place"
    assert site.said(text) == text.replace("candidate's", "signal's")
    c = {"why": [text], "flags": [text], "readers": [{"text": text}]}
    site.publish_words([c])
    assert "candidate" not in c["why"][0] + c["flags"][0]
    assert c["readers"][0]["text"] == text  # what a reader wrote stays
    for name in ("ledger", "second", "third", "blind"):
        d = data(name)
        for c in d["cases"] + d.get("refute", []):
            for k in ("why", "flags"):
                assert not [x for x in c.get(k) or [] if "candidate" in x], c["id"]


def test_blind_groups_are_their_member_cases():
    d = data("blind")
    by = {c["id"]: c for c in d["cases"]}
    for g in d["groups"]:
        assert {k: g[k] for k in ("freq", "drift", "strongest")} == site.as_measured(
            g, by
        )
        assert g["lines"] == len(g["cases"])
    g = {"cases": ["a", "b"]}
    by = {
        "a": {"freq": 1400.002, "drift": -0.5, "strongest": 12.0},
        "b": {"freq": 1400.001, "drift": 0.25, "strongest": 80.5},
    }
    assert site.as_measured(g, by) == {
        "freq": [1400.001, 1400.002],
        "drift": [-0.5, 0.25],
        "strongest": 80.5,
    }


def test_a_page_that_names_a_scan_says_how_scans_are_counted():
    none = {"why": ["D1: stacked OFF 23.2 above control maximum 10.7"], "flags": []}
    assert site._scan_numbers(none) == ""
    for c in (
        {"why": ["D1: OFF scan margin over controls scan 1: +5.3"]},
        {"flags": ["off-star scan(s) 3 hold a stronger line"]},
        {"session": "the same line toward other stars in scans 1, 3"},
        {"readers": [{"text": "exceeds its controls in scan 0"}]},
        {"why": ["D17: runs on into 3 off-star scans (scan 2 of the six: S/N 411)"]},
    ):
        note = site._scan_numbers(c)
        assert "from 0" in note and "row 1 of this table" in note, c
    # a count of scans is not a scan's number
    assert (
        site._scan_numbers({"why": ["D1: in 2 of 3 OFF scans, 6 scans in all"]}) == ""
    )


def test_scan_table_does_not_print_a_tie_as_a_plain_yes():
    scan = lambda n, snr, ctrl, above: {  # noqa: E731
        "n": n, "role": "ON", "source": "HIP1", "snr": snr, "ctrl": ctrl, "above": above
    }  # fmt: skip
    c = {
        "scans": [
            scan(1, 4.1, 4.1, True),
            scan(2, 9.0, 4.1, True),
            scan(3, 4.1, 4.1, False),
        ]
    }
    rows = site._scan_table(c).split("<tr>")[2:]
    assert "by under 0.1" in rows[0]
    assert "by under 0.1" not in rows[1] and "<strong>Yes</strong>" in rows[1]
    assert "Yes" not in rows[2]


def test_counts_in_words():
    assert [site._Words(n) for n in (20, 21, 22, 30, 99)] == [
        "Twenty", "Twenty-one", "Twenty-two", "Thirty", "Ninety-nine"
    ]  # fmt: skip
    assert site._Words(100) == "100" and site._Words(9) == "9"
    about = (site.TPL / "about.html").read_text()
    assert "{{errors_n}} things so far" in about
    assert (site.TPL / "errors.html").read_text().count("<article") >= 22


def test_sky_says_what_the_other_sets_hold():
    stars = [
        {"k": k, "cases": cs}
        for k, cs in (("A", []), ("B", []), ("C", ["x"]), ("D", ["y"]))
    ]
    by = {"x": {"status": "closed"}, "y": {"status": "open"}}
    sets = {
        "second": {
            "cases": [
                {"star": "A", "status": "closed"},
                {"star": "C", "status": "open"},
            ]
        },
        "third": {
            "cases": [{"star": "a", "status": "open"}, {"star": "D", "status": "open"}]
        },
    }
    # A (one table writes it in lower case) has no mark and an open signal elsewhere; C is teal with one; D is amber already
    assert site.sky_elsewhere(stars, by, sets) == (1, 1, 1)


def test_a_check_that_was_not_run_gets_no_tick():
    d = data("ledger")
    by = {c["id"]: c for c in d["cases"]}
    rows = site._check_rows(by["q00613"])
    assert [lab for _, lab, res in rows if res.strip().lower() == "not checked"]
