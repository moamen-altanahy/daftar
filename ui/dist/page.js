"use strict";
/* The ledger page's client script, in TypeScript.
 *
 * Compiled to ui/dist/page.js by `npm run build` and inlined into the page by app/ui.py, so the
 * browser runs this file's output and nothing else. The payload shapes below are the ones
 * /api/summary, /api/invoices, /api/reports, /api/entries and /api/health return on this
 * deployment, so a change on either side breaks the typecheck instead of the page.
 */
const state = {
    month: "",
    tab: "overview",
    offset: 0,
    limit: 40,
    cat: "",
    q: "",
    accounts: [],
};
/* Digits follow the language: English reads Western digits, Arabic reads Arabic-Indic ones. */
const NUM_LOCALE = () => window.__numLocale || "en-US";
const money = (n) => (n || 0).toLocaleString(NUM_LOCALE(), { maximumFractionDigits: 0 });
const money2 = (n) => (n || 0).toLocaleString(NUM_LOCALE(), { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const ENTITIES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" };
const esc = (s) => String(s === null || s === undefined ? "" : s).replace(/[&<>"]/g, (c) => ENTITIES[c]);
function q(selector) {
    const node = document.querySelector(selector);
    if (node === null)
        throw new Error("the page is missing " + selector);
    return node;
}
function toast(msg) {
    const t = q("#toast div");
    t.textContent = msg;
    t.classList.add("on");
    setTimeout(() => t.classList.remove("on"), 2600);
}
function qs() {
    const p = new URLSearchParams();
    if (state.month)
        p.set("month", state.month);
    return p.toString();
}
async function loadOverview() {
    const d = (await (await fetch("/api/summary?" + qs())).json());
    const k = d.kpis;
    q("#kpis").innerHTML = [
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
    q("#chart").innerHTML = d.months
        .map(function (m) {
        return ('<div style="height:' + Math.max(4, (m.revenue / max) * 100) + '%" title="' + m.month + ": إيراد " + money(m.revenue) + " / ربح " + money(m.profit) + '"><span>' + m.month.slice(5) + "</span></div>");
    })
        .join("");
    q("#cats").innerHTML =
        "<tr><th>القسم</th><th>فواتير</th><th>الإيراد</th><th>تكلفة المبيعات</th><th>الربح</th><th>الهامش</th></tr>" +
            d.categories
                .map(function (c) {
                return "<tr><td>" + esc(c.category) + "</td><td>" + c.orders + "</td><td>" + money(c.revenue) + "</td><td>" + money(c.cogs) + "</td><td>" + money(c.profit) + "</td><td>" + c.margin + "%</td></tr>";
            })
                .join("");
    q("#scope").textContent = d.month === "all" ? "كل الفترة" : d.month;
    const sel = q("#month");
    if (sel.options.length <= 1) {
        d.months.forEach(function (m) {
            const o = document.createElement("option");
            o.value = m.month;
            o.textContent = m.month;
            sel.appendChild(o);
        });
        const cs = q("#cat");
        d.categories.forEach(function (c) {
            const o = document.createElement("option");
            o.value = c.category;
            o.textContent = c.category;
            cs.appendChild(o);
        });
    }
}
async function loadInvoices() {
    const p = new URLSearchParams(qs());
    p.set("offset", String(state.offset));
    p.set("limit", String(state.limit));
    if (state.cat)
        p.set("category", state.cat);
    if (state.q)
        p.set("q", state.q);
    const d = (await (await fetch("/api/invoices?" + p.toString())).json());
    q("#inv").innerHTML =
        "<tr><th>رقم الطلب</th><th>التاريخ</th><th>القسم</th><th>السوق</th><th>الكمية</th><th>الإيراد</th><th>تكلفة</th><th>الربح</th><th>الهامش</th></tr>" +
            d.rows
                .map(function (r) {
                var _a;
                return ("<tr><td data-raw>" + esc(r.order_id) + "</td><td>" + esc(r.order_date) + "</td><td data-raw>" + esc(r.category) + "</td><td data-raw>" + esc(r.market) + "</td><td>" + ((_a = r.qty) !== null && _a !== void 0 ? _a : "") + "</td><td>" + money(r.revenue) + "</td><td>" + money(r.cogs) + "</td><td>" + money(r.profit) + "</td><td>" + r.margin + "%</td></tr>");
            })
                .join("");
    q("#pageinfo").textContent = d.offset + 1 + "–" + Math.min(d.offset + d.limit, d.total) + " من " + d.total;
    q("#prev").disabled = d.offset === 0;
    q("#next").disabled = d.offset + d.limit >= d.total;
}
async function loadReports() {
    const d = (await (await fetch("/api/reports?" + qs())).json());
    state.accounts = d.accounts;
    q("#dl").href = "/api/reports.csv?" + qs();
    const tb = d.trial_balance;
    q("#tb").innerHTML =
        "<tr><th>الحساب</th><th>مدين</th><th>دائن</th><th>الرصيد</th></tr>" +
            tb.rows
                .map(function (r) {
                return "<tr><td>" + esc(r.code) + " — " + esc(r.name_ar) + "</td><td>" + money2(r.debit) + "</td><td>" + money2(r.credit) + "</td><td>" + money2(r.balance) + "</td></tr>";
            })
                .join("") +
            "<tr><th>الإجمالي</th><th>" + money2(tb.total_debit) + "</th><th>" + money2(tb.total_credit) + '</th><th class="' + (tb.balanced ? "ok" : "bad") + '">' + (tb.balanced ? "متوازن" : "غير متوازن") + "</th></tr>";
    q("#tbinfo").textContent = tb.balanced
        ? "مجموع المدين يساوي مجموع الدائن، وهذا اختبار آلي على كل قيد في الدفتر."
        : "تحذير: الدفتر غير متوازن.";
    const p = d.pnl;
    q("#pnl").innerHTML =
        "<tr><th>البند</th><th>القيمة</th></tr>" +
            "<tr><td>الإيراد</td><td>" + money2(p.revenue) + "</td></tr>" +
            "<tr><td>تكلفة المبيعات</td><td>" + money2(p.cogs) + "</td></tr>" +
            "<tr><td>مجمل الربح</td><td>" + money2(p.gross_profit) + " (" + p.gross_margin + "%)</td></tr>" +
            "<tr><td>مصروفات تشغيل</td><td>" + money2(p.expenses) + "</td></tr>" +
            "<tr><th>صافي الربح</th><th>" + money2(p.net_profit) + " (" + p.net_margin + "%)</th></tr>";
    const b = d.balance_sheet;
    q("#bs").innerHTML =
        "<tr><th>البند</th><th>القيمة</th></tr>" +
            "<tr><td>النقدية</td><td>" + money2(b.cash) + "</td></tr>" +
            "<tr><td>العملاء (مدينون)</td><td>" + money2(b.receivables) + "</td></tr>" +
            "<tr><td>إجمالي الأصول</td><td>" + money2(b.assets) + "</td></tr>" +
            "<tr><td>الموردون (دائنون)</td><td>" + money2(b.payables) + "</td></tr>" +
            "<tr><td>رأس المال والأرباح المحتجزة</td><td>" + money2(b.retained_earnings) + "</td></tr>" +
            '<tr><th>الالتزامات وحقوق الملكية</th><th class="' + (b.balanced ? "ok" : "bad") + '">' + money2(b.liabilities_and_equity) + "</th></tr>";
}
function addEntryLine(code, debit, credit) {
    const row = document.createElement("div");
    row.className = "entry-line";
    row.innerHTML =
        "<select>" +
            state.accounts
                .map(function (a) {
                return '<option value="' + a.code + '"' + (a.code === (code || "") ? " selected" : "") + ">" + a.code + " — " + esc(a.name_ar) + "</option>";
            })
                .join("") +
            "</select>" +
            '<input type="number" step="0.01" placeholder="مدين" value="' + (debit || "") + '">' +
            '<input type="number" step="0.01" placeholder="دائن" value="' + (credit || "") + '">' +
            '<button class="ghost" type="button">حذف</button>';
    q("#elines").appendChild(row);
    row.querySelector("button").onclick = function () {
        row.remove();
        recalc();
    };
    row.querySelectorAll("input").forEach(function (i) {
        i.addEventListener("input", recalc);
    });
    recalc();
}
function readEntry() {
    return Array.prototype.map.call(document.querySelectorAll("#elines .entry-line"), function (row) {
        const sel = row.querySelector("select");
        const inputs = row.querySelectorAll("input");
        return {
            account_code: sel.value,
            debit: parseFloat(inputs[0].value || "0"),
            credit: parseFloat(inputs[1].value || "0"),
        };
    });
}
function recalc() {
    const lines = readEntry();
    const d = lines.reduce(function (s, l) { return s + (l.debit || 0); }, 0);
    const c = lines.reduce(function (s, l) { return s + (l.credit || 0); }, 0);
    const el = q("#ebal");
    el.textContent = "مدين " + money2(d) + " — دائن " + money2(c) + " " + (Math.abs(d - c) < 0.005 && d > 0 ? "✓ متوازن" : "✗ غير متوازن");
    el.className = Math.abs(d - c) < 0.005 && d > 0 ? "muted ok" : "muted bad";
}
async function loadEntries() {
    if (!state.accounts.length) {
        const r = (await (await fetch("/api/reports")).json());
        state.accounts = r.accounts;
    }
    if (!document.querySelector("#elines .entry-line")) {
        addEntryLine("6100");
        addEntryLine("1000");
    }
    const d = (await (await fetch("/api/entries?" + qs())).json());
    q("#elist").innerHTML =
        "<tr><th>التاريخ</th><th>البيان</th><th>الأسطر</th><th>الإجمالي</th></tr>" +
            (d.rows.length
                ? d.rows
                    .map(function (e) {
                    return ("<tr><td>" + esc(e.entry_date) + "</td><td data-raw>" + esc(e.memo) + "</td><td>" +
                        e.lines
                            .map(function (l) {
                            return l.account_code + " " + (l.debit ? "مدين " + money2(l.debit) : "دائن " + money2(l.credit));
                        })
                            .join(" · ") +
                        "</td><td>" + money2(e.total) + "</td></tr>");
                })
                    .join("")
                : "<tr><td colspan='4' class='muted'>لا قيود يدوية في هذه الفترة بعد.</td></tr>");
}
document.querySelectorAll(".tabs button").forEach(function (b) {
    b.onclick = function () {
        var _a;
        document.querySelectorAll(".tabs button").forEach(function (x) {
            x.classList.remove("on");
        });
        b.classList.add("on");
        state.tab = ((_a = b.dataset.tab) !== null && _a !== void 0 ? _a : "overview");
        ["overview", "invoices", "reports", "entries"].forEach(function (t) {
            q("#tab-" + t).classList.toggle("hide", t !== state.tab);
        });
        if (state.tab === "invoices")
            void loadInvoices();
        if (state.tab === "reports")
            void loadReports();
        if (state.tab === "entries")
            void loadEntries();
    };
});
q("#month").onchange = function (e) {
    state.month = e.target.value;
    state.offset = 0;
    void loadOverview();
    if (state.tab === "invoices")
        void loadInvoices();
    if (state.tab === "reports")
        void loadReports();
    if (state.tab === "entries")
        void loadEntries();
};
q("#cat").onchange = function (e) {
    state.cat = e.target.value;
    state.offset = 0;
    void loadInvoices();
};
q("#q").oninput = function (e) {
    clearTimeout(window._t);
    window._t = setTimeout(function () {
        state.q = e.target.value;
        state.offset = 0;
        void loadInvoices();
    }, 300);
};
q("#prev").onclick = function () {
    state.offset = Math.max(0, state.offset - state.limit);
    void loadInvoices();
};
q("#next").onclick = function () {
    state.offset += state.limit;
    void loadInvoices();
};
q("#refresh").onclick = function () {
    void loadOverview();
    toast("تم التحديث");
};
q("#addline").onclick = function () {
    addEntryLine();
};
q("#post").onclick = async function () {
    const body = {
        entry_date: q("#edate").value,
        memo: q("#ememo").value,
        lines: readEntry(),
    };
    if (!body.entry_date) {
        toast("اختر التاريخ أولاً");
        return;
    }
    const r = await fetch("/api/entries", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const d = (await r.json());
    if (!r.ok) {
        const detail = d.detail;
        toast((Array.isArray(detail) ? detail : detail ? [detail] : ["تعذر ترحيل القيد"]).join(" · "));
        return;
    }
    toast("تم ترحيل القيد بمبلغ " + money2(d.total_debit));
    q("#ememo").value = "";
    q("#elines").innerHTML = "";
    addEntryLine("6100");
    addEntryLine("1000");
    void loadEntries();
    void loadOverview();
};
fetch("/api/health")
    .then(function (r) { return r.json(); })
    .then(function (h) {
    q("#src").textContent = "DataCo Smart Supply Chain (Mendeley Data) — " + h.invoices.toLocaleString() + " فاتورة من " + h.first_day + " إلى " + h.last_day;
});
q("#edate").value = new Date().toISOString().slice(0, 10);
void loadOverview();
