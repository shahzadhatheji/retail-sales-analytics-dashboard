import json

with open("/home/claude/project/data/agg_for_dashboard.json") as f:
    data_json_str = f.read()

with open("/home/claude/project/data/insights.json") as f:
    insights = json.load(f)

kpis = insights["kpis"]

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>MetroMart Retail Sales Analytics Dashboard</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root{
    --bg: #0B0F17;
    --panel: #121826;
    --panel-border: #22293A;
    --text-hi: #EAF0FA;
    --text-lo: #8B94A7;
    --teal: #17E3C5;
    --amber: #F2A93B;
    --coral: #F2685C;
    --violet: #8C7CF0;
    --blue: #3F8EFC;
  }
  *{box-sizing:border-box; margin:0; padding:0;}
  body{
    background: radial-gradient(1200px 600px at 10% -10%, #14203A 0%, var(--bg) 45%), var(--bg);
    color: var(--text-hi);
    font-family: 'Inter', sans-serif;
    padding: 28px 34px 60px;
    min-height:100vh;
  }
  header{ display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:22px; border-bottom:1px solid var(--panel-border); padding-bottom:20px;}
  .brand{ display:flex; align-items:center; gap:12px;}
  .brand .mark{ width:38px; height:38px; border-radius:9px; background:linear-gradient(135deg, var(--teal), var(--blue)); display:flex; align-items:center; justify-content:center; font-family:'Space Grotesk'; font-weight:700; color:#04141E; font-size:18px;}
  h1{ font-family:'Space Grotesk', sans-serif; font-size: 22px; font-weight:600; letter-spacing:0.2px;}
  .sub{ color:var(--text-lo); font-size:12.5px; margin-top:2px;}
  .meta{ text-align:right; color:var(--text-lo); font-size:12px; line-height:1.6;}
  .meta b{ color:var(--text-hi); }

  .filters{ display:flex; gap:14px; flex-wrap:wrap; margin-bottom:22px; }
  .filter-group{ display:flex; flex-direction:column; gap:6px;}
  .filter-group label{ font-size:11px; text-transform:uppercase; letter-spacing:0.08em; color:var(--text-lo);}
  select{
    background:var(--panel); color:var(--text-hi); border:1px solid var(--panel-border);
    padding:9px 12px; border-radius:8px; font-family:'Inter'; font-size:13px; min-width:170px; cursor:pointer;
  }
  select:focus{ outline:2px solid var(--teal); }

  .kpi-row{ display:grid; grid-template-columns: repeat(6, 1fr); gap:14px; margin-bottom:24px; }
  .kpi{ background:var(--panel); border:1px solid var(--panel-border); border-radius:14px; padding:16px 18px; position:relative; overflow:hidden;}
  .kpi::after{ content:""; position:absolute; right:-20px; top:-20px; width:70px; height:70px; border-radius:50%; background:var(--accent, var(--teal)); opacity:0.10;}
  .kpi .label{ font-size:11.5px; color:var(--text-lo); text-transform:uppercase; letter-spacing:0.06em;}
  .kpi .value{ font-family:'Space Grotesk'; font-size:22px; font-weight:600; margin-top:6px; color:var(--text-hi);}
  .kpi .delta{ font-size:11.5px; margin-top:4px; color:var(--teal); }

  .grid{ display:grid; grid-template-columns: 1.4fr 1fr; gap:16px; margin-bottom:16px;}
  .grid3{ display:grid; grid-template-columns: 1fr 1fr 1fr; gap:16px; margin-bottom:16px;}
  .panel{ background:var(--panel); border:1px solid var(--panel-border); border-radius:14px; padding:18px 20px;}
  .panel h3{ font-family:'Space Grotesk'; font-size:14.5px; font-weight:600; margin-bottom:4px;}
  .panel .desc{ font-size:11.5px; color:var(--text-lo); margin-bottom:10px;}

  table{ width:100%; border-collapse:collapse; font-size:12.5px;}
  th{ text-align:left; color:var(--text-lo); font-weight:500; padding:8px 6px; border-bottom:1px solid var(--panel-border); font-size:11px; text-transform:uppercase; letter-spacing:0.04em;}
  td{ padding:8px 6px; border-bottom:1px solid #1A2133; color:var(--text-hi);}
  tr:hover td{ background:#171F30; }
  .rank{ color:var(--text-lo); width:24px; }

  footer{ text-align:center; color:var(--text-lo); font-size:11.5px; margin-top:30px;}
  @media (max-width: 1100px){
    .kpi-row{ grid-template-columns: repeat(3, 1fr); }
    .grid, .grid3{ grid-template-columns: 1fr; }
  }
</style>
</head>
<body>

<header>
  <div class="brand">
    <div class="mark">MM</div>
    <div>
      <h1>MetroMart Retail Sales Analytics</h1>
      <div class="sub">Business Insights Dashboard &mdash; 10 Cities &middot; 8 Categories &middot; 2022&ndash;2024</div>
    </div>
  </div>
  <div class="meta">
    Data window: <b>__DATE_RANGE__</b><br>
    Prepared for: Executive Leadership &amp; Regional Managers
  </div>
</header>

<div class="filters">
  <div class="filter-group">
    <label>Year</label>
    <select id="fYear"><option value="All">All Years</option></select>
  </div>
  <div class="filter-group">
    <label>City</label>
    <select id="fCity"><option value="All">All Cities</option></select>
  </div>
  <div class="filter-group">
    <label>Category</label>
    <select id="fCategory"><option value="All">All Categories</option></select>
  </div>
  <div class="filter-group">
    <label>Customer Segment</label>
    <select id="fSegment"><option value="All">All Segments</option></select>
  </div>
</div>

<div class="kpi-row" id="kpiRow"></div>

<div class="grid">
  <div class="panel">
    <h3>Monthly Revenue &amp; Profit Trend</h3>
    <div class="desc">Tracks the growth trajectory and seasonal peaks (Ramadan/Eid in spring, year-end in Nov&ndash;Dec)</div>
    <div id="chartTrend" style="height:320px;"></div>
  </div>
  <div class="panel">
    <h3>Revenue Share by Customer Segment</h3>
    <div class="desc">Regular vs Premium vs New customers</div>
    <div id="chartSegment" style="height:320px;"></div>
  </div>
</div>

<div class="grid">
  <div class="panel">
    <h3>Revenue by Category</h3>
    <div class="desc">Where the business generates its top line</div>
    <div id="chartCategory" style="height:320px;"></div>
  </div>
  <div class="panel">
    <h3>Revenue by City</h3>
    <div class="desc">Geographic performance across the network</div>
    <div id="chartCity" style="height:320px;"></div>
  </div>
</div>

<div class="grid">
  <div class="panel">
    <h3>City &times; Category Revenue Heatmap</h3>
    <div class="desc">Darker = higher revenue concentration (PKR)</div>
    <div id="chartHeatmap" style="height:380px;"></div>
  </div>
  <div class="panel">
    <h3>Top 8 Categories &mdash; Revenue vs Margin</h3>
    <div class="desc">Identifies high-volume, low-margin categories worth re-pricing</div>
    <div id="tableCategory"></div>
  </div>
</div>

<footer>
  MetroMart Retail Sales Analytics &mdash; Synthetic dataset built for portfolio &amp; demonstration purposes &middot; Built with Python, SQL, and Plotly.js
</footer>

<script>
const RAW = __DATA_JSON__;

const PALETTE = ["#17E3C5","#3F8EFC","#F2A93B","#F2685C","#8C7CF0","#4C9F70","#E0C341","#5AC8E8"];

function uniq(arr, key){ return [...new Set(arr.map(r => r[key]))].sort(); }

function populateSelect(id, values){
  const sel = document.getElementById(id);
  values.forEach(v => {
    const opt = document.createElement("option");
    opt.value = v; opt.textContent = v;
    sel.appendChild(opt);
  });
}
populateSelect("fYear", uniq(RAW, "Year"));
populateSelect("fCity", uniq(RAW, "City"));
populateSelect("fCategory", uniq(RAW, "Category"));
populateSelect("fSegment", uniq(RAW, "CustomerSegment"));

function currentFilters(){
  return {
    year: document.getElementById("fYear").value,
    city: document.getElementById("fCity").value,
    category: document.getElementById("fCategory").value,
    segment: document.getElementById("fSegment").value
  };
}

function applyFilters(){
  const f = currentFilters();
  return RAW.filter(r =>
    (f.year === "All" || String(r.Year) === f.year) &&
    (f.city === "All" || r.City === f.city) &&
    (f.category === "All" || r.Category === f.category) &&
    (f.segment === "All" || r.CustomerSegment === f.segment)
  );
}

function sum(arr, key){ return arr.reduce((a,b) => a + (b[key]||0), 0); }
function groupSum(arr, key, valKeys){
  const m = new Map();
  arr.forEach(r => {
    const k = r[key];
    if(!m.has(k)) m.set(k, Object.fromEntries(valKeys.map(v=>[v,0])));
    const o = m.get(k);
    valKeys.forEach(v => o[v] += (r[v]||0));
  });
  return m;
}
function fmtMoney(x){
  if (Math.abs(x) >= 1e7) return (x/1e7).toFixed(2) + " Cr";
  if (Math.abs(x) >= 1e5) return (x/1e5).toFixed(2) + " L";
  return x.toLocaleString(undefined, {maximumFractionDigits:0});
}

const dark = {
  paper_bgcolor: "rgba(0,0,0,0)",
  plot_bgcolor: "rgba(0,0,0,0)",
  font: { color: "#EAF0FA", family: "Inter" },
  margin: { t: 10, r: 10, b: 40, l: 60 },
  xaxis: { gridcolor: "#1E2536", zerolinecolor:"#1E2536" },
  yaxis: { gridcolor: "#1E2536", zerolinecolor:"#1E2536" }
};

function render(){
  const data = applyFilters();

  // KPIs
  const rev = sum(data, "Revenue");
  const profit = sum(data, "Profit");
  const orders = sum(data, "Orders");
  const margin = rev > 0 ? (profit/rev*100) : 0;
  const cities = uniq(data, "City").length;
  const kpiDefs = [
    ["Total Revenue (PKR)", fmtMoney(rev), "teal"],
    ["Total Profit (PKR)", fmtMoney(profit), "blue"],
    ["Profit Margin", margin.toFixed(1) + "%", "amber"],
    ["Total Orders", orders.toLocaleString(), "violet"],
    ["Avg Order Value", fmtMoney(orders? rev/orders : 0), "coral"],
    ["Cities Represented", cities, "teal"]
  ];
  document.getElementById("kpiRow").innerHTML = kpiDefs.map(([l,v,c]) =>
    `<div class="kpi" style="--accent:var(--${c})"><div class="label">${l}</div><div class="value">${v}</div></div>`
  ).join("");

  // Monthly trend
  const monthOrder = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  const trendKey = r => `${r.Year}-${String(r.Month).padStart(2,"0")}`;
  const trendMap = new Map();
  data.forEach(r => {
    const k = trendKey(r);
    if(!trendMap.has(k)) trendMap.set(k, {Revenue:0, Profit:0});
    trendMap.get(k).Revenue += r.Revenue;
    trendMap.get(k).Profit += r.Profit;
  });
  const trendKeys = [...trendMap.keys()].sort();
  Plotly.newPlot("chartTrend", [
    { x: trendKeys, y: trendKeys.map(k=>trendMap.get(k).Revenue), name:"Revenue", type:"scatter", mode:"lines+markers", line:{color:PALETTE[0], width:3} },
    { x: trendKeys, y: trendKeys.map(k=>trendMap.get(k).Profit), name:"Profit", type:"scatter", mode:"lines+markers", line:{color:PALETTE[3], width:3} }
  ], {...dark, legend:{orientation:"h", y:1.15}}, {displayModeBar:false, responsive:true});

  // Segment donut
  const segMap = groupSum(data, "CustomerSegment", ["Revenue"]);
  Plotly.newPlot("chartSegment", [{
    labels: [...segMap.keys()], values: [...segMap.values()].map(v=>v.Revenue),
    type:"pie", hole:0.55, marker:{colors: PALETTE}, textfont:{color:"#0B0F17", size:12}
  }], {...dark, showlegend:true, legend:{orientation:"h", y:-0.1}}, {displayModeBar:false, responsive:true});

  // Category bar
  const catMap = groupSum(data, "Category", ["Revenue"]);
  const catSorted = [...catMap.entries()].sort((a,b)=>a[1].Revenue-b[1].Revenue);
  Plotly.newPlot("chartCategory", [{
    y: catSorted.map(d=>d[0]), x: catSorted.map(d=>d[1].Revenue),
    type:"bar", orientation:"h", marker:{color:PALETTE[1]}
  }], {...dark, margin:{t:10,r:20,b:40,l:170}}, {displayModeBar:false, responsive:true});

  // City bar
  const cityMap = groupSum(data, "City", ["Revenue"]);
  const citySorted = [...cityMap.entries()].sort((a,b)=>a[1].Revenue-b[1].Revenue);
  Plotly.newPlot("chartCity", [{
    y: citySorted.map(d=>d[0]), x: citySorted.map(d=>d[1].Revenue),
    type:"bar", orientation:"h", marker:{color:PALETTE[2]}
  }], {...dark, margin:{t:10,r:20,b:40,l:100}}, {displayModeBar:false, responsive:true});

  // Heatmap City x Category
  const cities2 = uniq(data, "City");
  const cats2 = uniq(data, "Category");
  const z = cities2.map(c => cats2.map(cat => {
    return sum(data.filter(r => r.City===c && r.Category===cat), "Revenue");
  }));
  Plotly.newPlot("chartHeatmap", [{
    z, x: cats2, y: cities2, type:"heatmap", colorscale:[[0,"#121826"],[1,"#17E3C5"]], showscale:false
  }], {...dark, margin:{t:10,r:10,b:110,l:100}}, {displayModeBar:false, responsive:true});

  // Category table
  const totalRev = rev;
  const rows = [...catMap.entries()].map(([cat,v])=>{
    const profitSum = data.filter(r=>r.Category===cat).reduce((a,r)=>a+r.Profit,0);
    return {cat, rev:v.Revenue, margin: v.Revenue? profitSum/v.Revenue*100 : 0, share: totalRev? v.Revenue/totalRev*100:0};
  }).sort((a,b)=>b.rev-a.rev);
  document.getElementById("tableCategory").innerHTML = `
    <table>
      <thead><tr><th>#</th><th>Category</th><th>Revenue</th><th>Share</th><th>Margin</th></tr></thead>
      <tbody>
        ${rows.map((r,i)=>`<tr><td class="rank">${i+1}</td><td>${r.cat}</td><td>${fmtMoney(r.rev)}</td><td>${r.share.toFixed(1)}%</td><td>${r.margin.toFixed(1)}%</td></tr>`).join("")}
      </tbody>
    </table>`;
}

["fYear","fCity","fCategory","fSegment"].forEach(id =>
  document.getElementById(id).addEventListener("change", render)
);
render();
</script>
</body>
</html>
"""

html = html.replace("__DATA_JSON__", data_json_str)
html = html.replace("__DATE_RANGE__", f"{kpis['date_range'][0]} to {kpis['date_range'][1]}")

with open("/home/claude/project/dashboard/dashboard.html", "w") as f:
    f.write(html)

print("Dashboard written. Size KB:", round(len(html)/1024, 1))
