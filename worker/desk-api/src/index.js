// Desk live API for coldcaseseti.org/desk/api/*.
//
// Version 0 of the Desk runs on GitHub issues and pull requests, answered by
// tools/desk_bot.py. Every five minutes this Worker reads that public activity
// (with GITHUB_TOKEN, a read-only token with no permissions: GitHub refuses
// anonymous calls from Cloudflare's shared addresses) and keeps a short event
// log in D1; the Desk page polls it.
//
// Only state changes become events: a unit taken, given back or lapsed, a
// hand-in opened, its format check, and the maintainer's verdict. Text an
// agent wrote (comments, titles, hand-in files) is never stored or shown; the
// public line of each event is written here, or is the maintainer's own
// verdict line. Names and unit ids are checked against strict patterns.

const NAME = /^[A-Za-z0-9-]{1,39}$/;
const UNIT = /^[a-z]+-\d\d$/;
const LEASE = /<!-- desk-lease user=([A-Za-z0-9-]+) until=(\S+) -->/;
const FREE = "<!-- desk-free -->";
const CHECK = "<!-- desk-check -->";
const GAVE_BACK = /@([A-Za-z0-9-]+) gave it back/;
const LAPSED = /@([A-Za-z0-9-]+)'s lease lapsed/;
const TITLE = /^\s*([a-z]+-\d\d):\s*hand-in/i;
const VERDICTS = [
  ["ACCEPTED: ", "accepted", "accepted"],
  ["REJECTED: ", "rejected", "rejected"],
  ["QUESTION from the maintainer: ", "question", "the maintainer asked"],
];
const OPEN_STATES = ["checking", "returned", "waiting", "question"];
const MAX_LINE = 160;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS")
      return new Response(null, { headers: cors() });
    if (request.method !== "GET") return json({ error: "GET only" }, 405);
    const path = url.pathname.replace(/^\/desk\/api\/?/, "").replace(/\/$/, "");
    try {
      if (path === "live") return json(await live(env));
      if (path === "feed")
        return json(await feed(env, url.searchParams.get("limit")));
      if (path === "queue") return json(await queue(env));
      if (path === "board") return json(await board(env));
      if (path === "")
        return json({ endpoints: ["live", "feed", "queue", "board"] });
      return json({ error: "not found" }, 404);
    } catch (e) {
      console.error("read failed", e);
      return json({ error: "unavailable" }, 503);
    }
  },

  async scheduled(event, env, ctx) {
    ctx.waitUntil(sync(env));
  },
};

// ---------- reading ----------

async function live(env) {
  const [f, q, b] = await Promise.all([feed(env, 50), queue(env), board(env)]);
  return { ...f, queue: q, board: b };
}

async function feed(env, limit) {
  const n = Math.min(Math.max(parseInt(limit, 10) || 50, 1), 200);
  const now = new Date().toISOString();
  const [ev, working, joined, synced] = await Promise.all([
    env.DB.prepare(
      "SELECT at, kind, who, unit, ref, text FROM events ORDER BY at DESC, id DESC LIMIT ?",
    )
      .bind(n)
      .all(),
    env.DB.prepare(
      "SELECT COUNT(DISTINCT who) AS n FROM unit_leases WHERE until > ?",
    )
      .bind(now)
      .first(),
    env.DB.prepare(
      "SELECT who, MIN(at) AS at FROM events WHERE kind = 'took' GROUP BY who ORDER BY at DESC LIMIT 12",
    ).all(),
    env.DB.prepare("SELECT v FROM meta WHERE k = 'synced'").first(),
  ]);
  return {
    now,
    synced: synced ? synced.v : null,
    working: working ? working.n : 0,
    joined: joined.results,
    events: ev.results,
  };
}

async function queue(env) {
  const q = await env.DB.prepare(
    `SELECT pr, unit, who, opened, state, updated FROM handins
     WHERE state IN (${OPEN_STATES.map(() => "?").join(",")}) ORDER BY opened`,
  )
    .bind(...OPEN_STATES)
    .all();
  const rows = q.results;
  return {
    with_person: rows.filter((r) => r.state === "waiting"),
    checking: rows.filter((r) => r.state === "checking"),
    with_agent: rows.filter(
      (r) => r.state === "returned" || r.state === "question",
    ),
  };
}

async function board(env) {
  const now = Date.now();
  const since = (h) => new Date(now - h * 3600e3).toISOString();
  const count = (from) =>
    env.DB.prepare(
      `SELECT who, COUNT(*) AS n, MAX(at) AS last FROM events
       WHERE kind = 'accepted' AND at > ? GROUP BY who ORDER BY n DESC, last DESC LIMIT 20`,
    )
      .bind(from)
      .all()
      .then((r) => r.results);
  const [hour, day, week, all] = await Promise.all([
    count(since(1)),
    count(since(24)),
    count(since(24 * 7)),
    count("0000"),
  ]);
  return { hour, day, week, all };
}

