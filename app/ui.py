PAGE = """<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230f766e'/%3E%3Ctext x='16' y='22' font-size='17' font-family='Arial' font-weight='700' text-anchor='middle' fill='white'%3EM%3C/text%3E%3C/svg%3E">
<title>Daftar — accounting for a small shop</title>
<style>
  :root { --ink:#12211f; --muted:#5d6f6b; --line:#dfe6e4; --bg:#f4f7f6; --card:#fff; --brand:#0f6b5c; --brand-2:#12897a; --warn:#b4462c; --good:#1c7f4f; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:"Segoe UI",Tahoma,"Noto Naskh Arabic",system-ui,sans-serif; background:var(--bg); color:var(--ink); }
  header { background:linear-gradient(135deg,var(--brand),var(--brand-2)); color:#fff; padding:18px 16px 14px; }
  header h1 { margin:0; font-size:20px; }
  header p { margin:6px 0 0; font-size:12.5px; opacity:.9; line-height:1.6; }
  main { padding:14px; max-width:1100px; margin:0 auto; }
  .bar { display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:12px; }
  select, input, button, textarea { font-family:inherit; font-size:14px; }
  select, input[type=text], input[type=date], input[type=number] { padding:9px 10px; border:1px solid var(--line); border-radius:10px; background:#fff; color:var(--ink); }
  button { padding:9px 14px; border-radius:10px; border:1px solid var(--brand); background:var(--brand); color:#fff; cursor:pointer; }
  button.ghost { background:#fff; color:var(--brand); }
  button:disabled { opacity:.5; cursor:not-allowed; }
  .tabs { display:flex; gap:6px; overflow-x:auto; padding-bottom:4px; margin-bottom:12px; }
  .tabs button { background:#fff; color:var(--muted); border:1px solid var(--line); white-space:nowrap; }
  .tabs button.on { background:var(--brand); color:#fff; border-color:var(--brand); }
  .grid { display:grid; grid-template-columns:repeat(2,1fr); gap:10px; }
  @media (min-width:720px) { .grid { grid-template-columns:repeat(4,1fr); } }
  .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:12px; }
  .card .k { font-size:11.5px; color:var(--muted); }
  .card .v { font-size:19px; font-weight:700; margin-top:6px; letter-spacing:.2px; }
  .card .s { font-size:11.5px; color:var(--muted); margin-top:4px; }
  section { margin-bottom:14px; }
  h2 { font-size:15px; margin:0 0 8px; }
  table { width:100%; border-collapse:collapse; background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; font-size:13px; }
  th, td { padding:9px 10px; text-align:right; border-bottom:1px solid var(--line); white-space:nowrap; }
  th { background:#eef4f2; font-weight:600; font-size:12px; color:var(--muted); }
  tr:last-child td { border-bottom:none; }
  .scroll { overflow-x:auto; }
  .chart { display:flex; align-items:flex-end; gap:6px; height:120px; padding:8px; background:#fff; border:1px solid var(--line); border-radius:14px; }
  .chart div { flex:1; background:linear-gradient(180deg,var(--brand-2),var(--brand)); border-radius:6px 6px 0 0; position:relative; min-height:2px; }
  .chart span { position:absolute; bottom:-18px; left:0; right:0; text-align:center; font-size:9px; color:var(--muted); }
  .chart-wrap { padding-bottom:22px; }
  .muted { color:var(--muted); font-size:12.5px; line-height:1.7; }
  .pill { display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; background:#eef4f2; color:var(--brand); }
  .ok { color:var(--good); } .bad { color:var(--warn); }
  .row { display:flex; gap:8px; flex-wrap:wrap; }
  .row > * { flex:1; min-width:120px; }
  .entry-line { display:grid; grid-template-columns:1.4fr 1fr 1fr auto; gap:6px; margin-bottom:6px; }
  footer { padding:18px 14px 28px; text-align:center; color:var(--muted); font-size:11.5px; line-height:1.8; }
  .hide { display:none; }
  #toast { position:fixed; inset-inline:0; bottom:16px; display:flex; justify-content:center; pointer-events:none; z-index:9; }
  #toast div { background:#12211f; color:#fff; padding:10px 16px; border-radius:10px; font-size:13px; opacity:0; transition:opacity .2s; }
  #toast div.on { opacity:.95; }
  html[dir="ltr"] th, html[dir="ltr"] td { text-align:left; }
  .lang { background:rgba(255,255,255,.18); color:#fff; border:1px solid rgba(255,255,255,.4); border-radius:999px; padding:6px 12px; font-size:12.5px; cursor:pointer; }
  .lang:hover { background:rgba(255,255,255,.3); }
</style>
</head>
<body>
<header>
  <button class="lang" id="btn-lang" type="button" aria-label="Switch the interface language">العربية</button>
  <h1>دفتر الحسابات</h1>
  <p>محاسبة متجر صغير بالقيد المزدوج: فواتير، مصروفات، ميزان مراجعة وقائمة دخل — كل الأرقام محسوبة من بيانات حقيقية.</p>
</header>
<main>
  <div class="bar">
    <select id="month"><option value="">كل الفترة</option></select>
    <button class="ghost" id="refresh">تحديث</button>
    <span class="pill" id="scope">—</span>
  </div>

  <div class="tabs">
    <button data-tab="overview" class="on">نظرة عامة</button>
    <button data-tab="invoices">الفواتير</button>
    <button data-tab="reports">التقارير</button>
    <button data-tab="entries">القيود اليدوية</button>
  </div>

  <div id="tab-overview">
    <section class="grid" id="kpis"></section>
    <section>
      <h2>الإيراد شهرياً</h2>
      <div class="chart-wrap"><div class="chart" id="chart"></div></div>
    </section>
    <section>
      <h2>أعلى الأقسام ربحاً</h2>
      <div class="scroll"><table id="cats"></table></div>
    </section>
  </div>

  <div id="tab-invoices" class="hide">
    <div class="bar">
      <input type="text" id="q" placeholder="ابحث برقم الطلب أو القسم أو السوق">
      <select id="cat"><option value="">كل الأقسام</option></select>
    </div>
    <div class="scroll"><table id="inv"></table></div>
    <div class="bar" style="margin-top:10px">
      <button class="ghost" id="prev">السابق</button>
      <span class="muted" id="pageinfo"></span>
      <button class="ghost" id="next">التالي</button>
    </div>
  </div>

  <div id="tab-reports" class="hide">
    <p><a class="ghost" id="dl" href="/api/reports.csv" download style="display:inline-block;padding:8px 14px;border-radius:8px;text-decoration:none">تنزيل التقرير (CSV)</a></p>
    <section>
      <h2>ميزان المراجعة</h2>
      <div class="scroll"><table id="tb"></table></div>
      <p class="muted" id="tbinfo"></p>
    </section>
    <section>
      <h2>قائمة الدخل</h2>
      <div class="scroll"><table id="pnl"></table></div>
    </section>
    <section>
      <h2>المركز المالي</h2>
      <div class="scroll"><table id="bs"></table></div>
    </section>
  </div>

  <div id="tab-entries" class="hide">
    <section class="card">
      <h2>قيد يومية جديد</h2>
      <div class="row">
        <input type="date" id="edate">
        <input type="text" id="ememo" placeholder="البيان (مثال: إيجار شهر ديسمبر)">
      </div>
      <div id="elines" style="margin-top:10px"></div>
      <div class="row" style="margin-top:8px">
        <button class="ghost" id="addline">+ سطر</button>
        <button id="post">ترحيل القيد</button>
      </div>
      <p class="muted" id="ebal">مدين 0.00 — دائن 0.00</p>
    </section>
    <section>
      <h2>القيود المرحّلة</h2>
      <div class="scroll"><table id="elist"></table></div>
    </section>
  </div>
</main>
<footer>
  البيانات: <span id="src"></span> — تُحمّل الفواتير من ملف البيانات المرفق، وكل تقرير يُحسب لحظياً من القيود.<br>
  القيود اليدوية التي تضيفها تُحفظ في قاعدة بيانات حقيقية ويراها كل زائر.
</footer>
<div id="toast"><div></div></div>
<script>
/* The interface opens in English; Arabic is one click away and is the original text of every string.
   Whole phrases only, and never inside a cell marked data-raw: those carry what the books say. */
(function(){
  var EN = {
"دفتر الحسابات — نظام محاسبة متجر صغير": "Daftar — accounting for a small shop",
"دفتر الحسابات": "Daftar",
"محاسبة متجر صغير بالقيد المزدوج: فواتير، مصروفات، ميزان مراجعة وقائمة دخل — كل الأرقام محسوبة من بيانات حقيقية.": "Double-entry accounting for a small shop: invoices, expenses, a trial balance and an income statement, every figure computed from real data.",
"كل الفترة": "All period",
"تحديث": "Refresh",
"نظرة عامة": "Overview",
"الفواتير": "Invoices",
"التقارير": "Reports",
"القيود اليدوية": "Manual entries",
"الإيراد شهرياً": "Revenue by month",
"أعلى الأقسام ربحاً": "Most profitable departments",
"كل الأقسام": "All departments",
"السابق": "Previous",
"التالي": "Next",
"تنزيل التقرير (CSV)": "Download the report (CSV)",
"ميزان المراجعة": "Trial balance",
"قائمة الدخل": "Income statement",
"المركز المالي": "Balance sheet",
"قيد يومية جديد": "New journal entry",
"+ سطر": "+ Line",
"ترحيل القيد": "Post the entry",
"القيود المرحّلة": "Posted entries",
"البيانات:": "Source:",
"— تُحمّل الفواتير من ملف البيانات المرفق، وكل تقرير يُحسب لحظياً من القيود.": "invoices are loaded from the attached data file, and every report is computed live from the entries.",
"القيود اليدوية التي تضيفها تُحفظ في قاعدة بيانات حقيقية ويراها كل زائر.": "Manual entries you add are stored in a real database and every visitor sees them.",
"ابحث برقم الطلب أو القسم أو السوق": "Search by order number, department or market",
"البيان (مثال: إيجار شهر ديسمبر)": "Description (e.g. December rent)",
"عدد الفواتير": "Invoices",
"طلب حقيقي في الفترة": "real orders in the period",
"الإيراد": "Revenue",
"دولار": "USD",
"مجمل الربح": "Gross profit",
"النقدية": "Cash",
"القسم": "Department",
"فواتير": "Invoices",
"تكلفة المبيعات": "Cost of sales",
"الربح": "Profit",
"الهامش": "Margin",
"رقم الطلب": "Order no.",
"التاريخ": "Date",
"السوق": "Market",
"الكمية": "Quantity",
"تكلفة": "Cost",
"الحساب": "Account",
"مدين": "Debit",
"دائن": "Credit",
"الرصيد": "Balance",
"الإجمالي": "Total",
"متوازن": "Balanced",
"غير متوازن": "Not balanced",
"مجموع المدين يساوي مجموع الدائن، وهذا اختبار آلي على كل قيد في الدفتر.": "Total debits equal total credits, checked by a test on every entry in the books.",
"تحذير: الدفتر غير متوازن.": "Warning: the books do not balance.",
"البند": "Item",
"القيمة": "Value",
"مصروفات تشغيل": "Operating expenses",
"صافي الربح": "Net profit",
"العملاء (مدينون)": "Customers (receivables)",
"إجمالي الأصول": "Total assets",
"الموردون (دائنون)": "Suppliers (payables)",
"رأس المال والأرباح المحتجزة": "Capital and retained earnings",
"الالتزامات وحقوق الملكية": "Liabilities and equity",
"حذف": "Delete",
"البيان": "Description",
"الأسطر": "Lines",
"لا قيود يدوية في هذه الفترة بعد.": "No manual entries in this period yet.",
"تم التحديث": "Refreshed",
"اختر التاريخ أولاً": "Pick the date first",
"تعذر ترحيل القيد": "The entry could not be posted",
"إيرادات المبيعات": "Sales revenue",
"إيجار المستودع - يونيو": "Warehouse rent, June",
"هامش": "margin",
"المدينون": "debtors",
"إيراد": "revenue",
"ربح": "profit",
" من ": " of ",
"فاتورة من ": "invoices from ",
" إلى ": " to "
};
  var AR_TITLE = "دفتر الحسابات — نظام محاسبة متجر صغير";
  var EN_TITLE = "Daftar — accounting for a small shop";
  var KEYS = Object.keys(EN).sort(function(a,b){ return b.length - a.length; });
  var AR_LETTER = /[ء-ي]/;
  function tr(s){
    var res = "", i = 0;
    while (i < s.length){
      var hit = null;
      for (var k = 0; k < KEYS.length; k++){
        var key = KEYS[k];
        if (s.startsWith(key, i)){
          var before = i > 0 ? s.charAt(i - 1) : "";
          var after = s.charAt(i + key.length);
          if (!AR_LETTER.test(before) && !AR_LETTER.test(after)){ hit = key; break; }
        }
      }
      if (hit){ res += EN[hit]; i += hit.length; } else { res += s.charAt(i); i++; }
    }
    return res;
  }
  var FLAT = {};
  Object.keys(EN).forEach(function(k){ FLAT[k.replace(/\s+/g, " ").trim()] = EN[k]; });
  function trFlat(s){
    var flat = s.replace(/\s+/g, " ").trim();
    if (FLAT[flat] !== undefined) return FLAT[flat];
    return tr(flat);
  }
  function cookie(n){ var m = document.cookie.match(new RegExp("(?:^|; )" + n + "=([^;]*)")); return m ? decodeURIComponent(m[1]) : ""; }
  var q = new URLSearchParams(location.search).get("lang");
  var LANG = (q || cookie("daftar_lang") || "en").toLowerCase();
  window.__numLocale = LANG === "ar" ? "ar-EG" : "en-US";
  if (LANG !== "ar") LANG = "en";
  if (q) document.cookie = "daftar_lang=" + LANG + ";path=/;max-age=31536000;samesite=lax";
  window.DAFTAR_LANG = LANG;

  function translateDom(){
    if (LANG !== "en" || !document.body) return;
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), n;
    while ((n = w.nextNode())){
      var p = n.parentNode;
      if (!p || p.nodeName === "SCRIPT" || p.nodeName === "STYLE") continue;
      if (p.closest && p.closest("[data-raw]")) continue;
      var t = n.nodeValue;
      if (t && /[\u0600-\u06FF]/.test(t)){
        var wide = /\s{2,}|\\n/.test(t);
        var e = wide ? trFlat(t) : tr(t);
        if (e === t) e = wide ? tr(t) : trFlat(t);
        if (e !== t) n.nodeValue = e;
      }
    }
    var els = document.body.querySelectorAll("*");
    for (var i = 0; i < els.length; i++){
      if (els[i].closest && els[i].closest("[data-raw]")) continue;
      var at = els[i].attributes;
      for (var j = 0; j < at.length; j++){
        var a = at[j];
        if (/^(placeholder|title|aria-label|alt)$/.test(a.name) && /[\u0600-\u06FF]/.test(a.value)){
          var v = tr(a.value);
          if (v !== a.value) a.value = v;
        }
      }
    }
  }
  // Arabic counts in Arabic-Indic digits. Amounts go through the formatter with the Arabic locale,
  // but quantities, margins, dates and account codes are written straight into the table, so they
  // stayed Western. Text the books own is left alone.
  var AR_DIGITS = "٠١٢٣٤٥٦٧٨٩";
  function arabicDigits(){
    if (LANG !== "ar" || !document.body) return;
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), n;
    while ((n = w.nextNode())){
      var p = n.parentNode, t = n.nodeValue;
      if (!t || !/[0-9]/.test(t) || !p) continue;
      if (p.nodeName === "SCRIPT" || p.nodeName === "STYLE" || p.nodeName === "INPUT" || p.nodeName === "TEXTAREA") continue;
      if (p.closest && p.closest("[data-raw]")) continue;
      n.nodeValue = t.replace(/[0-9]/g, function(d){ return AR_DIGITS.charAt(+d); });
    }
  }
  var busy = false, timer = null;
  function run(){
    if (LANG !== "en") { arabicDigits(); return; }
    if (busy) return;
    busy = true;
    try { translateDom(); } finally { setTimeout(function(){ busy = false; }, 0); }
  }
  function later(){ if (timer) clearTimeout(timer); timer = setTimeout(run, 20); }
  function paint(){
    document.documentElement.lang = LANG;
    document.documentElement.dir = LANG === "ar" ? "rtl" : "ltr";
    document.title = LANG === "ar" ? AR_TITLE : EN_TITLE;
    var b = document.getElementById("btn-lang");
    if (b){
      b.textContent = LANG === "ar" ? "English" : "العربية";
      b.setAttribute("aria-label", LANG === "ar" ? "Switch the interface to English" : "Switch the interface to Arabic");
    }
  }
  paint();
  document.addEventListener("DOMContentLoaded", function(){
    paint();
    var b = document.getElementById("btn-lang");
    if (b) b.addEventListener("click", function(){
      var next = LANG === "ar" ? "en" : "ar";
      document.cookie = "daftar_lang=" + next + ";path=/;max-age=31536000;samesite=lax";
      location.href = location.pathname + "?lang=" + next;
    });
    run();
    if (window.MutationObserver) new MutationObserver(later).observe(document.body, {childList:true, subtree:true, characterData:true, attributes:true, attributeFilter:["placeholder","title","aria-label"]});
  });
})();
</script>
<script>
const state = { month: "", tab: "overview", offset: 0, limit: 40, cat: "", q: "", accounts: [] };
/* Digits follow the language: English reads Western digits, Arabic reads Arabic-Indic ones. */
const NUM_LOCALE = () => (window.__numLocale || "en-US");
const money = n => (n || 0).toLocaleString(NUM_LOCALE(), { maximumFractionDigits: 0 });
const money2 = n => (n || 0).toLocaleString(NUM_LOCALE(), { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
function toast(msg) { const t = document.querySelector("#toast div"); t.textContent = msg; t.classList.add("on"); setTimeout(() => t.classList.remove("on"), 2600); }
function qs() { const p = new URLSearchParams(); if (state.month) p.set("month", state.month); return p.toString(); }

async function loadOverview() {
  const d = await (await fetch("/api/summary?" + qs())).json();
  const k = d.kpis;
  document.querySelector("#kpis").innerHTML = [
    ["عدد الفواتير", money(k.orders), "طلب حقيقي في الفترة"],
    ["الإيراد", money(k.revenue), "دولار"],
    ["مجمل الربح", money(k.gross_profit), "هامش " + k.gross_margin + "%"],
    ["النقدية", money(k.cash), "المدينون " + money(k.receivables)]
  ].map(function (row) { return '<div class="card"><div class="k">' + row[0] + '</div><div class="v">' + row[1] + '</div><div class="s">' + row[2] + '</div></div>'; }).join("");
  const max = Math.max.apply(null, d.months.map(function (m) { return m.revenue; }).concat([1]));
  document.querySelector("#chart").innerHTML = d.months.map(function (m) {
    return '<div style="height:' + Math.max(4, m.revenue / max * 100) + '%" title="' + m.month + ': إيراد ' + money(m.revenue) + ' / ربح ' + money(m.profit) + '"><span>' + m.month.slice(5) + '</span></div>';
  }).join("");
  document.querySelector("#cats").innerHTML =
    "<tr><th>القسم</th><th>فواتير</th><th>الإيراد</th><th>تكلفة المبيعات</th><th>الربح</th><th>الهامش</th></tr>" +
    d.categories.map(function (c) { return '<tr><td>' + esc(c.category) + '</td><td>' + c.orders + '</td><td>' + money(c.revenue) + '</td><td>' + money(c.cogs) + '</td><td>' + money(c.profit) + '</td><td>' + c.margin + '%</td></tr>'; }).join("");
  document.querySelector("#scope").textContent = d.month === "all" ? "كل الفترة" : d.month;
  const sel = document.querySelector("#month");
  if (sel.options.length <= 1) {
    d.months.forEach(function (m) { const o = document.createElement("option"); o.value = m.month; o.textContent = m.month; sel.appendChild(o); });
    const cs = document.querySelector("#cat");
    d.categories.forEach(function (c) { const o = document.createElement("option"); o.value = c.category; o.textContent = c.category; cs.appendChild(o); });
  }
}

async function loadInvoices() {
  const p = new URLSearchParams(qs()); p.set("offset", state.offset); p.set("limit", state.limit);
  if (state.cat) p.set("category", state.cat);
  if (state.q) p.set("q", state.q);
  const d = await (await fetch("/api/invoices?" + p.toString())).json();
  document.querySelector("#inv").innerHTML =
    "<tr><th>رقم الطلب</th><th>التاريخ</th><th>القسم</th><th>السوق</th><th>الكمية</th><th>الإيراد</th><th>تكلفة</th><th>الربح</th><th>الهامش</th></tr>" +
    d.rows.map(function (r) { return '<tr><td data-raw>' + esc(r.order_id) + '</td><td>' + esc(r.order_date) + '</td><td data-raw>' + esc(r.category) + '</td><td data-raw>' + esc(r.market) + '</td><td>' + r.qty + '</td><td>' + money(r.revenue) + '</td><td>' + money(r.cogs) + '</td><td>' + money(r.profit) + '</td><td>' + r.margin + '%</td></tr>'; }).join("");
  document.querySelector("#pageinfo").textContent = (d.offset + 1) + "–" + Math.min(d.offset + d.limit, d.total) + " من " + d.total;
  document.querySelector("#prev").disabled = d.offset === 0;
  document.querySelector("#next").disabled = d.offset + d.limit >= d.total;
}

async function loadReports() {
  const d = await (await fetch("/api/reports?" + qs())).json();
  state.accounts = d.accounts;
  document.querySelector("#dl").href = "/api/reports.csv?" + qs();
  const tb = d.trial_balance;
  document.querySelector("#tb").innerHTML =
    "<tr><th>الحساب</th><th>مدين</th><th>دائن</th><th>الرصيد</th></tr>" +
    tb.rows.map(function (r) { return '<tr><td>' + esc(r.code) + ' — ' + esc(r.name_ar) + '</td><td>' + money2(r.debit) + '</td><td>' + money2(r.credit) + '</td><td>' + money2(r.balance) + '</td></tr>'; }).join("") +
    '<tr><th>الإجمالي</th><th>' + money2(tb.total_debit) + '</th><th>' + money2(tb.total_credit) + '</th><th class="' + (tb.balanced ? "ok" : "bad") + '">' + (tb.balanced ? "متوازن" : "غير متوازن") + '</th></tr>';
  document.querySelector("#tbinfo").textContent = tb.balanced
    ? "مجموع المدين يساوي مجموع الدائن، وهذا اختبار آلي على كل قيد في الدفتر."
    : "تحذير: الدفتر غير متوازن.";
  const p = d.pnl;
  document.querySelector("#pnl").innerHTML =
    '<tr><th>البند</th><th>القيمة</th></tr>' +
    '<tr><td>الإيراد</td><td>' + money2(p.revenue) + '</td></tr>' +
    '<tr><td>تكلفة المبيعات</td><td>' + money2(p.cogs) + '</td></tr>' +
    '<tr><td>مجمل الربح</td><td>' + money2(p.gross_profit) + ' (' + p.gross_margin + '%)</td></tr>' +
    '<tr><td>مصروفات تشغيل</td><td>' + money2(p.expenses) + '</td></tr>' +
    '<tr><th>صافي الربح</th><th>' + money2(p.net_profit) + ' (' + p.net_margin + '%)</th></tr>';
  const b = d.balance_sheet;
  document.querySelector("#bs").innerHTML =
    '<tr><th>البند</th><th>القيمة</th></tr>' +
    '<tr><td>النقدية</td><td>' + money2(b.cash) + '</td></tr>' +
    '<tr><td>العملاء (مدينون)</td><td>' + money2(b.receivables) + '</td></tr>' +
    '<tr><td>إجمالي الأصول</td><td>' + money2(b.assets) + '</td></tr>' +
    '<tr><td>الموردون (دائنون)</td><td>' + money2(b.payables) + '</td></tr>' +
    '<tr><td>رأس المال والأرباح المحتجزة</td><td>' + money2(b.retained_earnings) + '</td></tr>' +
    '<tr><th>الالتزامات وحقوق الملكية</th><th class="' + (b.balanced ? "ok" : "bad") + '">' + money2(b.liabilities_and_equity) + '</th></tr>';
}

function addEntryLine(code, debit, credit) {
  const row = document.createElement("div");
  row.className = "entry-line";
  row.innerHTML = '<select>' + state.accounts.map(function (a) { return '<option value="' + a.code + '"' + (a.code === (code || "") ? " selected" : "") + '>' + a.code + ' — ' + esc(a.name_ar) + '</option>'; }).join("") + '</select>' +
    '<input type="number" step="0.01" placeholder="مدين" value="' + (debit || "") + '">' +
    '<input type="number" step="0.01" placeholder="دائن" value="' + (credit || "") + '">' +
    '<button class="ghost" type="button">حذف</button>';
  row.querySelector("button").onclick = function () { row.remove(); recalc(); };
  row.querySelectorAll("input").forEach(function (i) { i.addEventListener("input", recalc); });
  document.querySelector("#elines").appendChild(row);
  recalc();
}

function readEntry() {
  return Array.prototype.map.call(document.querySelectorAll("#elines .entry-line"), function (row) {
    const sel = row.querySelector("select");
    const inputs = row.querySelectorAll("input");
    return { account_code: sel.value, debit: parseFloat(inputs[0].value || 0), credit: parseFloat(inputs[1].value || 0) };
  });
}

function recalc() {
  const lines = readEntry();
  const d = lines.reduce(function (s, l) { return s + (l.debit || 0); }, 0);
  const c = lines.reduce(function (s, l) { return s + (l.credit || 0); }, 0);
  const el = document.querySelector("#ebal");
  el.textContent = "مدين " + money2(d) + " — دائن " + money2(c) + " " + (Math.abs(d - c) < 0.005 && d > 0 ? "✓ متوازن" : "✗ غير متوازن");
  el.className = Math.abs(d - c) < 0.005 && d > 0 ? "muted ok" : "muted bad";
}

async function loadEntries() {
  if (!state.accounts.length) { const r = await (await fetch("/api/reports")).json(); state.accounts = r.accounts; }
  if (!document.querySelector("#elines .entry-line")) { addEntryLine("6100"); addEntryLine("1000"); }
  const d = await (await fetch("/api/entries?" + qs())).json();
  document.querySelector("#elist").innerHTML =
    "<tr><th>التاريخ</th><th>البيان</th><th>الأسطر</th><th>الإجمالي</th></tr>" +
    (d.rows.length ? d.rows.map(function (e) {
      return '<tr><td>' + esc(e.entry_date) + '</td><td data-raw>' + esc(e.memo) + '</td><td>' + e.lines.map(function (l) { return l.account_code + " " + (l.debit ? "مدين " + money2(l.debit) : "دائن " + money2(l.credit)); }).join(" · ") + '</td><td>' + money2(e.total) + '</td></tr>';
    }).join("") : "<tr><td colspan='4' class='muted'>لا قيود يدوية في هذه الفترة بعد.</td></tr>");
}

document.querySelectorAll(".tabs button").forEach(function (b) {
  b.onclick = function () {
    document.querySelectorAll(".tabs button").forEach(function (x) { x.classList.remove("on"); });
    b.classList.add("on");
    state.tab = b.dataset.tab;
    ["overview", "invoices", "reports", "entries"].forEach(function (t) { document.querySelector("#tab-" + t).classList.toggle("hide", t !== state.tab); });
    if (state.tab === "invoices") loadInvoices();
    if (state.tab === "reports") loadReports();
    if (state.tab === "entries") loadEntries();
  };
});
document.querySelector("#month").onchange = function (e) {
  state.month = e.target.value; state.offset = 0; loadOverview();
  if (state.tab === "invoices") loadInvoices();
  if (state.tab === "reports") loadReports();
  if (state.tab === "entries") loadEntries();
};
document.querySelector("#cat").onchange = function (e) { state.cat = e.target.value; state.offset = 0; loadInvoices(); };
document.querySelector("#q").oninput = function (e) { clearTimeout(window._t); window._t = setTimeout(function () { state.q = e.target.value; state.offset = 0; loadInvoices(); }, 300); };
document.querySelector("#prev").onclick = function () { state.offset = Math.max(0, state.offset - state.limit); loadInvoices(); };
document.querySelector("#next").onclick = function () { state.offset += state.limit; loadInvoices(); };
document.querySelector("#refresh").onclick = function () { loadOverview(); toast("تم التحديث"); };
document.querySelector("#addline").onclick = function () { addEntryLine(); };
document.querySelector("#post").onclick = async function () {
  const body = { entry_date: document.querySelector("#edate").value, memo: document.querySelector("#ememo").value, lines: readEntry() };
  if (!body.entry_date) { toast("اختر التاريخ أولاً"); return; }
  const r = await fetch("/api/entries", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const d = await r.json();
  if (!r.ok) { toast((d.detail || ["تعذر ترحيل القيد"]).join(" · ")); return; }
  toast("تم ترحيل القيد بمبلغ " + money2(d.total_debit));
  document.querySelector("#ememo").value = "";
  document.querySelector("#elines").innerHTML = "";
  addEntryLine("6100"); addEntryLine("1000");
  loadEntries(); loadOverview();
};
fetch("/api/health").then(function (r) { return r.json(); }).then(function (h) {
  document.querySelector("#src").textContent = "DataCo Smart Supply Chain (Mendeley Data) — " + h.invoices.toLocaleString() + " فاتورة من " + h.first_day + " إلى " + h.last_day;
});
document.querySelector("#edate").value = new Date().toISOString().slice(0, 10);
loadOverview();
</script>
</body>
</html>
"""


