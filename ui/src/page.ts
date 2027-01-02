/* The ledger page's client script, in TypeScript.
 *
 * Compiled to ui/dist/page.js by `npm run build` and inlined into the page by app/ui.py, so the
 * browser runs this file's output and nothing else. The payload shapes below are the ones
 * /api/summary, /api/invoices, /api/reports, /api/entries and /api/health return on this
 * deployment, so a change on either side breaks the typecheck instead of the page.
 */

interface Window {
  __numLocale?: string;
  _t?: number;
}

interface Kpis {
  orders: number;
  revenue: number;
  gross_profit: number;
  gross_margin: number;
  net_profit: number;
  cash: number;
  receivables: number;
  settled_orders: number;
}

interface MonthRow { month: string; revenue: number; profit: number }
interface CategoryRow { category: string; orders: number; revenue: number; cogs: number; profit: number; margin: number }

interface SummaryPayload {
  month: string;
  kpis: Kpis;
  months: MonthRow[];
  categories: CategoryRow[];
}

interface InvoiceRow {
  order_id: number | string;
  order_date: string;
  category?: string | null;
  market?: string | null;
  qty?: number | null;
  revenue: number;
  cogs: number;
  profit: number;
  margin: number;
}

interface InvoicesPayload { total: number; offset: number; limit: number; rows: InvoiceRow[] }

interface Account { code: string; name_ar: string; name_en: string; type: string }
interface TrialRow { code: string; name_ar: string; debit: number; credit: number; balance: number }
interface TrialBalance { rows: TrialRow[]; total_debit: number; total_credit: number; balanced: boolean }
interface Pnl { revenue: number; cogs: number; gross_profit: number; gross_margin: number; expenses: number; net_profit: number; net_margin: number }
interface BalanceSheet {
  cash: number;
  receivables: number;
  assets: number;
  payables: number;
  retained_earnings: number;
  liabilities_and_equity: number;
  balanced: boolean;
}
interface ReportsPayload { month: string; trial_balance: TrialBalance; pnl: Pnl; balance_sheet: BalanceSheet; accounts: Account[] }

interface EntryLine { account_code: string; debit: number; credit: number }
interface EntryRow { id: number | string; entry_date: string; memo?: string | null; lines: EntryLine[]; total: number }
interface EntriesPayload { rows: EntryRow[] }
interface PostedEntry { total_debit: number; detail?: string[] | string }
interface HealthPayload { invoices: number; first_day: string; last_day: string }

type Tab = "overview" | "invoices" | "reports" | "entries";

const state = {
  month: "",
  tab: "overview" as Tab,
  offset: 0,
  limit: 40,
  cat: "",
  q: "",
  accounts: [] as Account[],
};