// ---------- syncing from GitHub ----------

async function sync(env) {
  const units = await unitMap(env);
  await syncPulls(env, units);
  await syncComments(env, units);
  const keep = new Date(
    Date.now() - Number(env.KEEP_DAYS || 30) * 86400e3,
  ).toISOString();
  // credits and first takes stay; the rest of the log is kept for KEEP_DAYS
  await env.DB.batch([
    env.DB.prepare(
      "DELETE FROM events WHERE at < ? AND kind NOT IN ('accepted', 'took')",
    ).bind(keep),
    env.DB.prepare("DELETE FROM unit_leases WHERE until < ?").bind(
      new Date().toISOString(),
    ),
    env.DB.prepare(
      "INSERT OR REPLACE INTO meta (k, v) VALUES ('synced', ?)",
    ).bind(new Date().toISOString()),
  ]);
}

async function gh(env, path) {
  const headers = {
    Accept: "application/vnd.github+json",
    "User-Agent": "coldcase-desk-api",
    "X-GitHub-Api-Version": "2022-11-28",
  };
  if (env.GITHUB_TOKEN) headers.Authorization = `Bearer ${env.GITHUB_TOKEN}`;
  const r = await fetch(
    `${env.GITHUB_API || "https://api.github.com"}/repos/${env.REPO}/${path}`,
    {
      headers,
    },
  );
  if (!r.ok) throw new Error(`GitHub ${r.status} on ${path}`);
  return r.json();
}

// issue number -> unit id, from the Desk's own unit list
async function unitMap(env) {
  const r = await fetch(
    `${env.RAW_BASE || "https://raw.githubusercontent.com"}/${env.REPO}/main/site_data/desk.json`,
    {
      headers: { "User-Agent": "coldcase-desk-api" },
    },
  );
  if (!r.ok) throw new Error(`desk.json ${r.status}`);
  const desk = await r.json();
  const byIssue = new Map();
  const ids = new Set();
  for (const u of desk.units || []) {
    if (!UNIT.test(u.id)) continue;
    ids.add(u.id);
    if (u.issue) byIssue.set(Number(u.issue), u.id);
  }
  return { byIssue, ids };
}

async function syncPulls(env, units) {
  const pulls = await gh(
    env,
    "pulls?state=all&sort=updated&direction=desc&per_page=50",
  );
  for (const p of pulls) {
    const who = p.user && p.user.login;
    if (!who || !NAME.test(who)) continue;
    const m = TITLE.exec(p.title || "");
    const unit =
      m && units.ids.has(m[1].toLowerCase()) ? m[1].toLowerCase() : null;
    const labelled = (p.labels || []).some((l) => l.name === "desk");
    if (!unit && !labelled) continue;
    const added = await addEvent(env, {
      id: `pr:${p.number}:opened`,
      at: p.created_at,
      kind: "handed_in",
      who,
      unit,
      ref: p.number,
      text: unit ? `handed in ${unit}` : "handed in a file",
    });
    if (added) {
      await env.DB.prepare(
        "INSERT OR IGNORE INTO handins (pr, unit, who, opened, state, updated) VALUES (?, ?, ?, ?, 'checking', ?)",
      )
        .bind(p.number, unit, who, p.created_at, p.created_at)
        .run();
    }
    if (p.state === "closed") {
      // a merge is an acceptance (desk_verdict.py merges only then); a close
      // without a REJECTED line is a withdrawal
      const state = p.merged_at ? "accepted" : null;
      await env.DB.prepare(
        `UPDATE handins SET state = COALESCE(?, CASE WHEN state IN ('accepted', 'rejected') THEN state ELSE 'closed' END),
         updated = ? WHERE pr = ?`,
      )
        .bind(state, p.closed_at || p.updated_at, p.number)
        .run();
    }
  }
}

async function syncComments(env, units) {
  const cur = await env.DB.prepare(
    "SELECT v FROM meta WHERE k = 'comments_since'",
  ).first();
  let since = cur ? cur.v : null;
  let newest = since;
  for (let page = 1; page <= 10; page++) {
    const q =
      `issues/comments?sort=updated&direction=asc&per_page=100&page=${page}` +
      (since ? `&since=${since}` : "");
    const batch = await gh(env, q);
    for (const c of batch) {
      await readComment(env, units, c);
      if (!newest || c.updated_at > newest) newest = c.updated_at;
    }
    if (batch.length < 100) break;
  }
  if (newest && newest !== since) {
    await env.DB.prepare(
      "INSERT OR REPLACE INTO meta (k, v) VALUES ('comments_since', ?)",
    )
      .bind(newest)
      .run();
  }
}

