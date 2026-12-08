"""A recurrence rule that was tried and not adopted (it would have been D10).

A transmitter on the sky is seen toward one star. A local one keeps its
telescope frequency whatever the dish points at, so the public hit tables
may list a line there toward many other stars, on other days. This reading
counts the other stars with a catalogued hit within a width of the event's
frequency, anywhere in the survey and at any drift, and compares that count
with the same count at DRAWS frequencies drawn within REACH_HZ of the event
(none within GUARD_HZ of it, and only where the tables hold hits at all, so
a filter notch or a band edge cannot make the event look unusual).

  P = (1 + draws with as many stars or more) / (1 + DRAWS)

The rule would close an event when P times the fixed factor D10_K is below
CHANCE_MAX, with at least MIN_STARS other stars on at least MIN_DAYS
separate days. Nothing is downloaded: it reads data/derived/work/hits.duckdb.

It was prompted by two signals named by another search (xp02 and xp03,
1412.484 MHz), so its width was to be chosen on other events and frozen
before any open event was read. On that development set (tools/d10_null.py
dev, 2026-12-08: 144 events other rules had closed as local, 1,411 injected
controls, nothing within 10 kHz of 1412.484 MHz) it closed 0, 1 and 2 of the
144 at 0.3, 1 and 3 kHz and 1, 1 and 3 of the controls. The 144 are 122 queue
hits, which were selected for having no catalogued hit toward another target
within about 1 kHz and so can hardly be closed by it, and 22 flagged events,
where the chance was below 0.05 for 10, 5 and 7. The plan asked for
no control closed, so no width was kept: W_HZ stays None, run() refuses, and
the rule was never read on an open event or an outside signal. The code is
kept so the result can be repeated.

usage: python -m coldcase.recur CASE_ID ...     read and store recur.json
       python -m coldcase.recur open            every open event, once
       python -m coldcase.recur close CASE_ID ...   rule D10 on named events
"""

import hashlib
import json
import sys

import numpy as np

from . import db, remote

NAME = "recur.json"
WIDTHS_HZ = (300.0, 1000.0, 3000.0)  # the three tried on the development set
W_HZ = None  # the one kept; set when the rule is frozen
REACH_HZ = 1e6
GUARD_HZ = 1e4
BIN_HZ = 1e5
DRAWS = 20000
MIN_STARS = 5
MIN_DAYS = 2
DAY_GAP = 0.5  # days between scans that count as separate days
D10_K = 200  # fixed factor: D10 may be run on at most this many events
CHANCE_MAX = 0.05


def star_of(source):
    s = str(source).upper().strip()
    return s[:-4] if s.endswith("_OFF") else s


def _days(mjd):
    if len(mjd) == 0:
        return 0
    m = np.sort(np.asarray(mjd, float))
    return 1 + int((np.diff(m) > DAY_GAP).sum())


def _draws(freq, f_e, n, seed):
    """n frequencies within REACH_HZ of f_e, none within GUARD_HZ of it, only
    from BIN_HZ-wide bins where some other star has a hit."""
    rng = np.random.default_rng(seed)
    reach, guard, step = REACH_HZ / 1e6, GUARD_HZ / 1e6, BIN_HZ / 1e6
    lo = f_e - reach
    nb = int(round(2 * reach / step))
    covered = np.zeros(nb, bool)
    k = np.floor((freq - lo) / step).astype(int)
    covered[k[(k >= 0) & (k < nb)]] = True
    out = np.empty(0)
    for _ in range(200):
        if len(out) >= n or not covered.any():
            break
        f = rng.uniform(lo, f_e + reach, 2 * n)
        kb = np.minimum(np.floor((f - lo) / step).astype(int), nb - 1)
        out = np.concatenate([out, f[(np.abs(f - f_e) >= guard) & covered[kb]]])
    return out[:n], float(covered.mean())


def _stars_near(by_star, f, w):
    """For each frequency of f, how many stars have a hit within w of it."""
    n = np.zeros(len(f), int)
    for a in by_star:
        n += np.searchsorted(a, f + w, "right") > np.searchsorted(a, f - w, "left")
    return n