# In-app changelog badge shown in the running product.
UPGRADE_BADGE = r'''<style id="upgrade-badge-pad">body{padding-bottom:56px}</style><script id="upgrade-badge">(function(){
if (window.__upgradeBadgeLoaded) return; window.__upgradeBadgeLoaded = true;
var CFG = {"title": "What changed in this app", "sub": "Upgraded on four axes. Everything below is running in the app you are looking at.", "axes": [{"title": "Error handling", "points": ["Every response carries X-Request-ID, and a request that brings its own id gets it back.", "An unexpected failure returns one JSON shape with the request id instead of a stack trace.", "An unknown ?section= is a 400 that lists the sections that exist, not an empty panel."]}, {"title": "Permissions and security", "points": ["Security headers on every response: nosniff, frame-deny, referrer-policy, permissions-policy, HSTS.", "Posting entries is limited to 20 an hour per client; the next one answers 429 with Retry-After.", "Entries are validated before they touch the books: an unbalanced entry is a 400 with the reason."]}, {"title": "Performance with larger data", "points": ["?section= returns one part of the summary instead of building all of them.", "Responses over 600 bytes are gzipped.", "The invoice list is paged and reports its total, so the page never pulls the whole table."]}, {"title": "Reliable tests", "points": ["The health contract, the headers, the request id echo, the validation cases and the rate limit are covered by tests that run on every push; the count on the badge is read from the status endpoint, never typed."]}], "meta": "Checked on the live URL after the deploy."};
var host = document.createElement('div');
host.setAttribute('data-upgrade-badge','1');
host.style.cssText = 'position:fixed;z-index:2147483000;inset-inline-start:12px;bottom:12px;';
var root = host.attachShadow({mode:'open'});
var css = ''
+'*{box-sizing:border-box;font-family:inherit}'
+'.pill{display:inline-flex;align-items:center;gap:6px;background:#0f766e;color:#fff;border:0;border-radius:999px;padding:7px 12px;font:600 12px/1 "Segoe UI",Tahoma,Arial,sans-serif;cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.18);opacity:.92}'
+'.pill:hover,.pill:focus-visible{opacity:1;outline:2px solid #fff;outline-offset:2px}'
+'.pill .dot{width:6px;height:6px;border-radius:50%;background:#5eead4}'
+'.wrap{position:fixed;inset:0;background:rgba(10,20,25,.45);display:none}'
+'.wrap[data-open="1"]{display:block}'
+'.panel{position:fixed;inset-inline:0;bottom:0;max-height:78vh;overflow:auto;background:#fff;color:#14232b;border-radius:14px 14px 0 0;padding:16px 16px calc(16px + env(safe-area-inset-bottom));box-shadow:0 -6px 30px rgba(0,0,0,.25);font:14px/1.6 "Segoe UI",Tahoma,Arial,sans-serif;direction:ltr;text-align:left}'
+'.panel h4{margin:0 0 2px;font-size:15px}'
+'.panel .sub{color:#52636d;font-size:12px;margin:0 0 10px}'
+'.panel .axis{border-top:1px solid #e6edf1;padding:9px 0 4px}'
+'.panel .axis b{display:block;font-size:13px;color:#0f766e;margin-bottom:2px}'
+'.panel ul{margin:2px 0 0;padding-inline-start:18px;font-size:12.5px;color:#243642}'
+'.panel li{margin:2px 0}'
+'.panel .close{position:absolute;inset-inline-end:12px;top:12px;background:#eef3f6;border:0;border-radius:8px;width:30px;height:30px;font-size:16px;line-height:1;cursor:pointer;color:#14232b}'
+'.panel .meta{margin-top:10px;font-size:11.5px;color:#52636d}'
+'@media(min-width:640px){.panel{inset-inline:auto;inset-inline-start:50%;transform:translateX(-50%);width:min(560px,92vw);border-radius:14px;bottom:16px}}';
var style = document.createElement('style'); style.textContent = css;
var btn = document.createElement('button');
btn.className='pill'; btn.type='button';
btn.setAttribute('aria-haspopup','dialog');
btn.innerHTML = '<span class="dot"></span>v3 &middot; <span id="testcount">tests</span> &middot; what changed';
// the count comes from the status endpoint, which CI writes from the real run: a typed number is how
// a badge ends up disagreeing with the app, the repo and a CV
fetch('/api/status', {cache:'no-store'}).then(function(r){ return r.json(); }).then(function(d){
  var t = (d && d.tests && d.tests.total) || (d && d.ci && d.ci.tests && d.ci.tests.total);
  // the badge lives in this component's shadow root, so document.getElementById cannot see it
  var el = btn.querySelector('#testcount');
  if (el && typeof t === 'number') el.textContent = t + ' tests';
}).catch(function(){});
var wrap = document.createElement('div'); wrap.className='wrap';
var panel = document.createElement('div'); panel.className='panel'; panel.setAttribute('role','dialog'); panel.setAttribute('aria-modal','true');
var axes = CFG.axes.map(function(a){ return '<div class="axis"><b>'+a.title+'</b><ul>'+a.points.map(function(p){return '<li>'+p+'</li>';}).join('')+'</ul></div>'; }).join('');
panel.innerHTML = '<button class="close" aria-label="Close">&times;</button><h4>'+CFG.title+'</h4><p class="sub">'+CFG.sub+'</p>'+axes+'<p class="meta">'+CFG.meta+'</p>';
wrap.appendChild(panel); root.appendChild(style); root.appendChild(btn); root.appendChild(wrap);
function open(){ wrap.setAttribute('data-open','1'); panel.querySelector('.close').focus(); }
function close(){ wrap.removeAttribute('data-open'); btn.focus(); }
btn.addEventListener('click', open);
panel.querySelector('.close').addEventListener('click', close);
wrap.addEventListener('click', function(e){ if (e.target === wrap) close(); });
document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && wrap.getAttribute('data-open') === '1') close(); });
(document.body || document.documentElement).appendChild(host);
})();</script>'''
FOOTER_BADGE = r"""<div id="footer-badge" hidden style="text-align:center;font-size:12px;line-height:1.5;color:#52636d;padding:16px 12px 20px;font-family:'Segoe UI',Tahoma,Arial,sans-serif"></div>
<script id="footer-badge-script">(function(){var e=document.getElementById('footer-badge');if(!e)return;
function put(s){if(!s)return false;var t=s.tests&&typeof s.tests.total==='number'?s.tests.total:null;var c=s.coverage?(s.coverage.lines!=null?s.coverage.lines:s.coverage.statements):null;if(t==null&&c==null)return false;var p=[];if(t!=null)p.push(t+' tests');if(c!=null)p.push(c+'% coverage');e.textContent=p.join(' \u00b7 ');e.hidden=false;return true;}
fetch('/status.json',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(s){if(put(s))return;throw 0;}).catch(function(){fetch('/api/status',{cache:'no-store'}).then(function(r){return r.ok?r.json():null;}).then(function(s){put(s);}).catch(function(){});});})();</script>"""
PAGE = PAGE.replace('</body>', UPGRADE_BADGE + '</body>')
PAGE = PAGE.replace('</body>', FOOTER_BADGE + '</body>')
