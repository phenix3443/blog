import test from "node:test";
import assert from "node:assert/strict";
import { handleRequest, isLikelyBot, normalizePath, shanghaiDay } from "../src/index.js";

function createMockDb() {
  const site = { pv: 0, uv: 0 };
  const daily = new Map();
  const pages = new Map();
  const seen = new Set();

  function run(sql, params) {
    if (sql.startsWith("INSERT OR IGNORE INTO seen_visitors")) {
      const key = `${params[0]}::${params[1]}`;
      const isNew = !seen.has(key);
      if (isNew) seen.add(key);
      return { results: [], meta: { changes: isNew ? 1 : 0 } };
    }
    if (sql.startsWith("INSERT INTO site_totals")) {
      site.pv += 1;
      site.uv += params[0];
      return { results: [], meta: { changes: 1 } };
    }
    if (sql.startsWith("INSERT INTO daily_totals")) {
      const cur = daily.get(params[0]) || { pv: 0, uv: 0 };
      cur.pv += 1;
      cur.uv += params[1];
      daily.set(params[0], cur);
      return { results: [], meta: { changes: 1 } };
    }
    if (sql.startsWith("INSERT INTO page_totals")) {
      const cur = pages.get(params[0]) || { pv: 0, uv: 0 };
      cur.pv += 1;
      cur.uv += params[1];
      pages.set(params[0], cur);
      return { results: [], meta: { changes: 1 } };
    }
    if (sql.startsWith("SELECT pv, uv FROM site_totals")) {
      return { results: [{ ...site }], meta: {} };
    }
    if (sql.startsWith("SELECT pv, uv FROM daily_totals")) {
      const cur = daily.get(params[0]);
      return { results: cur ? [{ ...cur }] : [], meta: {} };
    }
    if (sql.startsWith("SELECT pv, uv FROM page_totals")) {
      const cur = pages.get(params[0]);
      return { results: cur ? [{ ...cur }] : [], meta: {} };
    }
    throw new Error(`Unexpected SQL: ${sql}`);
  }

  return {
    prepare(sql) {
      let bound = [];
      return {
        sql,
        bind(...args) {
          bound = args;
          return this;
        },
        _exec() {
          return run(sql, bound);
        },
      };
    },
    async batch(stmts) {
      return stmts.map((s) => s._exec());
    },
  };
}

test("normalizePath cleans query, duplicates, and trailing slash", () => {
  assert.equal(normalizePath("/posts/openclaw-architecture?ref=1#top"), "/posts/openclaw-architecture/");
  assert.equal(normalizePath("//posts//hermes-architecture/"), "/posts/hermes-architecture/");
  assert.equal(normalizePath("/"), "/");
  assert.equal(normalizePath("https://blog.panghuli.cn/about"), "/about/");
});

test("shanghaiDay uses UTC+8 calendar date", () => {
  assert.equal(shanghaiDay(new Date("2026-12-11T15:59:59Z")), "2026-12-11");
  assert.equal(shanghaiDay(new Date("2026-12-11T16:00:00Z")), "2026-12-12");
});

test("isLikelyBot filters crawlers and allows browsers", () => {
  assert.equal(isLikelyBot("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"), false);
  assert.equal(isLikelyBot("Googlebot/2.1 (+http://www.google.com/bot.html)"), true);
  assert.equal(isLikelyBot("curl/8.5.0"), true);
  assert.equal(isLikelyBot(""), true);
});

test("handleRequest tracks PV/UV accurately across visitors, pages, and bots", async () => {
  const env = { DB: createMockDb(), ALLOWED_HOST: "blog.panghuli.cn", HASH_SALT: "test-salt" };
  const now = new Date("2026-12-11T17:00:00Z");
  const browserUA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36";

  const post = (path, ip, ua = browserUA, origin = "https://blog.panghuli.cn") =>
    handleRequest(
      new Request("https://blog.panghuli.cn/api/visitor-stats", {
        method: "POST",
        headers: {
          "content-type": "application/json",
          "cf-connecting-ip": ip,
          "user-agent": ua,
          origin,
        },
        body: JSON.stringify({ path }),
      }),
      env,
      { now }
    );

  // Visitor A first visit to /posts/a/
  let res = await post("/posts/a", "1.1.1.1");
  assert.equal(res.status, 200);
  assert.deepEqual(await res.json(), {
    page_pv: 1,
    page_uv: 1,
    today_pv: 1,
    today_uv: 1,
    site_pv: 1,
    site_uv: 1,
  });

  // Visitor A revisits /posts/a/ -> PV increments, UV stays 1
  res = await post("/posts/a/", "1.1.1.1");
  assert.deepEqual(await res.json(), {
    page_pv: 2,
    page_uv: 1,
    today_pv: 2,
    today_uv: 1,
    site_pv: 2,
    site_uv: 1,
  });

  // Visitor A visits /posts/b/ -> page_uv=1, today_uv & site_uv stay 1
  res = await post("/posts/b/", "1.1.1.1");
  assert.deepEqual(await res.json(), {
    page_pv: 1,
    page_uv: 1,
    today_pv: 3,
    today_uv: 1,
    site_pv: 3,
    site_uv: 1,
  });

  // Visitor B visits /posts/a/ -> all PVs and UVs increment
  res = await post("/posts/a/", "2.2.2.2");
  assert.deepEqual(await res.json(), {
    page_pv: 3,
    page_uv: 2,
    today_pv: 4,
    today_uv: 2,
    site_pv: 4,
    site_uv: 2,
  });

  // Bot visit does not increment counts
  res = await post("/posts/a/", "3.3.3.3", "Googlebot/2.1");
  assert.deepEqual(await res.json(), {
    page_pv: 3,
    page_uv: 2,
    today_pv: 4,
    today_uv: 2,
    site_pv: 4,
    site_uv: 2,
  });

  // Foreign origin is rejected
  res = await post("/posts/a/", "4.4.4.4", browserUA, "https://evil.example");
  assert.equal(res.status, 403);
});