def read(freq, star, mjd, f_e, seed=0, widths=WIDTHS_HZ, draws=DRAWS):
    """The reading from arrays of catalogued hits toward other stars (MHz,
    star name, MJD). One entry per width."""
    freq, star, mjd = np.asarray(freq, float), np.asarray(star), np.asarray(mjd, float)
    names, idx = np.unique(star, return_inverse=True) if len(star) else ([], [])
    by_star = [np.sort(freq[idx == i]) for i in range(len(names))]
    fd, covered = _draws(freq, f_e, draws, seed)
    out = {"draws": int(len(fd)), "range_with_hits": round(covered, 3), "widths": []}
    for w_hz in widths:
        w = w_hz / 1e6
        near = np.abs(freq - f_e) <= w
        k = len(set(star[near]))
        null = _stars_near(by_star, fd, w)
        ge = int((null >= k).sum())
        out["widths"].append(
            {
                "half_hz": w_hz,
                "stars": k,
                "days": _days(mjd[near]),
                "mjd_first": float(mjd[near].min()) if near.any() else None,
                "mjd_last": float(mjd[near].max()) if near.any() else None,
                "names": sorted(set(star[near]))[:20],
                "draws_as_many": ge,
                "P": (1 + ge) / (1 + len(fd)) if len(fd) else 1.0,
                "draw_median": float(np.median(null)) if len(null) else 0.0,
                "draw_max": int(null.max()) if len(null) else 0,
            }
        )
    return out


def seed_of(key):
    return int(hashlib.sha256(str(key).encode()).hexdigest()[:8], 16)


def fetch(con, target, band, lo_mhz, hi_mhz):
    """Catalogued hits of the band between two frequencies toward every star
    but the event's own: frequency, star, MJD."""
    r = con.execute(
        "select h.freq, s.source, s.mjd from hits_u h join scans s using (file_id) "
        "where h.freq between ? and ? and s.band=?",
        [lo_mhz, hi_mhz, band],
    ).fetchnumpy()
    star = np.array([star_of(s) for s in r["source"]], dtype=object)
    keep = star != star_of(target)
    return np.asarray(r["freq"], float)[keep], star[keep], np.asarray(r["mjd"], float)[keep]


def measure(con, target, band, f_mhz, key, widths=WIDTHS_HZ, draws=DRAWS):
    """The reading for one frequency toward one star, from the hit tables."""
    reach = (REACH_HZ + max(widths)) / 1e6
    freq, star, mjd = fetch(con, target, band, f_mhz - reach, f_mhz + reach)
    out = read(freq, star, mjd, f_mhz, seed_of(key), widths, draws)
    out.update(target=target, band=band, freq_mhz=f_mhz, hits_other_stars=len(freq))
    return out


def _kept(out, w_hz=None):
    w_hz = W_HZ if w_hz is None else w_hz
    return next(w for w in out["widths"] if w["half_hz"] == w_hz)


def meets(w, k=D10_K):
    return (
        min(1.0, w["P"] * k) < CHANCE_MAX
        and w["stars"] >= MIN_STARS
        and w["days"] >= MIN_DAYS
    )


def closure(out):
    """Rule D10. Returns the evidence text, or None."""
    w = _kept(out)
    if not meets(w):
        return None
    return (
        f"D10: the hit tables list a line within {w['half_hz'] / 1e3:g} kHz of the "
        f"event's telescope frequency toward {w['stars']} other stars on {w['days']} "
        f"separate days (MJD {w['mjd_first']:.0f} to {w['mjd_last']:.0f}); "
        f"{w['draws_as_many']} of {out['draws']} frequencies drawn within 1 MHz have as "
        f"many; chance {min(1.0, w['P'] * D10_K):.2g} with the factor of {D10_K} set "
        f"for up to {D10_K} events"
    )


def describe(out):
    """One line on a reading that does not meet rule D10."""
    w = _kept(out)
    return (
        f"the hit tables list a line within {w['half_hz'] / 1e3:g} kHz of the event's "
        f"telescope frequency toward {w['stars']} other stars on {w['days']} separate "
        f"days; {w['draws_as_many']} of {out['draws']} frequencies drawn within 1 MHz "
        f"have as many (chance {w['P']:.2g}, {min(1.0, w['P'] * D10_K):.2g} with the "
        f"factor of {D10_K})"
    )


