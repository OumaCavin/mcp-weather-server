#!/usr/bin/env python3
"""
Web interface template for the MCP Weather Server.

This module is the single source of truth for the browser interface. Both the
Flask application (web_server.py) and the static site build (build_site.py)
render the markup from here, so the two deployments can never drift apart.

Author: Cavin Otieno
License: MIT
"""

# Placeholder replaced at render time with the API origin for the target build.
# Empty string means "same origin", which is what the Flask application serves.
API_BASE_PLACEHOLDER = "__API_BASE__"

UI_HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MCP Weather Server | Model Context Protocol Tool Server</title>
<meta name="description" content="A production-grade Model Context Protocol server for AI tool discovery and execution: real weather via OpenWeatherMap, a safe calculator and a text processor. Built by Cavin Otieno.">
<meta name="author" content="Cavin Otieno">
<meta name="keywords" content="Model Context Protocol, MCP, AI tools, JSON-RPC, Flask, Vercel, OpenWeatherMap">
<meta name="mcp-api-base" content="__API_BASE__">
<link rel="canonical" href="https://github.com/OumaCavin/mcp-weather-server">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%2337e2ff'/%3E%3Cpath d='M7 11h18M7 16h18M7 21h11' stroke='%2304121c' stroke-width='2.6' stroke-linecap='round'/%3E%3C/svg%3E">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --bg: #070b16;
    --bg-soft: #0c1322;
    --surface: rgba(255,255,255,0.045);
    --surface-strong: rgba(255,255,255,0.075);
    --border: rgba(255,255,255,0.11);
    --border-strong: rgba(255,255,255,0.2);
    --text: #e8eefc;
    --muted: #96a3bf;
    --accent: #37e2ff;
    --accent-2: #7c5cff;
    --ok: #34d399;
    --warn: #fbbf24;
    --err: #fb7185;
    --radius: 16px;
    --radius-sm: 10px;
    --shadow: 0 20px 50px -20px rgba(0,0,0,0.85);
    --mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace;
    --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Ubuntu, "Helvetica Neue", Arial, sans-serif;
  }
  html[data-theme="light"] {
    --bg: #f4f6fb;
    --bg-soft: #ffffff;
    --surface: rgba(15,23,42,0.03);
    --surface-strong: rgba(15,23,42,0.06);
    --border: rgba(15,23,42,0.12);
    --border-strong: rgba(15,23,42,0.22);
    --text: #101828;
    --muted: #4a5875;
    --shadow: 0 18px 40px -24px rgba(16,24,40,0.45);
  }
  html { scroll-behavior: smooth; }
  body {
    font-family: var(--sans);
    background:
      radial-gradient(1100px 620px at 12% -12%, rgba(55,226,255,0.16), transparent 60%),
      radial-gradient(900px 560px at 92% 4%, rgba(124,92,255,0.18), transparent 62%),
      var(--bg);
    color: var(--text);
    min-height: 100vh;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
  }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  code, pre { font-family: var(--mono); }
  .wrap { max-width: 1180px; margin: 0 auto; padding: 0 20px; }

  /* ---------- Header ---------- */
  header.site {
    position: sticky; top: 0; z-index: 40;
    backdrop-filter: blur(14px);
    background: color-mix(in srgb, var(--bg) 82%, transparent);
    border-bottom: 1px solid var(--border);
  }
  .bar { display: flex; align-items: center; gap: 16px; padding: 14px 20px; max-width: 1180px; margin: 0 auto; }
  .brand { display: flex; align-items: center; gap: 11px; font-weight: 700; letter-spacing: -0.01em; }
  .brand .logo {
    width: 38px; height: 38px; border-radius: 11px; display: grid; place-items: center;
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #04121c; box-shadow: 0 8px 22px -8px rgba(55,226,255,0.75);
  }
  .brand .logo svg { width: 21px; height: 21px; }
  .brand small { display: block; font-size: 11px; font-weight: 500; color: var(--muted); letter-spacing: 0.06em; text-transform: uppercase; }
  .spacer { flex: 1; }
  .status-pill {
    display: inline-flex; align-items: center; gap: 8px; padding: 7px 14px;
    border: 1px solid var(--border); border-radius: 999px; background: var(--surface);
    font-size: 13px; font-weight: 600; color: var(--muted);
  }
  .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--muted); box-shadow: 0 0 0 0 currentColor; }
  .status-pill[data-state="ok"] { color: var(--ok); border-color: rgba(52,211,153,0.35); }
  .status-pill[data-state="ok"] .dot { background: var(--ok); animation: pulse 2s infinite; }
  .status-pill[data-state="error"] { color: var(--err); border-color: rgba(251,113,133,0.4); }
  .status-pill[data-state="error"] .dot { background: var(--err); }
  .status-pill[data-state="loading"] .dot { background: var(--warn); animation: pulse 1s infinite; }
  @keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(52,211,153,0.6); } 70% { box-shadow: 0 0 0 9px rgba(52,211,153,0); } 100% { box-shadow: 0 0 0 0 rgba(52,211,153,0); } }
  .icon-btn {
    width: 38px; height: 38px; display: grid; place-items: center; cursor: pointer;
    border-radius: 11px; border: 1px solid var(--border); background: var(--surface); color: var(--text);
    transition: background .18s, border-color .18s, transform .18s;
  }
  .icon-btn:hover { background: var(--surface-strong); border-color: var(--border-strong); transform: translateY(-1px); }
  .icon-btn svg { width: 18px; height: 18px; }

  /* ---------- Hero ---------- */
  .hero { padding: 64px 0 30px; }
  .hero-grid { display: grid; grid-template-columns: 1.35fr 0.85fr; gap: 34px; align-items: start; }
  .eyebrow {
    display: inline-flex; align-items: center; gap: 9px; padding: 6px 13px; margin-bottom: 18px;
    border-radius: 999px; border: 1px solid var(--border); background: var(--surface);
    font-size: 12px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted);
  }
  .eyebrow b { color: var(--accent); font-weight: 700; }
  h1 { font-size: clamp(2.1rem, 5vw, 3.35rem); line-height: 1.08; letter-spacing: -0.03em; font-weight: 800; }
  h1 .grad { background: linear-gradient(120deg, var(--accent), var(--accent-2)); -webkit-background-clip: text; background-clip: text; color: transparent; }
  .lede { margin-top: 16px; font-size: 1.06rem; color: var(--muted); max-width: 62ch; }
  .cta-row { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 26px; }
  .btn {
    display: inline-flex; align-items: center; gap: 9px; padding: 13px 22px; border-radius: 12px;
    border: 1px solid transparent; font-size: 15px; font-weight: 650; cursor: pointer;
    transition: transform .16s, box-shadow .16s, background .16s;
  }
  .btn svg { width: 17px; height: 17px; }
  .btn-primary { background: linear-gradient(135deg, var(--accent), #26b6e6); color: #04121c; box-shadow: 0 14px 32px -14px rgba(55,226,255,0.85); }
  .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 20px 40px -16px rgba(55,226,255,0.95); text-decoration: none; }
  .btn-ghost { background: var(--surface); border-color: var(--border); color: var(--text); }
  .btn-ghost:hover { background: var(--surface-strong); border-color: var(--border-strong); transform: translateY(-2px); text-decoration: none; }
  .btn:disabled { opacity: .55; cursor: not-allowed; transform: none !important; }

  .stats { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
  .stat { padding: 16px 18px; border: 1px solid var(--border); border-radius: var(--radius-sm); background: var(--surface); }
  .stat .k { font-size: 11px; text-transform: uppercase; letter-spacing: .09em; color: var(--muted); font-weight: 700; }
  .stat .v { font-size: 1.45rem; font-weight: 750; margin-top: 3px; letter-spacing: -0.02em; }
  .stat .v small { font-size: .72rem; font-weight: 600; color: var(--muted); margin-left: 4px; }

  /* ---------- Sections ---------- */
  section.block { padding: 42px 0; }
  .sec-head { display: flex; align-items: flex-end; gap: 14px; flex-wrap: wrap; margin-bottom: 22px; }
  .sec-head h2 { font-size: 1.6rem; letter-spacing: -0.02em; font-weight: 750; }
  .sec-head p { color: var(--muted); font-size: .95rem; }
  .card {
    border: 1px solid var(--border); border-radius: var(--radius); background: var(--surface);
    padding: 24px; box-shadow: var(--shadow);
  }

  /* ---------- Deployments ---------- */
  .deploy-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 16px; }
  .deploy {
    display: flex; flex-direction: column; gap: 10px; padding: 20px; border-radius: var(--radius-sm);
    border: 1px solid var(--border); background: var(--bg-soft); transition: border-color .18s, transform .18s;
  }
  .deploy:hover { border-color: var(--border-strong); transform: translateY(-2px); }
  .deploy .row { display: flex; align-items: center; gap: 9px; font-weight: 700; }
  .deploy .tag { font-size: 10.5px; font-weight: 800; letter-spacing: .09em; text-transform: uppercase; padding: 3px 9px; border-radius: 999px; background: var(--surface-strong); color: var(--muted); }
  .deploy .tag.live { color: var(--ok); background: rgba(52,211,153,0.13); }
  .deploy p { color: var(--muted); font-size: .9rem; }
  .deploy code { font-size: .8rem; color: var(--text); word-break: break-all; }

  /* ---------- Tools ---------- */
  .tool-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 18px; }
  .tool {
    display: flex; flex-direction: column; gap: 14px; padding: 22px; border-radius: var(--radius);
    border: 1px solid var(--border); background: var(--bg-soft); position: relative; overflow: hidden;
  }
  .tool::before { content: ""; position: absolute; inset: 0 auto 0 0; width: 3px; background: linear-gradient(180deg, var(--accent), var(--accent-2)); }
  .tool-head { display: flex; align-items: flex-start; gap: 10px; }
  .tool-head .name { font-weight: 750; font-family: var(--mono); font-size: 1.03rem; }
  .tool-head .type { font-size: 10.5px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; padding: 3px 9px; border-radius: 999px; background: rgba(124,92,255,0.16); color: #b9a7ff; margin-left: auto; }
  .tool-desc { color: var(--muted); font-size: .93rem; }
  .schema { border-top: 1px dashed var(--border); padding-top: 12px; }
  .schema .row { display: flex; gap: 10px; align-items: baseline; font-size: .87rem; padding: 4px 0; }
  .schema .row .pname { font-family: var(--mono); color: var(--accent); font-weight: 600; }
  .schema .row .ptype { font-family: var(--mono); font-size: .74rem; color: var(--muted); }
  .schema .row .req { font-size: .68rem; font-weight: 800; color: var(--err); letter-spacing: .06em; }
  .field { display: flex; flex-direction: column; gap: 6px; }
  .field label { font-size: .8rem; font-weight: 650; color: var(--muted); }
  input, select, textarea {
    width: 100%; padding: 11px 13px; font-size: .94rem; font-family: inherit;
    color: var(--text); background: rgba(2,6,18,0.55); border: 1px solid var(--border);
    border-radius: var(--radius-sm); transition: border-color .16s, box-shadow .16s;
  }
  html[data-theme="light"] input, html[data-theme="light"] select, html[data-theme="light"] textarea { background: #fff; }
  textarea { font-family: var(--mono); font-size: .86rem; resize: vertical; min-height: 132px; }
  input:focus, select:focus, textarea:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 3px rgba(55,226,255,0.18); }
  .run-row { display: flex; align-items: center; gap: 10px; }
  .run-row .hint { font-size: .74rem; color: var(--muted); }

  /* ---------- Output ---------- */
  .out { border: 1px solid var(--border); border-radius: var(--radius); background: var(--bg-soft); overflow: hidden; }
  .out-head { display: flex; align-items: center; gap: 12px; padding: 12px 16px; border-bottom: 1px solid var(--border); background: var(--surface); flex-wrap: wrap; }
  .out-head .title { font-weight: 700; font-size: .92rem; }
  .meta-chip { font-family: var(--mono); font-size: .74rem; padding: 3px 9px; border-radius: 999px; background: var(--surface-strong); color: var(--muted); }
  .meta-chip.ok { color: var(--ok); } .meta-chip.err { color: var(--err); }
  pre.out-body {
    margin: 0; padding: 18px; overflow: auto; max-height: 460px;
    font-size: .84rem; line-height: 1.62; color: #cfe3f5; white-space: pre-wrap; word-break: break-word;
  }
  .k { color: #7dd3fc; } .s { color: #86efac; } .n { color: #fdba74; } .b { color: #c4b5fd; }

  .banner {
    display: none; gap: 12px; align-items: flex-start; padding: 14px 16px; margin-bottom: 18px;
    border-radius: var(--radius-sm); border: 1px solid rgba(251,191,36,0.35); background: rgba(251,191,36,0.09); font-size: .9rem;
  }
  .banner.show { display: flex; }
  .banner b { color: var(--warn); }

  /* ---------- Toast ---------- */
  #toasts { position: fixed; right: 18px; bottom: 18px; z-index: 90; display: flex; flex-direction: column; gap: 10px; max-width: min(420px, calc(100vw - 36px)); }
  .toast {
    padding: 13px 16px; border-radius: var(--radius-sm); border: 1px solid var(--border);
    background: var(--bg-soft); box-shadow: var(--shadow); font-size: .89rem;
    animation: slide-in .22s ease-out; border-left: 3px solid var(--accent);
  }
  .toast.err { border-left-color: var(--err); } .toast.ok { border-left-color: var(--ok); }
  @keyframes slide-in { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }

  /* ---------- Footer ---------- */
  footer.site { border-top: 1px solid var(--border); margin-top: 54px; padding: 30px 0 40px; color: var(--muted); font-size: .89rem; }
  .foot { display: flex; gap: 16px; flex-wrap: wrap; align-items: center; justify-content: space-between; }
  .foot .links { display: flex; gap: 16px; flex-wrap: wrap; }

  .skeleton { height: 118px; border-radius: var(--radius); border: 1px solid var(--border); background: linear-gradient(100deg, var(--surface) 30%, var(--surface-strong) 50%, var(--surface) 70%); background-size: 220% 100%; animation: shimmer 1.4s infinite; }
  @keyframes shimmer { from { background-position: 180% 0; } to { background-position: -40% 0; } }

  @media (max-width: 860px) {
    .hero-grid { grid-template-columns: 1fr; }
    .stats { grid-template-columns: repeat(2, 1fr); }
    .hero { padding-top: 40px; }
  }
  @media (max-width: 520px) {
    .wrap { padding: 0 14px; }
    .brand small { display: none; }
    .stats { grid-template-columns: 1fr 1fr; }
    .card { padding: 18px; }
  }
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>
</head>
<body>
<header class="site">
  <div class="bar">
    <div class="brand">
      <span class="logo" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M4 7h16M4 12h16M4 17h10"/><circle cx="18" cy="17" r="3"/>
        </svg>
      </span>
      <span>MCP Weather Server<small>Model Context Protocol</small></span>
    </div>
    <div class="spacer"></div>
    <span class="status-pill" id="status-pill" data-state="loading" role="status" aria-live="polite">
      <span class="dot"></span><span id="status-text">Connecting</span>
    </span>
    <button class="icon-btn" id="theme-toggle" title="Toggle colour theme" aria-label="Toggle colour theme">
      <svg id="theme-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
      </svg>
    </button>
    <a class="icon-btn" href="https://github.com/OumaCavin/mcp-weather-server" target="_blank" rel="noopener" title="Source on GitHub" aria-label="Source on GitHub">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"/>
      </svg>
    </a>
  </div>
</header>

<main class="wrap">
  <section class="hero">
    <div class="hero-grid">
      <div>
        <span class="eyebrow"><b>MCP</b> JSON-RPC 2.0 tool server</span>
        <h1>Discover and execute <span class="grad">AI tools</span> over a standard protocol.</h1>
        <p class="lede">
          A production-grade Model Context Protocol server exposing three tools &mdash; live weather from
          OpenWeatherMap, a sandboxed calculator and a text transformer &mdash; behind a clean REST gateway.
          Run it locally, deploy it to serverless, or call it from any MCP client.
        </p>
        <div class="cta-row">
          <a class="btn btn-primary" href="#tools">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M13 2 3 14h8l-1 8 10-12h-8l1-8z"/></svg>
            Explore the tools
          </a>
          <a class="btn btn-ghost" href="#console">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m16 18 6-6-6-6M8 6l-6 6 6 6"/></svg>
            Open API console
          </a>
          <a class="btn btn-ghost" href="https://github.com/OumaCavin/mcp-weather-server#readme" target="_blank" rel="noopener">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
            Documentation
          </a>
        </div>
      </div>
      <div class="stats" id="stats">
        <div class="stat"><div class="k">Tools registered</div><div class="v" id="stat-tools">&mdash;</div></div>
        <div class="stat"><div class="k">API latency</div><div class="v" id="stat-latency">&mdash;<small>ms</small></div></div>
        <div class="stat"><div class="k">Protocol</div><div class="v" id="stat-protocol">&mdash;</div></div>
        <div class="stat"><div class="k">Weather mode</div><div class="v" id="stat-mode">&mdash;</div></div>
      </div>
    </div>
  </section>

  <section class="block" id="deployments">
    <div class="sec-head">
      <h2>Live deployments</h2>
      <p>Every surface below runs the same MCP core.</p>
    </div>
    <div class="deploy-grid">
      <a class="deploy" href="https://mcp-weather-server.vercel.app/" target="_blank" rel="noopener">
        <div class="row"><span class="tag live">Production</span> Vercel</div>
        <p>Serverless Python function with a live REST API and the full web console.</p>
        <code>mcp-weather-server.vercel.app</code>
      </a>
      <a class="deploy" href="https://mcp-weather-server.space.mcode.io/" target="_blank" rel="noopener">
        <div class="row"><span class="tag live">Edge</span> Static CDN</div>
        <p>Static build of the same interface, served from a global CDN against the production API.</p>
        <code>mcp-weather-server.space.mcode.io</code>
      </a>
      <div class="deploy">
        <div class="row"><span class="tag">Local</span> Flask dev server</div>
        <p>Run the identical stack on your machine with <code>python web_server.py</code>.</p>
        <code>http://localhost:5000</code>
      </div>
    </div>
  </section>

  <section class="block" id="tools">
    <div class="sec-head">
      <h2>Tool catalogue</h2>
      <p>Loaded live from the server via <code>GET /api/discover</code>.</p>
    </div>
    <div class="banner" id="demo-banner">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:20px;flex:none;margin-top:2px"><circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/></svg>
      <span><b>Demo weather mode.</b> The server has no <code>WEATHER_API_KEY</code> configured, so weather results are simulated. Set the variable to fetch live data from OpenWeatherMap.</span>
    </div>
    <div class="tool-grid" id="tool-grid">
      <div class="skeleton"></div><div class="skeleton"></div><div class="skeleton"></div>
    </div>
  </section>

  <section class="block" id="console">
    <div class="sec-head">
      <h2>Response inspector</h2>
      <p>Every call made in this page is shown here with timing and status.</p>
    </div>
    <div class="out">
      <div class="out-head">
        <span class="title">Server response</span>
        <span class="meta-chip" id="out-status">idle</span>
        <span class="meta-chip" id="out-time">0 ms</span>
        <span class="meta-chip" id="out-id">no request id</span>
        <div class="spacer"></div>
        <button class="btn btn-ghost" id="copy-out" style="padding:7px 13px;font-size:.8rem">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
          Copy JSON
        </button>
      </div>
      <pre class="out-body" id="out-body"><span style="color:#7f8ea8">Run a tool above to inspect the JSON-RPC envelope returned by the server.</span></pre>
    </div>
  </section>

  <section class="block" id="raw">
    <div class="sec-head">
      <h2>Raw request console</h2>
      <p>Send a handcrafted MCP payload straight to <code>POST /api/execute</code>.</p>
    </div>
    <div class="card">
      <div class="field">
        <label for="raw-body">Request payload (JSON)</label>
        <textarea id="raw-body" spellcheck="false">{
  "tool": "calculate",
  "arguments": { "expression": "(128 * 4) + 96" }
}</textarea>
      </div>
      <div class="run-row" style="margin-top:14px">
        <button class="btn btn-primary" id="raw-send">Send request</button>
        <span class="hint">Shortcut: press Ctrl + Enter inside the editor</span>
      </div>
    </div>
  </section>
</main>

<footer class="site">
  <div class="wrap foot">
    <span>Built by <a href="https://github.com/OumaCavin" target="_blank" rel="noopener">Cavin Otieno</a> &middot; MIT licensed &middot; <span id="year"></span></span>
    <span class="links">
      <a href="https://github.com/OumaCavin/mcp-weather-server" target="_blank" rel="noopener">GitHub</a>
      <a href="https://mcp-weather-server.vercel.app/api/health" target="_blank" rel="noopener">Health API</a>
      <a href="https://mcp-weather-server.vercel.app/api/openapi.json" target="_blank" rel="noopener">OpenAPI</a>
      <a href="#tools">Tools</a>
    </span>
  </div>
</footer>

<div id="toasts" aria-live="polite" aria-atomic="false"></div>

<script>
(function () {
  "use strict";

  var META = document.querySelector('meta[name="mcp-api-base"]');
  var override = new URLSearchParams(window.location.search).get("api");
  var API_BASE = ((override || (META ? META.content : "") || "").replace(/\/+$/, ""));
  var STATE = { tools: [], lastResponse: null };

  var $ = function (id) { return document.getElementById(id); };
  var statusPill = $("status-pill");
  var statusText = $("status-text");
  var outBody = $("out-body");
  var outStatus = $("out-status");
  var outTime = $("out-time");
  var outId = $("out-id");

  /* ---------------- utilities ---------------- */
  function toast(message, kind) {
    var box = document.createElement("div");
    box.className = "toast " + (kind || "");
    box.textContent = message;
    $("toasts").appendChild(box);
    window.setTimeout(function () {
      box.style.opacity = "0";
      box.style.transform = "translateY(8px)";
      window.setTimeout(function () { box.remove(); }, 250);
    }, 4200);
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function highlight(value) {
    var json = escapeHtml(JSON.stringify(value, null, 2));
    return json.replace(
      /("(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d*)?(?:[eE][+-]?\d+)?)/g,
      function (match) {
        var cls = "n";
        if (/^"/.test(match)) { cls = /:$/.test(match) ? "k" : "s"; }
        else if (/true|false|null/.test(match)) { cls = "b"; }
        return '<span class="' + cls + '">' + match + "</span>";
      }
    );
  }

  function setStatus(state, label) {
    statusPill.setAttribute("data-state", state);
    statusText.textContent = label;
  }

  function showResult(payload, meta) {
    STATE.lastResponse = payload;
    outBody.innerHTML = highlight(payload);
    outStatus.textContent = meta.status;
    outStatus.className = "meta-chip " + (meta.ok ? "ok" : "err");
    outTime.textContent = meta.ms + " ms";
    outId.textContent = meta.id || "no request id";
  }

  function request(path, options) {
    var started = performance.now();
    var opts = options || {};
    opts.headers = Object.assign({ "Accept": "application/json" }, opts.headers || {});
    if (opts.body) { opts.headers["Content-Type"] = "application/json"; }
    return fetch(API_BASE + path, opts).then(function (response) {
      var ms = Math.round(performance.now() - started);
      var id = response.headers.get("X-Request-Id") || "";
      return response.text().then(function (text) {
        var body;
        try { body = text ? JSON.parse(text) : null; }
        catch (err) { body = { raw: text }; }
        if (!response.ok) {
          var message = (body && (body.message || body.error)) || ("Request failed with status " + response.status);
          var failure = new Error(message);
          failure.status = response.status;
          failure.payload = body;
          failure.meta = { ok: false, status: response.status + " " + response.statusText, ms: ms, id: id };
          throw failure;
        }
        return { body: body, meta: { ok: true, status: "200 OK", ms: ms, id: id } };
      });
    }, function (networkError) {
      var failure = new Error("Network error: " + networkError.message);
      failure.meta = { ok: false, status: "network error", ms: Math.round(performance.now() - started), id: "" };
      throw failure;
    });
  }

  /* ---------------- health ---------------- */
  function checkHealth() {
    setStatus("loading", "Checking");
    return request("/api/health").then(function (res) {
      var body = res.body || {};
      var tools = body.tools_available || 0;
      $("stat-tools").textContent = tools;
      $("stat-latency").innerHTML = res.meta.ms + "<small>ms</small>";
      $("stat-protocol").textContent = body.mcp_version || "1.0";
      $("stat-mode").textContent = body.weather_mode || "unknown";
      $("demo-banner").classList.toggle("show", body.weather_mode === "demo");
      setStatus("ok", "Operational");
      return body;
    }).catch(function (err) {
      setStatus("error", "Unreachable");
      $("stat-tools").textContent = "-";
      toast("Health check failed: " + err.message, "err");
      throw err;
    });
  }

  /* ---------------- tools ---------------- */
  function schemaRows(schema) {
    var props = (schema && schema.properties) || {};
    var required = (schema && schema.required) || [];
    var names = Object.keys(props);
    if (!names.length) { return "<p class=\"tool-desc\">No parameters.</p>"; }
    return names.map(function (name) {
      var prop = props[name] || {};
      var type = prop.type || "string";
      var extra = prop.enum ? " &middot; one of " + prop.enum.join(", ") : (prop.default !== undefined ? " &middot; default " + escapeHtml(prop.default) : "");
      var req = required.indexOf(name) > -1 ? '<span class="req">REQUIRED</span>' : '<span class="ptype">optional</span>';
      return '<div class="row"><span class="pname">' + escapeHtml(name) + '</span><span class="ptype">' + escapeHtml(type) + extra + "</span>" + req + "</div>";
    }).join("");
  }

  function fieldHtml(tool, name, prop) {
    var required = ((tool.inputSchema && tool.inputSchema.required) || []).indexOf(name) > -1;
    var id = "f_" + tool.name + "_" + name;
    var label = escapeHtml(name) + (required ? " *" : "");
    var described = (prop.description || "");
    if (prop.enum && prop.enum.length) {
      var opts = prop.enum.map(function (v) {
        return '<option value="' + escapeHtml(v) + '"' + (prop.default === v ? " selected" : "") + ">" + escapeHtml(v) + "</option>";
      }).join("");
      return '<div class="field"><label for="' + id + '">' + label + '</label><select id="' + id + '" data-tool="' + escapeHtml(tool.name) + '" data-param="' + escapeHtml(name) + '" data-kind="enum">' + opts + "</select></div>";
    }
    return '<div class="field"><label for="' + id + '">' + label + '</label><input id="' + id + '" type="text" value="' + escapeHtml(prop.default !== undefined ? prop.default : "") + '" placeholder="' + escapeHtml(described) + '" data-tool="' + escapeHtml(tool.name) + '" data-param="' + escapeHtml(name) + '" data-kind="text"></div>';
  }

  function toolCard(tool) {
    var schema = tool.inputSchema || {};
    var props = schema.properties || {};
    var fields = Object.keys(props).map(function (name) { return fieldHtml(tool, name, props[name] || {}); }).join("");
    var type = (tool.toolType || "tool").replace(/_/g, " ");
    return '<article class="tool" data-tool-name="' + escapeHtml(tool.name) + '">' +
      '<div class="tool-head"><span class="name">' + escapeHtml(tool.name) + '</span><span class="type">' + escapeHtml(type) + "</span></div>" +
      '<p class="tool-desc">' + escapeHtml(tool.description || "") + "</p>" +
      '<div class="schema">' + schemaRows(schema) + "</div>" +
      '<div class="run-fields">' + (fields || "") + "</div>" +
      '<div class="run-row"><button class="btn btn-primary run" data-tool="' + escapeHtml(tool.name) + '">Run tool</button>' +
      '<span class="hint">Ctrl + Enter to run</span></div>' +
      "</article>";
  }

  function loadTools() {
    return request("/api/discover").then(function (res) {
      var payload = res.body || {};
      var tools = (payload.data && payload.data.tools) || payload.tools || [];
      STATE.tools = tools;
      $("tool-grid").innerHTML = tools.map(toolCard).join("");
      showResult(payload, res.meta);
      return tools;
    }).catch(function (err) {
      $("tool-grid").innerHTML = '<div class="card"><b>Could not load the tool catalogue.</b><p class="tool-desc">' + escapeHtml(err.message) + "</p></div>";
      showResult(err.payload || { error: err.message }, err.meta || { ok: false, status: "error", ms: 0, id: "" });
      throw err;
    });
  }

  function collectArguments(toolName) {
    var args = {};
    var nodes = document.querySelectorAll('[data-tool="' + CSS.escape(toolName) + '"]');
    Array.prototype.forEach.call(nodes, function (node) {
      var value = node.value;
      if (value !== "" && value !== null && value !== undefined) { args[node.getAttribute("data-param")] = value; }
    });
    return args;
  }

  function runTool(toolName, button) {
    var payload = { tool: toolName, arguments: collectArguments(toolName) };
    if (button) { button.disabled = true; button.textContent = "Running..."; }
    return request("/api/execute", { method: "POST", body: JSON.stringify(payload) })
      .then(function (res) {
        showResult(res.body, res.meta);
        var payload = res.body || {};
        var failed = payload.data && payload.data.success === false;
        if (failed) {
          toast("Tool reported an error: " + ((payload.data.error) || "unknown error"), "err");
        } else {
          toast("Executed " + toolName + " in " + res.meta.ms + " ms", "ok");
        }
        return res.body;
      })
      .catch(function (err) {
        showResult(err.payload || { error: err.message }, err.meta || { ok: false, status: "error", ms: 0, id: "" });
        toast("Execution failed: " + err.message, "err");
        throw err;
      })
      .finally(function () {
        if (button) { button.disabled = false; button.textContent = "Run tool"; }
      });
  }

  function sendRaw() {
    var raw = $("raw-body").value.trim();
    var parsed;
    try { parsed = JSON.parse(raw); }
    catch (err) { toast("Invalid JSON: " + err.message, "err"); return; }
    request("/api/execute", { method: "POST", body: JSON.stringify(parsed) })
      .then(function (res) { showResult(res.body, res.meta); toast("Request accepted", "ok"); })
      .catch(function (err) {
        showResult(err.payload || { error: err.message }, err.meta || { ok: false, status: "error", ms: 0, id: "" });
        toast("Request failed: " + err.message, "err");
      });
  }

  /* ---------------- wiring ---------------- */
  document.addEventListener("click", function (event) {
    var target = event.target;
    if (target && target.classList && target.classList.contains("run")) {
      runTool(target.getAttribute("data-tool"), target);
    }
  });

  $("raw-send").addEventListener("click", sendRaw);
  $("raw-body").addEventListener("keydown", function (event) {
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") { sendRaw(); }
  });

  document.addEventListener("keydown", function (event) {
    if (!(event.ctrlKey || event.metaKey) || event.key !== "Enter") { return; }
    var active = document.activeElement;
    if (active && active.getAttribute && active.getAttribute("data-tool")) {
      event.preventDefault();
      runTool(active.getAttribute("data-tool"), null);
    }
  });

  $("copy-out").addEventListener("click", function () {
    if (!STATE.lastResponse) { toast("Nothing to copy yet", "err"); return; }
    var text = JSON.stringify(STATE.lastResponse, null, 2);
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { toast("Response copied to clipboard", "ok"); },
        function () { toast("Clipboard permission denied", "err"); });
    } else {
      toast("Clipboard unavailable in this browser", "err");
    }
  });

  var themeToggle = $("theme-toggle");
  var stored = null;
  try { stored = window.localStorage.getItem("mcp-theme"); } catch (err) { stored = null; }
  if (stored === "light") { document.documentElement.setAttribute("data-theme", "light"); }
  themeToggle.addEventListener("click", function () {
    var next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    try { window.localStorage.setItem("mcp-theme", next); } catch (err) { /* storage unavailable */ }
    toast("Switched to " + next + " theme");
  });

  $("year").textContent = new Date().getFullYear();

  checkHealth().catch(function () { /* surfaced in the status pill */ });
  loadTools().catch(function () { /* surfaced in the tool grid */ });
  window.setInterval(function () { checkHealth().catch(function () {}); }, 30000);
})();
</script>
</body>
</html>
"""