/* Digits follow the language: English reads Western digits, Arabic reads Arabic-Indic ones. */
const NUM_LOCALE = (): string => window.__numLocale || "en-US";
const money = (n: number | null | undefined): string => (n || 0).toLocaleString(NUM_LOCALE(), { maximumFractionDigits: 0 });
const money2 = (n: number | null | undefined): string =>
  (n || 0).toLocaleString(NUM_LOCALE(), { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const ENTITIES: Record<string, string> = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" };
const esc = (s: unknown): string => String(s === null || s === undefined ? "" : s).replace(/[&<>"]/g, (c: string) => ENTITIES[c]);

function q<T extends Element>(selector: string): T {
  const node = document.querySelector(selector);
  if (node === null) throw new Error("the page is missing " + selector);
  return node as unknown as T;
}

function toast(msg: string): void {
  const t = q<HTMLElement>("#toast div");
  t.textContent = msg;
  t.classList.add("on");
  setTimeout(() => t.classList.remove("on"), 2600);
}

function qs(): string {
  const p = new URLSearchParams();
  if (state.month) p.set("month", state.month);
  return p.toString();
}

async function loadOverview(): Promise<void> {
  const d = (await (await fetch("/api/summary?" + qs())).json()) as SummaryPayload;
  const k = d.kpis;
  q<HTMLElement>("#kpis").innerHTML = [
    ["عدد الفواتير", money(k.orders), "طلب حقيقي في الفترة"],
    ["الإيراد", money(k.revenue), "دولار"],
    ["مجمل الربح", money(k.gross_profit), "هامش " + k.gross_margin + "%"],
    ["النقدية", money(k.cash), "المدينون " + money(k.receivables)],
  ]
    .map(function (row) {
      return '<div class="card"><div class="k">' + row[0] + '</div><div class="v">' + row[1] + '</div><div class="s">' + row[2] + "</div></div>";
    })
    .join("");
  const max = Math.max.apply(null, d.months.map(function (m) { return m.revenue; }).concat([1]));
  q<HTMLElement>("#chart").innerHTML = d.months
    .map(function (m: MonthRow) {
      return (
        '<div style="height:' + Math.max(4, (m.revenue / max) * 100) + '%" title="' + m.month + ": إيراد " + money(m.revenue) + " / ربح " + money(m.profit) + '"><span>' + m.month.slice(5) + "</span></div>"
      );
    })
    .join("");
  q<HTMLElement>("#cats").innerHTML =
    "<tr><th>القسم</th><th>فواتير</th><th>الإيراد</th><th>تكلفة المبيعات</th><th>الربح</th><th>الهامش</th></tr>" +
    d.categories
      .map(function (c: CategoryRow) {
        return "<tr><td>" + esc(c.category) + "</td><td>" + c.orders + "</td><td>" + money(c.revenue) + "</td><td>" + money(c.cogs) + "</td><td>" + money(c.profit) + "</td><td>" + c.margin + "%</td></tr>";
      })
      .join("");
  q<HTMLElement>("#scope").textContent = d.month === "all" ? "كل الفترة" : d.month;
  const sel = q<HTMLSelectElement>("#month");
  if (sel.options.length <= 1) {
    d.months.forEach(function (m: MonthRow) {
      const o = document.createElement("option");
      o.value = m.month;
      o.textContent = m.month;
      sel.appendChild(o);
    });
    const cs = q<HTMLSelectElement>("#cat");
    d.categories.forEach(function (c: CategoryRow) {
      const o = document.createElement("option");
      o.value = c.category;
      o.textContent = c.category;
      cs.appendChild(o);
    });
  }
}

async function loadInvoices(): Promise<void> {
  const p = new URLSearchParams(qs());
  p.set("offset", String(state.offset));
  p.set("limit", String(state.limit));
  if (state.cat) p.set("category", state.cat);
  if (state.q) p.set("q", state.q);
  const d = (await (await fetch("/api/invoices?" + p.toString())).json()) as InvoicesPayload;
  q<HTMLElement>("#inv").innerHTML =
    "<tr><th>رقم الطلب</th><th>التاريخ</th><th>القسم</th><th>السوق</th><th>الكمية</th><th>الإيراد</th><th>تكلفة</th><th>الربح</th><th>الهامش</th></tr>" +
    d.rows
      .map(function (r: InvoiceRow) {
        return (
          "<tr><td data-raw>" + esc(r.order_id) + "</td><td>" + esc(r.order_date) + "</td><td data-raw>" + esc(r.category) + "</td><td data-raw>" + esc(r.market) + "</td><td>" + (r.qty ?? "") + "</td><td>" + money(r.revenue) + "</td><td>" + money(r.cogs) + "</td><td>" + money(r.profit) + "</td><td>" + r.margin + "%</td></tr>"
        );
      })
      .join("");
  q<HTMLElement>("#pageinfo").textContent = d.offset + 1 + "–" + Math.min(d.offset + d.limit, d.total) + " من " + d.total;
  q<HTMLButtonElement>("#prev").disabled = d.offset === 0;
  q<HTMLButtonElement>("#next").disabled = d.offset + d.limit >= d.total;
}

async function loadReports(): Promise<void> {
  const d = (await (await fetch("/api/reports?" + qs())).json()) as ReportsPayload;
  state.accounts = d.accounts;
  q<HTMLAnchorElement>("#dl").href = "/api/reports.csv?" + qs();
  const tb = d.trial_balance;
  q<HTMLElement>("#tb").innerHTML =
    "<tr><th>الحساب</th><th>مدين</th><th>دائن</th><th>الرصيد</th></tr>" +
    tb.rows
      .map(function (r: TrialRow) {
        return "<tr><td>" + esc(r.code) + " — " + esc(r.name_ar) + "</td><td>" + money2(r.debit) + "</td><td>" + money2(r.credit) + "</td><td>" + money2(r.balance) + "</td></tr>";
      })
      .join("") +
    "<tr><th>الإجمالي</th><th>" + money2(tb.total_debit) + "</th><th>" + money2(tb.total_credit) + '</th><th class="' + (tb.balanced ? "ok" : "bad") + '">' + (tb.balanced ? "متوازن" : "غير متوازن") + "</th></tr>";
  q<HTMLElement>("#tbinfo").textContent = tb.balanced
    ? "مجموع المدين يساوي مجموع الدائن، وهذا اختبار آلي على كل قيد في الدفتر."
    : "تحذير: الدفتر غير متوازن.";
  const p = d.pnl;
  q<HTMLElement>("#pnl").innerHTML =
    "<tr><th>البند</th><th>القيمة</th></tr>" +
    "<tr><td>الإيراد</td><td>" + money2(p.revenue) + "</td></tr>" +
    "<tr><td>تكلفة المبيعات</td><td>" + money2(p.cogs) + "</td></tr>" +
    "<tr><td>مجمل الربح</td><td>" + money2(p.gross_profit) + " (" + p.gross_margin + "%)</td></tr>" +
    "<tr><td>مصروفات تشغيل</td><td>" + money2(p.expenses) + "</td></tr>" +
    "<tr><th>صافي الربح</th><th>" + money2(p.net_profit) + " (" + p.net_margin + "%)</th></tr>";
  const b = d.balance_sheet;
  q<HTMLElement>("#bs").innerHTML =
    "<tr><th>البند</th><th>القيمة</th></tr>" +
    "<tr><td>النقدية</td><td>" + money2(b.cash) + "</td></tr>" +
    "<tr><td>العملاء (مدينون)</td><td>" + money2(b.receivables) + "</td></tr>" +
    "<tr><td>إجمالي الأصول</td><td>" + money2(b.assets) + "</td></tr>" +
    "<tr><td>الموردون (دائنون)</td><td>" + money2(b.payables) + "</td></tr>" +
    "<tr><td>رأس المال والأرباح المحتجزة</td><td>" + money2(b.retained_earnings) + "</td></tr>" +
    '<tr><th>الالتزامات وحقوق الملكية</th><th class="' + (b.balanced ? "ok" : "bad") + '">' + money2(b.liabilities_and_equity) + "</th></tr>";
}

function addEntryLine(code?: string, debit?: number, credit?: number): void {
  const row = document.createElement("div");
  row.className = "entry-line";
  row.innerHTML =
    "<select>" +
    state.accounts
      .map(function (a: Account) {
        return '<option value="' + a.code + '"' + (a.code === (code || "") ? " selected" : "") + ">" + a.code + " — " + esc(a.name_ar) + "</option>";
      })
      .join("") +
    "</select>" +
    '<input type="number" step="0.01" placeholder="مدين" value="' + (debit || "") + '">' +
    '<input type="number" step="0.01" placeholder="دائن" value="' + (credit || "") + '">' +
    '<button class="ghost" type="button">حذف</button>';
  q<HTMLButtonElement>("#elines").appendChild(row);
  row.querySelector("button")!.onclick = function () {
    row.remove();
    recalc();
  };
  row.querySelectorAll("input").forEach(function (i) {
    i.addEventListener("input", recalc);
  });
  recalc();
}

function readEntry(): EntryLine[] {
  return Array.prototype.map.call(document.querySelectorAll("#elines .entry-line"), function (row: Element) {
    const sel = row.querySelector("select") as HTMLSelectElement;
    const inputs = row.querySelectorAll("input");
    return {
      account_code: sel.value,
      debit: parseFloat(inputs[0].value || "0"),
      credit: parseFloat(inputs[1].value || "0"),
    };
  }) as EntryLine[];
}

function recalc(): void {
  const lines = readEntry();
  const d = lines.reduce(function (s, l) { return s + (l.debit || 0); }, 0);
  const c = lines.reduce(function (s, l) { return s + (l.credit || 0); }, 0);
  const el = q<HTMLElement>("#ebal");
  el.textContent = "مدين " + money2(d) + " — دائن " + money2(c) + " " + (Math.abs(d - c) < 0.005 && d > 0 ? "✓ متوازن" : "✗ غير متوازن");
  el.className = Math.abs(d - c) < 0.005 && d > 0 ? "muted ok" : "muted bad";
}

async function loadEntries(): Promise<void> {
  if (!state.accounts.length) {
    const r = (await (await fetch("/api/reports")).json()) as ReportsPayload;
    state.accounts = r.accounts;
  }
  if (!document.querySelector("#elines .entry-line")) {
    addEntryLine("6100");
    addEntryLine("1000");
  }
  const d = (await (await fetch("/api/entries?" + qs())).json()) as EntriesPayload;
  q<HTMLElement>("#elist").innerHTML =
    "<tr><th>التاريخ</th><th>البيان</th><th>الأسطر</th><th>الإجمالي</th></tr>" +
    (d.rows.length
      ? d.rows
          .map(function (e: EntryRow) {
            return (
              "<tr><td>" + esc(e.entry_date) + "</td><td data-raw>" + esc(e.memo) + "</td><td>" +
              e.lines
                .map(function (l: EntryLine) {
                  return l.account_code + " " + (l.debit ? "مدين " + money2(l.debit) : "دائن " + money2(l.credit));
                })
                .join(" · ") +
              "</td><td>" + money2(e.total) + "</td></tr>"
            );
          })
          .join("")
      : "<tr><td colspan='4' class='muted'>لا قيود يدوية في هذه الفترة بعد.</td></tr>");
}

document.querySelectorAll<HTMLButtonElement>(".tabs button").forEach(function (b) {
  b.onclick = function () {
    document.querySelectorAll<HTMLButtonElement>(".tabs button").forEach(function (x) {
      x.classList.remove("on");
    });
    b.classList.add("on");
    state.tab = (b.dataset.tab ?? "overview") as Tab;
    (["overview", "invoices", "reports", "entries"] as Tab[]).forEach(function (t) {
      q<HTMLElement>("#tab-" + t).classList.toggle("hide", t !== state.tab);
    });
    if (state.tab === "invoices") void loadInvoices();
    if (state.tab === "reports") void loadReports();
    if (state.tab === "entries") void loadEntries();
  };
});

q<HTMLSelectElement>("#month").onchange = function (e: Event) {
  state.month = (e.target as HTMLSelectElement).value;
  state.offset = 0;
  void loadOverview();
  if (state.tab === "invoices") void loadInvoices();
  if (state.tab === "reports") void loadReports();
  if (state.tab === "entries") void loadEntries();
};
q<HTMLSelectElement>("#cat").onchange = function (e: Event) {
  state.cat = (e.target as HTMLSelectElement).value;
  state.offset = 0;
  void loadInvoices();
};
q<HTMLInputElement>("#q").oninput = function (e: Event) {
  clearTimeout(window._t);
  window._t = setTimeout(function () {
    state.q = (e.target as HTMLInputElement).value;
    state.offset = 0;
    void loadInvoices();
  }, 300);
};
q<HTMLButtonElement>("#prev").onclick = function () {
  state.offset = Math.max(0, state.offset - state.limit);
  void loadInvoices();
};
q<HTMLButtonElement>("#next").onclick = function () {
  state.offset += state.limit;
  void loadInvoices();
};
q<HTMLButtonElement>("#refresh").onclick = function () {
  void loadOverview();
  toast("تم التحديث");
};
q<HTMLButtonElement>("#addline").onclick = function () {
  addEntryLine();
};
q<HTMLButtonElement>("#post").onclick = async function () {
  const body = {
    entry_date: q<HTMLInputElement>("#edate").value,
    memo: q<HTMLInputElement>("#ememo").value,
    lines: readEntry(),
  };
  if (!body.entry_date) {
    toast("اختر التاريخ أولاً");
    return;
  }
  const r = await fetch("/api/entries", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const d = (await r.json()) as PostedEntry;
  if (!r.ok) {
    const detail = d.detail;
    toast((Array.isArray(detail) ? detail : detail ? [detail] : ["تعذر ترحيل القيد"]).join(" · "));
    return;
  }
  toast("تم ترحيل القيد بمبلغ " + money2(d.total_debit));
  q<HTMLInputElement>("#ememo").value = "";
  q<HTMLElement>("#elines").innerHTML = "";
  addEntryLine("6100");
  addEntryLine("1000");
  void loadEntries();
  void loadOverview();
};

fetch("/api/health")
  .then(function (r) { return r.json(); })
  .then(function (h: HealthPayload) {
    q<HTMLElement>("#src").textContent = "DataCo Smart Supply Chain (Mendeley Data) — " + h.invoices.toLocaleString() + " فاتورة من " + h.first_day + " إلى " + h.last_day;
  });

q<HTMLInputElement>("#edate").value = new Date().toISOString().slice(0, 10);
void loadOverview();
