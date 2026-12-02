"""All custom CSS + HTML snippets for the DeliverIQ app."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

:root{
  --bg:#0B0D17; --panel:rgba(255,255,255,.035); --line:rgba(255,255,255,.08);
  --text:#EDEFF7; --muted:#9AA0B8; --accent:#FF6B3D; --accent2:#FFB547; --cool:#5B8CFF; --mint:#2ED3A0;
}
html, body, [class*="css"], .stMarkdown, .stText, p, label, span, div { font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif; }
h1,h2,h3,h4,.display{ font-family:'Space Grotesk',system-ui,'Segoe UI',sans-serif !important; letter-spacing:-.02em; }

.stApp{
  background:
    radial-gradient(900px 500px at 8% -10%, rgba(255,107,61,.14), transparent 60%),
    radial-gradient(800px 500px at 100% 0%, rgba(91,140,255,.12), transparent 60%),
    var(--bg);
}
#MainMenu, footer, header [data-testid="stToolbar"]{ visibility:hidden; }
header[data-testid="stHeader"]{ background:transparent; }
.block-container{ padding-top:1.6rem; max-width:1280px; }

/* ---------- Tabs as pill nav ---------- */
.stTabs [data-baseweb="tab-list"], .stTabs [role="tablist"]{
  gap:.35rem; background:var(--panel); border:1px solid var(--line);
  padding:.4rem; border-radius:16px; backdrop-filter:blur(12px);
  position:sticky; top:.5rem; z-index:50;
}
.stTabs [data-baseweb="tab"], .stTabs [role="tab"]{
  height:42px; padding:0 1.1rem; border-radius:11px; color:var(--muted);
  font-weight:600; transition:all .25s ease; background:transparent;
}
.stTabs [role="tab"]:hover{ color:var(--text); background:rgba(255,255,255,.05); }
.stTabs [role="tab"] p{ font-weight:600; font-size:.95rem; }
.stTabs [role="tab"]{ display:flex; align-items:center; border:0 !important; }
.stTabs [role="tablist"] > div:not([role="tab"]){ display:none !important; }
.stTabs [aria-selected="true"]{
  color:#fff !important;
  background:linear-gradient(135deg,var(--accent),#FF3D6E) !important;
  box-shadow:0 8px 24px -8px rgba(255,107,61,.7);
}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{ display:none; }
.stTabs [data-baseweb="tab-panel"], .stTabs [role="tabpanel"]{ animation:fadeUp .55s cubic-bezier(.2,.7,.2,1); padding-top:1.2rem; }

/* ---------- Hero ---------- */
.hero{
  position:relative; overflow:hidden; border-radius:28px; padding:2.6rem 2.6rem 2.2rem;
  border:1px solid var(--line);
  background:linear-gradient(120deg,#171A2E 0%,#1B1430 45%,#2A1622 100%);
  background-size:200% 200%; animation:gradientShift 14s ease infinite;
  display:grid; grid-template-columns:1.15fr 1fr; gap:1.5rem; align-items:center;
}
.hero::before{
  content:""; position:absolute; inset:-40%;
  background:conic-gradient(from 0deg, transparent, rgba(255,107,61,.18), transparent 30%);
  animation:spin 18s linear infinite;
}
.hero > *{ position:relative; z-index:1; }
.badge{
  display:inline-flex; align-items:center; gap:.5rem; font-size:.78rem; font-weight:600;
  color:var(--accent2); background:rgba(255,181,71,.1); border:1px solid rgba(255,181,71,.25);
  padding:.35rem .8rem; border-radius:999px; letter-spacing:.04em; text-transform:uppercase;
}
.dot{ width:8px; height:8px; border-radius:50%; background:var(--mint); box-shadow:0 0 0 0 rgba(46,211,160,.7); animation:pulse 1.8s infinite; }
.hero h1{ font-size:3.3rem; line-height:1.02; margin:.9rem 0 .7rem; color:#fff; }
.grad{ background:linear-gradient(90deg,var(--accent),var(--accent2),#FF3D6E,var(--accent)); background-size:300% 100%;
  -webkit-background-clip:text; background-clip:text; color:transparent; animation:shine 6s linear infinite; }
.hero p.lead{ color:#C3C7DA; font-size:1.06rem; line-height:1.6; max-width:540px; }
.chips{ display:flex; flex-wrap:wrap; gap:.5rem; margin-top:1.2rem; }
.chip{ font-size:.8rem; color:var(--text); padding:.4rem .75rem; border-radius:10px; background:rgba(255,255,255,.06); border:1px solid var(--line); }
.route-svg{ width:100%; height:auto; filter:drop-shadow(0 20px 40px rgba(0,0,0,.45)); }
.route-path{ stroke-dasharray:8 10; animation:dash 1.2s linear infinite; }

/* ---------- Cards ---------- */
.glass{
  background:var(--panel); border:1px solid var(--line); border-radius:20px; padding:1.25rem 1.35rem;
  backdrop-filter:blur(14px); transition:transform .3s ease, border-color .3s ease, box-shadow .3s ease;
  animation:fadeUp .6s both;
}
.glass:hover{ transform:translateY(-4px); border-color:rgba(255,107,61,.35); box-shadow:0 18px 40px -20px rgba(255,107,61,.45); }
.section-title{ display:flex; align-items:center; gap:.6rem; margin:1.6rem 0 .3rem; }
.section-title h3{ margin:0; font-size:1.35rem; color:#fff; }
.section-title .bar{ width:6px; height:22px; border-radius:4px; background:linear-gradient(var(--accent),var(--accent2)); }
.section-sub{ color:var(--muted); font-size:.93rem; margin:0 0 .8rem 1.1rem; }
.insight{
  border-left:3px solid var(--accent); background:linear-gradient(90deg,rgba(255,107,61,.10),transparent);
  padding:.8rem 1rem; border-radius:0 14px 14px 0; color:#D9DCEA; font-size:.93rem; margin:.4rem 0 .6rem;
  animation:fadeUp .7s both;
}
.insight b{ color:#fff; }

/* ---------- ETA result ---------- */
.eta-card{
  border-radius:24px; padding:1.6rem; text-align:center; position:relative; overflow:hidden;
  background:linear-gradient(145deg,#20152A,#141A2E); border:1px solid rgba(255,107,61,.35);
  animation:popIn .6s cubic-bezier(.2,1.4,.4,1) both;
}
.eta-card::after{ content:""; position:absolute; inset:0; border-radius:24px;
  box-shadow:inset 0 0 0 2px rgba(255,107,61,.0); animation:ring 2.4s ease-out infinite; }
.eta-label{ color:var(--muted); font-size:.82rem; text-transform:uppercase; letter-spacing:.12em; font-weight:600; }
.eta-value{ font-family:'Space Grotesk',system-ui,sans-serif; font-size:4.4rem; font-weight:700; color:#fff; line-height:1; margin:.4rem 0; }
.eta-value span{ font-size:1.4rem; color:var(--muted); font-weight:500; }
.eta-range{ color:#C3C7DA; font-size:.95rem; }
.pill{ display:inline-block; margin-top:.8rem; padding:.35rem .9rem; border-radius:999px; font-size:.82rem; font-weight:600; }

/* ---------- Pipeline steps ---------- */
.steps{ display:grid; grid-template-columns:repeat(5,1fr); gap:.8rem; }
.step{ position:relative; text-align:center; padding:1.2rem .8rem; }
.step .ico{ font-size:1.8rem; width:58px; height:58px; display:grid; place-items:center; margin:0 auto .6rem;
  border-radius:16px; background:linear-gradient(135deg,rgba(255,107,61,.2),rgba(91,140,255,.15)); border:1px solid var(--line); animation:float 4s ease-in-out infinite; }
.step:nth-child(2) .ico{ animation-delay:.4s } .step:nth-child(3) .ico{ animation-delay:.8s }
.step:nth-child(4) .ico{ animation-delay:1.2s } .step:nth-child(5) .ico{ animation-delay:1.6s }
.step h4{ margin:.2rem 0; font-size:1rem; color:#fff; }
.step p{ color:var(--muted); font-size:.82rem; margin:0; }

/* ---------- Widgets ---------- */
div[data-testid="stForm"]{ background:var(--panel); border:1px solid var(--line); border-radius:20px; padding:1.2rem; }
.stButton>button, .stFormSubmitButton>button{
  width:100%; height:3rem; border:0; border-radius:14px; font-weight:700; font-size:1rem; color:#fff;
  background:linear-gradient(135deg,var(--accent),#FF3D6E); box-shadow:0 10px 30px -10px rgba(255,107,61,.8);
  transition:transform .2s ease, box-shadow .2s ease;
}
.stButton>button:hover, .stFormSubmitButton>button:hover{ transform:translateY(-2px) scale(1.01); box-shadow:0 16px 36px -10px rgba(255,107,61,.95); color:#fff; }
[data-testid="stPlotlyChart"]{ background:var(--panel); border:1px solid var(--line); border-radius:20px; padding:.4rem; animation:fadeUp .7s both; }
[data-testid="stDataFrame"]{ border-radius:16px; overflow:hidden; }
section[data-testid="stSidebar"]{ background:#0F1120; border-right:1px solid var(--line); }
.footer{ text-align:center; color:var(--muted); font-size:.85rem; padding:2.5rem 0 1rem; }
.footer a{ color:var(--accent2); text-decoration:none; }

/* ---------- Keyframes ---------- */
@keyframes fadeUp{ from{opacity:0; transform:translateY(18px)} to{opacity:1; transform:none} }
@keyframes popIn{ from{opacity:0; transform:scale(.85)} to{opacity:1; transform:scale(1)} }
@keyframes gradientShift{ 0%,100%{background-position:0% 50%} 50%{background-position:100% 50%} }
@keyframes spin{ to{ transform:rotate(360deg) } }
@keyframes shine{ to{ background-position:300% 0 } }
@keyframes pulse{ 0%{box-shadow:0 0 0 0 rgba(46,211,160,.7)} 70%{box-shadow:0 0 0 10px rgba(46,211,160,0)} 100%{box-shadow:0 0 0 0 rgba(46,211,160,0)} }
@keyframes dash{ to{ stroke-dashoffset:-36 } }
@keyframes float{ 0%,100%{transform:translateY(0)} 50%{transform:translateY(-7px)} }
@keyframes ring{ 0%{box-shadow:inset 0 0 0 2px rgba(255,107,61,.55)} 100%{box-shadow:inset 0 0 0 14px rgba(255,107,61,0)} }

@media (max-width: 900px){
  .hero{ grid-template-columns:1fr; padding:1.8rem; }
  .hero h1{ font-size:2.4rem; }
  .steps{ grid-template-columns:1fr 1fr; }
}
</style>
"""