def events_read():
    return len(list((remote.ROOT / "cases" / "evidence").glob("*/" + NAME)))


def event(cid):
    """Target, band and telescope frequency of a queue, follow-up or outside
    event, as the other rules take them."""
    from . import ledger, probe

    p = remote.ROOT / "cases" / "evidence" / cid / "evidence.json"
    b = json.loads(p.read_text())
    target, t_e, f_e, _, _ = probe.event_of(b)
    led = ledger.connect()
    band = None
    for tab in ("followup", "external"):
        try:
            row = led.execute(
                f"select band from {tab} where case_id=?", (cid,)
            ).fetchone()
        except Exception:
            row = None
        if row:
            band = row[0]
    if band is None:
        cad = db.cadence_for(db.connect(), target, t_e)
        band = cad[0]["band"] if cad else None
    return target, band, f_e


def run(cid, con=None, say=print):
    if W_HZ is None:
        raise SystemExit("the recurrence rule was not adopted: no width was kept (W_HZ)")
    folder = remote.ROOT / "cases" / "evidence" / cid
    if not (folder / NAME).exists() and events_read() >= D10_K:
        raise SystemExit(
            f"D10 has been run on {D10_K} events, the most its factor allows"
        )
    target, band, f_e = event(cid)
    if band is None:
        say(f"{cid}: cadence not in the hit tables")
        return None
    out = measure(con or db.connect(), target, band, f_e, cid, widths=(W_HZ,))
    out["case_id"] = cid
    (folder / NAME).write_text(json.dumps(out, indent=1))
    say(f"{cid}: {closure(out) or describe(out)}")
    return out


def run_open(say=print):
    """Every open queue and follow-up event and every open outside signal."""
    from . import ledger, probe

    ids = [cid for cid, _ in probe.open_events()]
    try:
        ids += [
            r[0]
            for r in ledger.connect().execute(
                "select case_id from external where status='open' order by case_id"
            )
        ]
    except Exception:
        pass
    con = db.connect()
    return [run(cid, con, say) for cid in ids]


def close(ids, say=print):
    """Apply D10 to the named events of the queue or the follow-up list. An
    open event that meets it is closed."""
    from datetime import datetime, timezone

    from . import ledger, runner

    led = ledger.connect()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for cid in ids:
        p = remote.ROOT / "cases" / "evidence" / cid / NAME
        if not p.exists():
            say(f"{cid}: no {NAME}")
            continue
        out = json.loads(p.read_text())
        text = closure(out)
        if not text:
            say(f"{cid}: not closed. {describe(out)}")
            continue
        if cid.startswith("f"):
            row = led.execute(
                "select status from followup where case_id=?", (cid,)
            ).fetchone()
            if not row or row[0] != "open":
                say(f"{cid}: not open")
                continue
            led.execute(
                "update followup set status='closed', verdict='rfi_identified', why=?, "
                "updated=? where case_id=?",
                (json.dumps([text]), now, cid),
            )
            led.commit()
            say(f"{cid}: closed. {text}")
            continue
        con = runner.queue_db()
        row = con.execute("select status from queue where case_id=?", (cid,)).fetchone()
        if not row or row[0] not in ("open", "open_unread"):
            say(f"{cid}: not an open event of the queue")
            continue
        members = [
            r[0]
            for r in con.execute(
                "select case_id from queue where status='open_member' and note=?",
                (cid,),
            )
        ]
        for m in [cid] + members:
            ledger.add_verdict(
                led,
                {
                    "case_id": m,
                    "role": "triage",
                    "agent": "code",
                    "verdict": "rfi_identified",
                    "confidence": 1.0,
                    "rationale": text
                    + (
                        "" if m == cid else f"; this line belongs to the event of {cid}"
                    ),
                    "evidence_refs": [text],
                },
            )
            runner.set_status(con, m, "closed", "rfi_identified")
            runner.log(f"{m} closed: rfi_identified (recurrence, D10)")
        say(f"{cid}: closed. {text}")


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__)
    elif a[0] == "open":
        run_open()
    elif a[0] == "close":
        close(a[1:])
    else:
        con = db.connect()
        for cid in a:
            run(cid, con)


if __name__ == "__main__":
    main()
