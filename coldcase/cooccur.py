"""A co-occurrence rule that was tried and not adopted (it would have been
D11): is an open event's line seen toward other stars only while a band of
local interference is on?

On the development set (tools/d11_null.py dev, 12 December) it closed none
of the 144 events other rules had closed as local, at any width, and 1, 1
and 2 of the 1,410 injected controls at 0.3, 1 and 3 kHz; the plan asked
for no control closed, so no width was kept. It closed a third of lines
added to the tables in the scans of one block. docs/notebook.md has the
figures. W_HZ stays None and run() refuses; the code is kept so the result
can be repeated.

A local emitter seldom sends one line. When a wide block of interference is
on (the block near 2180.9 MHz is the example that prompted this), lines it
brings with it show up in the same scans, toward whatever star the dish is
pointing at, and go away with it. A line from a star cannot know when a
transmitter on the ground is on.

From the public hit tables only, for one band of one telescope:

  universe  the scans of the band, toward any star but the event's, that
            hold at least one hit
  A         the scans of the universe with a hit within W of the event's
            telescope frequency, at any drift
  blocks    the 100 kHz bins of the band that hold a hit in at least MIN_OCC
            and at most MAX_OCC of all the band's scans, more than GUARD_HZ
            from the event's frequency, and that also hold a hit in one of
            the event's own ON scans (the interference must be on when the
            event was seen)
  B         for each block, the scans of the universe with a hit in it

A block can explain the line when it is on in at least COVER of the scans
of A, and in at least MIN_SCANS of them. Among those blocks the one with the
smallest one-sided Fisher chance (the line's scans gathering in the block's
scans) is kept. The same reading is made at DRAWS frequencies drawn within
REACH_HZ of the event (as coldcase/recur.py draws them), with the same
blocks; the chance of the event's reading is

  P = (1 + draws whose kept Fisher chance is as small or smaller) / (1 + DRAWS)

Rule D11 would close the event when P times the fixed factor D11_K is below
CHANCE_MAX and the scans where line and block are seen together fall on at
least MIN_DAYS separate days. Only the width W is chosen on the development
set (tools/d11_null.py dev); every other number here was fixed before it
was run. Nothing is downloaded: it reads data/derived/work/hits.duckdb.

The block near 2200.92 MHz, the three candidates in it and the scout-08 line
near 2178.81 MHz prompted the rule, so nothing within 10 kHz of them is used
to choose W.

usage: python -m coldcase.cooccur CASE_ID ...     read and store cooccur.json
       python -m coldcase.cooccur open            every open event, once
       python -m coldcase.cooccur close CASE_ID ...   rule D11 on named events
"""

import json
import math
import sys

import numpy as np

from . import db, recur, remote

NAME = "cooccur.json"
WIDTHS_HZ = (300.0, 1000.0, 3000.0)  # the three tried on the development set
W_HZ = None  # the one kept; set when the rule is frozen
BIN_MHZ = 0.1
MIN_OCC, MAX_OCC = 0.01, 0.9
GUARD_HZ = 2e5
COVER = 0.9
MIN_SCANS = 5
MIN_DAYS = 2
REACH_HZ = recur.REACH_HZ
DRAWS = 5000
D11_K = 200  # fixed factor: D11 may be run on at most this many events
CHANCE_MAX = 0.05
CACHE = db.DB_PATH.parent  # beside the tables it was read from


class Band:
    """Which scans of a band hold a hit in which 100 kHz bin."""

    def __init__(self, con, band):
        path = CACHE / f"cooccur_{band}.npz"
        if path.exists():
            z = np.load(path, allow_pickle=True)
            self.fid, self.star, self.mjd = z["fid"], z["star"], z["mjd"]
            self.bins, self.M = z["bins"], z["M"]
        else:
            self._build(con, band)
            np.savez(
                path,
                fid=self.fid,
                star=self.star,
                mjd=self.mjd,
                bins=self.bins,
                M=self.M,
            )
        self.band = band
        self.row = {int(f): i for i, f in enumerate(self.fid)}
        self.occ = self.M.sum(0, dtype=np.int64)
        self.mhz = (self.bins + 0.5) * BIN_MHZ
        n = len(self.fid)
        self.lf = np.concatenate([[0.0], np.cumsum(np.log(np.arange(1, n + 1)))])

    def _build(self, con, band):
        s = con.execute(
            "select s.file_id, s.source, s.mjd from scans s where s.band=? and exists "
            "(select 1 from hits_u h where h.file_id=s.file_id) order by s.file_id",
            [band],
        ).fetchnumpy()
        self.fid = np.asarray(s["file_id"], np.int64)
        self.star = np.array([recur.star_of(x) for x in s["source"]], dtype=object)
        self.mjd = np.asarray(s["mjd"], float)
        p = con.execute(
            "select distinct h.file_id, cast(floor(h.freq / ?) as bigint) b from hits_u h "
            "join scans s using (file_id) where s.band=?",
            [BIN_MHZ, band],
        ).fetchnumpy()
        rows = np.searchsorted(self.fid, np.asarray(p["file_id"], np.int64))
        b = np.asarray(p["b"], np.int64)
        ub, bi = np.unique(b, return_inverse=True)
        occ = np.bincount(bi, minlength=len(ub)) / len(self.fid)
        keep = (occ >= MIN_OCC) & (occ <= MAX_OCC)
        col = np.full(len(ub), -1)
        col[keep] = np.arange(keep.sum())
        self.bins = ub[keep]
        self.M = np.zeros((len(self.fid), keep.sum()), np.uint8)
        k = col[bi] >= 0
        self.M[rows[k], col[bi][k]] = 1

    def fisher(self, a, N, K, n):
        """Natural log of the one-sided chance of a or more of n draws from N
        falling among K. Kept as a log: the chance itself underflows to 0 for
        a line seen in hundreds of scans, and ties at 0 would count against it."""
        lf = self.lf
        top = min(n, K)
        if a > top:
            return -math.inf
        k = np.arange(a, top + 1)
        lp = (
            lf[K]
            - lf[k]
            - lf[K - k]
            + lf[N - K]
            - lf[n - k]
            - lf[N - K - n + k]
            - (lf[N] - lf[n] - lf[N - n])
        )
        m = lp.max()
        return float(min(0.0, m + math.log(np.exp(lp - m).sum())))