HERO_SVG = """
<svg class="route-svg" viewBox="0 0 420 300" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="g1" x1="0" x2="1"><stop offset="0" stop-color="#FF6B3D"/><stop offset="1" stop-color="#FFB547"/></linearGradient>
    <radialGradient id="glow"><stop offset="0" stop-color="#FF6B3D" stop-opacity=".55"/><stop offset="1" stop-color="#FF6B3D" stop-opacity="0"/></radialGradient>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="rgba(255,255,255,.05)"/></pattern>
  </defs>
  <rect x="0" y="0" width="420" height="300" rx="24" fill="#12152A"/>
  <rect x="0" y="0" width="420" height="300" rx="24" fill="url(#grid)"/>
  <g fill="rgba(255,255,255,.06)">
    <rect x="40" y="40" width="70" height="46" rx="8"/><rect x="140" y="30" width="54" height="70" rx="8"/>
    <rect x="300" y="50" width="80" height="40" rx="8"/><rect x="60" y="200" width="60" height="60" rx="8"/>
    <rect x="230" y="190" width="70" height="50" rx="8"/><rect x="330" y="200" width="56" height="64" rx="8"/>
  </g>
  <path id="route" d="M70 150 C 130 70, 190 230, 250 140 S 340 90, 360 160" fill="none" stroke="rgba(255,255,255,.12)" stroke-width="10" stroke-linecap="round"/>
  <path class="route-path" d="M70 150 C 130 70, 190 230, 250 140 S 340 90, 360 160" fill="none" stroke="url(#g1)" stroke-width="3.5" stroke-linecap="round"/>
  <circle cx="70" cy="150" r="22" fill="url(#glow)"/>
  <circle cx="70" cy="150" r="9" fill="#FF6B3D"/><text x="52" y="128" font-size="20">🍔</text>
  <circle cx="360" cy="160" r="26" fill="url(#glow)"><animate attributeName="r" values="18;30;18" dur="2s" repeatCount="indefinite"/></circle>
  <circle cx="360" cy="160" r="9" fill="#2ED3A0"/><text x="347" y="140" font-size="20">🏠</text>
  <g>
    <circle r="17" fill="#fff" opacity=".95"/>
    <text x="-11" y="7" font-size="20">🛵</text>
    <animateMotion dur="5s" repeatCount="indefinite" rotate="0" keyPoints="0;1" keyTimes="0;1" calcMode="spline" keySplines=".45 0 .55 1">
      <mpath href="#route"/>
    </animateMotion>
  </g>
  <g transform="translate(250 245)">
    <rect x="-70" y="-20" width="140" height="40" rx="12" fill="rgba(0,0,0,.45)" stroke="rgba(255,255,255,.12)"/>
    <text x="0" y="6" text-anchor="middle" fill="#fff" font-family="Space Grotesk, sans-serif" font-size="15" font-weight="600">ETA · 24 min ⚡</text>
  </g>
</svg>
"""