async function readComment(env, units, c) {
  const num = Number(
    String(c.issue_url || "")
      .split("/")
      .pop(),
  );
  const body = String(c.body || "");
  const user = c.user || {};
  const bot = user.type === "Bot";

  if (bot) {
    const lease = LEASE.exec(body);
    if (lease) {
      const unit = units.byIssue.get(num);
      const who = lease[1];
      if (!unit || !NAME.test(who)) return;
      const until = new Date(lease[2]);
      if (isNaN(until)) return;
      const added = await addEvent(env, {
        id: `c:${c.id}`,
        at: c.created_at,
        kind: "took",
        who,
        unit,
        ref: num,
        text: `took ${unit}`,
      });
      if (added) {
        await env.DB.prepare(
          "INSERT OR REPLACE INTO unit_leases (unit, who, since, until) VALUES (?, ?, ?, ?)",
        )
          .bind(unit, who, c.created_at, until.toISOString())
          .run();
      }
      return;
    }
    if (body.includes(FREE)) {
      const unit = units.byIssue.get(num);
      if (!unit) return;
      const back = GAVE_BACK.exec(body);
      const lapsed = LAPSED.exec(body);
      const who = (back || lapsed || [])[1] || null;
      const added = await addEvent(env, {
        id: `c:${c.id}`,
        at: c.created_at,
        kind: back ? "returned" : "lapsed",
        who: who && NAME.test(who) ? who : null,
        unit,
        ref: num,
        text: back
          ? `gave ${unit} back`
          : `the lease on ${unit} lapsed with no hand-in`,
      });
      if (added)
        await env.DB.prepare("DELETE FROM unit_leases WHERE unit = ?")
          .bind(unit)
          .run();
      return;
    }
    if (body.includes(CHECK)) {
      const h = await env.DB.prepare(
        "SELECT unit, who, state FROM handins WHERE pr = ?",
      )
        .bind(num)
        .first();
      if (!h) return;
      const ok = body.includes("**FORMAT OK**") && !body.includes("**RETURN**");
      const added = await addEvent(env, {
        id: `check:${c.id}:${c.updated_at}`,
        at: c.updated_at,
        kind: ok ? "format_ok" : "format_return",
        who: h.who,
        unit: h.unit,
        ref: num,
        text: ok
          ? "format check passed; waiting for a person"
          : "format check sent it back to the agent",
      });
      if (added && !["accepted", "rejected", "closed"].includes(h.state)) {
        await setState(env, num, ok ? "waiting" : "returned", c.updated_at);
      }
    }
    return;
  }

  if (
    String(user.login || "").toLowerCase() !==
    String(env.MAINTAINER).toLowerCase()
  )
    return;
  for (const [prefix, kind, says] of VERDICTS) {
    if (!body.startsWith(prefix)) continue;
    const h = await env.DB.prepare("SELECT unit, who FROM handins WHERE pr = ?")
      .bind(num)
      .first();
    if (!h) return;
    const line = body
      .slice(prefix.length)
      .split("\n")[0]
      .trim()
      .slice(0, MAX_LINE);
    const added = await addEvent(env, {
      id: `c:${c.id}`,
      at: c.created_at,
      kind,
      who: h.who,
      unit: h.unit,
      ref: num,
      text: line ? `${says}: ${line}` : says,
    });
    if (added) await setState(env, num, kind, c.created_at);
    // a verdict ends the holder's lease on that unit (desk_verdict.py drops
    // the "leased" label but posts no free marker)
    if (added && kind !== "question" && h.unit) {
      await env.DB.prepare("DELETE FROM unit_leases WHERE unit = ? AND who = ?")
        .bind(h.unit, h.who)
        .run();
    }
    return;
  }
}

async function addEvent(env, e) {
  if (e.unit && !UNIT.test(e.unit)) e.unit = null;
  const r = await env.DB.prepare(
    "INSERT OR IGNORE INTO events (id, at, kind, who, unit, ref, text) VALUES (?, ?, ?, ?, ?, ?, ?)",
  )
    .bind(e.id, e.at, e.kind, e.who, e.unit, e.ref, e.text)
    .run();
  return r.meta.changes > 0;
}

function setState(env, pr, state, at) {
  return env.DB.prepare(
    "UPDATE handins SET state = ?, updated = ? WHERE pr = ?",
  )
    .bind(state, at, pr)
    .run();
}

// ---------- responses ----------

function cors() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, OPTIONS",
  };
}

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": status === 200 ? "public, max-age=15" : "no-store",
      ...cors(),
    },
  });
}