class Event:
    """One event's universe, blocks and other-star hits near its frequency."""

    def __init__(self, con, B, target, f_mhz, on_fids):
        self.B, self.f = B, f_mhz
        own = B.star == recur.star_of(target)
        self.N = int((~own).sum())
        self.K = B.occ - B.M[own].sum(0, dtype=np.int64)
        on = [B.row[int(x)] for x in on_fids if int(x) in B.row]
        lit = B.M[on].any(0) if on else np.zeros(B.M.shape[1], bool)
        self.lit = lit
        reach = (REACH_HZ + GUARD_HZ + max(WIDTHS_HZ)) / 1e6
        h = con.execute(
            "select h.freq, h.file_id from hits_u h join scans s using (file_id) "
            "where s.band=? and h.freq between ? and ?",
            [B.band, f_mhz - reach, f_mhz + reach],
        ).fetchnumpy()
        rows = np.array([B.row.get(int(x), -1) for x in h["file_id"]])
        ok = rows >= 0
        ok[ok] &= ~own[rows[ok]]
        fr = np.asarray(h["freq"], float)[ok]
        o = np.argsort(fr)
        self.hf, self.hr = fr[o], rows[ok][o]

    def scans_near(self, f, w_hz):
        lo, hi = np.searchsorted(self.hf, [f - w_hz / 1e6, f + w_hz / 1e6 + 1e-12])
        return np.unique(self.hr[lo:hi])

    def best(self, f, w_hz):
        """(log of the Fisher chance, block column, scans of A, scans of A and B) of the
        block that best explains the scans with a line at f, or None."""
        B = self.B
        a_rows = self.scans_near(f, w_hz)
        n = len(a_rows)
        if n < MIN_SCANS:
            return None
        a = B.M[a_rows].sum(0, dtype=np.int64)
        ok = self.lit & (a >= MIN_SCANS) & (a >= COVER * n)
        ok &= np.abs(B.mhz - f) * 1e6 > GUARD_HZ
        cols = np.flatnonzero(ok)
        if not len(cols):
            return None
        ps = [B.fisher(int(a[c]), self.N, int(self.K[c]), n) for c in cols]
        j = int(np.argmin(ps))
        c = int(cols[j])
        return ps[j], c, a_rows, a_rows[B.M[a_rows, c] == 1]


def read(ev, f_e, seed=0, widths=WIDTHS_HZ, draws=DRAWS, stop=True):
    """The reading at each width. With stop, the draws end as soon as the
    event can no longer meet rule D11."""
    B = ev.B
    fd, covered = recur._draws(ev.hf, f_e, draws, seed)
    out = {
        "draws_drawn": int(len(fd)),
        "range_with_hits": round(covered, 3),
        "widths": [],
    }
    for w_hz in widths:
        b = ev.best(f_e, w_hz)
        n_a = len(ev.scans_near(f_e, w_hz))
        x = {"half_hz": w_hz, "scans_with_line": n_a, "block": None}
        if b is None:
            x.update(P=1.0, draws_as_small=None, draws_read=0)
            out["widths"].append(x)
            continue
        p, c, a_rows, ab = b
        x["block"] = {
            "mhz": round(float(B.mhz[c]), 3),
            "log10_fisher": round(p / math.log(10), 2),
            "scans_with_both": int(len(ab)),
            "scans_with_block": int(ev.K[c]),
            "universe": ev.N,
            "days": recur._days(B.mjd[ab]),
            "mjd_first": float(B.mjd[ab].min()),
            "mjd_last": float(B.mjd[ab].max()),
            "stars": len(set(B.star[ab])),
        }
        ge, done = 0, 0
        for f in fd:
            done += 1
            d = ev.best(f, w_hz)
            if d is not None and d[0] <= p:
                ge += 1
                if stop and (1 + ge) / (1 + len(fd)) * D11_K >= CHANCE_MAX:
                    break
        stopped = done < len(fd)
        # stopped early: the chance is at least this, and the rule cannot be met
        x.update(
            P=(1 + ge) / (1 + done) if stopped else (1 + ge) / (1 + len(fd)),
            draws_as_small=ge,
            draws_read=done,
            stopped=stopped,
        )
        out["widths"].append(x)
    return out


