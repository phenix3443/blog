const BOT_RE =
  /bot|crawler|spider|slurp|mediapartners|facebookexternalhit|whatsapp|telegrambot|discordbot|headless|phantom|playwright|puppeteer|curl|wget|python-requests|go-http-client|axios|node-fetch|uptime|monitor/i;

export function shanghaiDay(now = new Date()) {
  const shifted = new Date(now.getTime() + 8 * 60 * 60 * 1000);
  return shifted.toISOString().slice(0, 10);
}

export function normalizePath(raw) {
  if (typeof raw !== "string") return "/";
  const trimmed = raw.trim();
  if (!trimmed) return "/";
  let path = trimmed;
  try {
    if (trimmed.startsWith("http://") || trimmed.startsWith("https://")) {
      path = new URL(trimmed).pathname;
    } else {
      const normalized = trimmed.replace(/^\/+/, "/");
      path = new URL(normalized, "https://example.invalid").pathname;
    }
  } catch {
    return "/";
  }
  path = path.replace(/\/{2,}/g, "/");
  if (!path.startsWith("/")) path = "/" + path;
  if (path.length > 1 && !path.endsWith("/") && !/\.[a-z0-9]{1,8}$/i.test(path)) {
    path += "/";
  }
  if (path.length > 256) path = path.slice(0, 256);
  return path;
}

export function isLikelyBot(ua) {
  if (!ua || typeof ua !== "string") return true;
  return BOT_RE.test(ua);
}

export async function hashVisitor(ip, ua, salt) {
  const input = new TextEncoder().encode(`${ip || "unknown"}|${ua || ""}|${salt || ""}`);
  const digest = await crypto.subtle.digest("SHA-256", input);
  return Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, "0")).join("");
}

function jsonResponse(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
    },
  });
}

function isAllowedOrigin(request, allowedHost) {
  const origin = request.headers.get("origin");
  if (origin) {
    try {
      return new URL(origin).hostname === allowedHost;
    } catch {
      return false;
    }
  }
  const referer = request.headers.get("referer");
  if (referer) {
    try {
      return new URL(referer).hostname === allowedHost;
    } catch {
      return false;
    }
  }
  return request.method === "GET";
}

async function readTotals(db, day, path) {
  const [siteRes, dayRes, pageRes] = await db.batch([
    db.prepare("SELECT pv, uv FROM site_totals WHERE id = 1"),
    db.prepare("SELECT pv, uv FROM daily_totals WHERE day = ?").bind(day),
    db.prepare("SELECT pv, uv FROM page_totals WHERE path = ?").bind(path),
  ]);
  const site = siteRes.results?.[0] || { pv: 0, uv: 0 };
  const today = dayRes.results?.[0] || { pv: 0, uv: 0 };
  const page = pageRes.results?.[0] || { pv: 0, uv: 0 };
  return {
    page_pv: Number(page.pv) || 0,
    page_uv: Number(page.uv) || 0,
    today_pv: Number(today.pv) || 0,
    today_uv: Number(today.uv) || 0,
    site_pv: Number(site.pv) || 0,
    site_uv: Number(site.uv) || 0,
  };
}

export async function handleRequest(request, env, options = {}) {
  const url = new URL(request.url);
  if (url.pathname !== "/api/visitor-stats") {
    return jsonResponse({ error: "not_found" }, 404);
  }
  if (request.method !== "GET" && request.method !== "POST") {
    return jsonResponse({ error: "method_not_allowed" }, 405);
  }

  const allowedHost = env.ALLOWED_HOST || "blog.panghuli.cn";
  if (!isAllowedOrigin(request, allowedHost)) {
    return jsonResponse({ error: "forbidden_origin" }, 403);
  }

  const day = shanghaiDay(options.now || new Date());
  let rawPath = url.searchParams.get("path") || "/";
  if (request.method === "POST") {
    try {
      const payload = await request.json();
      if (payload && typeof payload.path === "string") {
        rawPath = payload.path;
      }
    } catch {
      return jsonResponse({ error: "invalid_json" }, 400);
    }
  }
  const path = normalizePath(rawPath);

  if (request.method === "GET" || isLikelyBot(request.headers.get("user-agent"))) {
    return jsonResponse(await readTotals(env.DB, day, path));
  }

  const ip =
    request.headers.get("cf-connecting-ip") ||
    request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() ||
    "unknown";
  const ua = request.headers.get("user-agent") || "";
  const visitorHash = await hashVisitor(ip, ua, env.HASH_SALT || allowedHost);

  const [seenSite, seenDay, seenPage] = await env.DB.batch([
    env.DB.prepare(
      "INSERT OR IGNORE INTO seen_visitors (scope, visitor_hash, created_day) VALUES (?, ?, ?)"
    ).bind("site", visitorHash, day),
    env.DB.prepare(
      "INSERT OR IGNORE INTO seen_visitors (scope, visitor_hash, created_day) VALUES (?, ?, ?)"
    ).bind(`day:${day}`, visitorHash, day),
    env.DB.prepare(
      "INSERT OR IGNORE INTO seen_visitors (scope, visitor_hash, created_day) VALUES (?, ?, ?)"
    ).bind(`page:${path}`, visitorHash, day),
  ]);

  const siteUvInc = seenSite.meta?.changes ? 1 : 0;
  const dayUvInc = seenDay.meta?.changes ? 1 : 0;
  const pageUvInc = seenPage.meta?.changes ? 1 : 0;

  const results = await env.DB.batch([
    env.DB.prepare(
      "INSERT INTO site_totals (id, pv, uv) VALUES (1, 1, ?) ON CONFLICT(id) DO UPDATE SET pv = pv + 1, uv = uv + excluded.uv"
    ).bind(siteUvInc),
    env.DB.prepare(
      "INSERT INTO daily_totals (day, pv, uv) VALUES (?, 1, ?) ON CONFLICT(day) DO UPDATE SET pv = pv + 1, uv = uv + excluded.uv"
    ).bind(day, dayUvInc),
    env.DB.prepare(
      "INSERT INTO page_totals (path, pv, uv) VALUES (?, 1, ?) ON CONFLICT(path) DO UPDATE SET pv = pv + 1, uv = uv + excluded.uv"
    ).bind(path, pageUvInc),
    env.DB.prepare("SELECT pv, uv FROM site_totals WHERE id = 1"),
    env.DB.prepare("SELECT pv, uv FROM daily_totals WHERE day = ?").bind(day),
    env.DB.prepare("SELECT pv, uv FROM page_totals WHERE path = ?").bind(path),
  ]);

  const site = results[3].results?.[0] || { pv: 0, uv: 0 };
  const today = results[4].results?.[0] || { pv: 0, uv: 0 };
  const page = results[5].results?.[0] || { pv: 0, uv: 0 };

  return jsonResponse({
    page_pv: Number(page.pv) || 0,
    page_uv: Number(page.uv) || 0,
    today_pv: Number(today.pv) || 0,
    today_uv: Number(today.uv) || 0,
    site_pv: Number(site.pv) || 0,
    site_uv: Number(site.uv) || 0,
  });
}

export default {
  async fetch(request, env) {
    return handleRequest(request, env);
  },
};