def kpi_html(items):
    """Animated count-up KPI cards rendered inside a components.html iframe."""
    cards = "".join(
        f"""<div class="k" style="animation-delay:{i*0.1:.1f}s">
              <div class="ic">{it['icon']}</div>
              <div class="v"><span class="num" data-to="{it['value']}" data-dec="{it.get('dec',0)}">0</span><small>{it.get('suffix','')}</small></div>
              <div class="l">{it['label']}</div>
              <div class="d">{it.get('delta','')}</div>
            </div>"""
        for i, it in enumerate(items)
    )
    return f"""
<html><head>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
body{{margin:0;background:transparent;font-family:Inter,system-ui,-apple-system,'Segoe UI',sans-serif;color:#EDEFF7}}
.row{{display:grid;grid-template-columns:repeat({len(items)},1fr);gap:14px;padding:4px}}
.k{{position:relative;overflow:hidden;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.08);
   border-radius:20px;padding:18px 18px 16px;opacity:0;transform:translateY(16px);animation:up .7s cubic-bezier(.2,.7,.2,1) forwards;
   transition:transform .3s, border-color .3s}}
.k:hover{{transform:translateY(-4px);border-color:rgba(255,107,61,.4)}}
.k::before{{content:"";position:absolute;top:-60%;right:-30%;width:140px;height:140px;border-radius:50%;
   background:radial-gradient(rgba(255,107,61,.22),transparent 70%)}}
.ic{{font-size:22px;width:42px;height:42px;display:grid;place-items:center;border-radius:12px;background:rgba(255,255,255,.06);margin-bottom:10px}}
.v{{font-family:'Space Grotesk',system-ui,'Segoe UI',sans-serif;font-size:32px;font-weight:700;color:#fff;line-height:1}}
.v small{{font-size:15px;color:#9AA0B8;margin-left:4px;font-weight:600}}
.l{{color:#9AA0B8;font-size:13px;margin-top:6px;font-weight:500}}
.d{{font-size:12px;color:#2ED3A0;margin-top:6px;font-weight:600}}
@keyframes up{{to{{opacity:1;transform:none}}}}
@media(max-width:700px){{.row{{grid-template-columns:1fr 1fr}}}}
</style></head><body>
<div class="row">{cards}</div>
<script>
const ease=t=>1-Math.pow(1-t,4);
document.querySelectorAll('.num').forEach((el,i)=>{{
  const to=parseFloat(el.dataset.to),dec=parseInt(el.dataset.dec),dur=1600,start=performance.now()+i*100;
  function tick(now){{const p=Math.min(Math.max((now-start)/dur,0),1);
    el.textContent=(to*ease(p)).toLocaleString('en-IN',{{minimumFractionDigits:dec,maximumFractionDigits:dec}});
    if(p<1)requestAnimationFrame(tick);}}
  requestAnimationFrame(tick);
}});
</script></body></html>"""