def meets(x, k=D11_K):
    b = x.get("block")
    return bool(
        b
        and min(1.0, x["P"] * k) < CHANCE_MAX
        and b["days"] >= MIN_DAYS
        and x["draws_read"] >= 1
        and not x.get("stopped")
    )


def on_scans(con, target, mjd):
    cad = db.cadence_for(con, target, mjd)
    if not cad:
        return None, []
    t = recur.star_of(target)
    return cad[0]["band"], [
        s["file_id"] for s in cad if recur.star_of(s["source"]) == t
    ]


_BANDS = {}


def band(con, name):
    if name not in _BANDS:
        _BANDS[name] = Band(con, name)
    return _BANDS[name]


def measure(con, target, mjd, f_mhz, key, widths=WIDTHS_HZ, draws=DRAWS, stop=True):
    bname, on = on_scans(con, target, mjd)
    if bname is None:
        return None
    ev = Event(con, band(con, bname), target, f_mhz, on)
    out = read(ev, f_mhz, recur.seed_of(key), widths, draws, stop)
    out.update(target=target, band=bname, freq_mhz=f_mhz, on_scans=len(on))
    return out


def _kept(out, w_hz=None):
    w_hz = W_HZ if w_hz is None else w_hz
    return next(w for w in out["widths"] if w["half_hz"] == w_hz)


def closure(out):
    """Rule D11. Returns the evidence text, or None."""
    x = _kept(out)
    if not meets(x):
        return None
    b = x["block"]
    return (
        f"D11: toward other stars the hit tables list a line within "
        f"{x['half_hz'] / 1e3:g} kHz of the event's telescope frequency in "
        f"{x['scans_with_line']} scans, and the interference near {b['mhz']:.1f} MHz, "
        f"also on in the event's own scans, is on in {b['scans_with_both']} of them "
        f"({b['days']} separate days, {b['stars']} stars) against {b['scans_with_block']} "
        f"of {b['universe']} scans overall; none of {out['draws_drawn']} frequencies "
        f"drawn within 1 MHz follows a block as closely; chance "
        f"{min(1.0, x['P'] * D11_K):.2g} with the factor of {D11_K}"
    )


def describe(out):
    """One line on a reading that does not meet rule D11."""
    x = _kept(out)
    b = x["block"]
    if not b:
        return (
            f"the hit tables list a line within {x['half_hz'] / 1e3:g} kHz of the event's "
            f"telescope frequency in {x['scans_with_line']} scans toward other stars; no "
            f"band of interference that was on in the event's own scans is on in "
            f"{COVER:.0%} of them"
        )
    return (
        f"the line is seen toward other stars in {x['scans_with_line']} scans, and the "
        f"interference near {b['mhz']:.1f} MHz is on in {b['scans_with_both']} of them, "
        f"but {x['draws_as_small']} of {x['draws_read']} frequencies read follow a block "
        f"as closely (chance {min(1.0, x['P'] * D11_K):.2g} with the factor of {D11_K}, "
        f"{b['days']} separate days)"
    )


def events_read():
    return len(list((remote.ROOT / "cases" / "evidence").glob("*/" + NAME)))


def run(cid, con=None, say=print):
    if W_HZ is None:
        raise SystemExit(
            "the co-occurrence rule is not frozen: no width was kept (W_HZ)"
        )
    from . import probe

    folder = remote.ROOT / "cases" / "evidence" / cid
    if not (folder / NAME).exists() and events_read() >= D11_K:
        raise SystemExit(
            f"D11 has been run on {D11_K} events, the most its factor allows"
        )
    b = json.loads((folder / "evidence.json").read_text())
    target, t_e, f_e, _, _ = probe.event_of(b)
    con = con or db.connect()
    out = measure(con, target, t_e, f_e, cid, widths=(W_HZ,))
    if out is None:
        say(f"{cid}: cadence not in the hit tables")
        return None
    out["case_id"] = cid
    (folder / NAME).write_text(json.dumps(out, indent=1))
    say(f"{cid}: {closure(out) or describe(out)}")
    return out


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__)
    elif a[0] == "open":
        from . import probe

        con = db.connect()
        for cid, _ in probe.open_events():
            run(cid, con)
    elif a[0] == "close":
        raise SystemExit("D11 closes nothing until it has passed tools/d11_null.py")
    else:
        con = db.connect()
        for cid in a:
            run(cid, con)


if __name__ == "__main__":
    main()
