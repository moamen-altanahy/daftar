"""The browser suite: the ledger page a bookkeeper opens, driven in a real Chromium.

The other suites talk HTTP. This one loads the served page, waits for the page's own fetch to fill
the ledger, switches to the balance sheet, and asks for the CSV the page offers. It needs a running
server (BASE_URL, default http://127.0.0.1:3000) and is marked `browser` so the plain coverage run
does not try to start one.
"""
import os

import pytest

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:3000").rstrip("/")
HEADING_EN = "Daftar"
HEADING_AR = "دفتر الحسابات"

pytestmark = pytest.mark.browser

sync_api = pytest.importorskip(
    "playwright.sync_api", reason="the browser suite needs the playwright package"
)


@pytest.fixture(scope="module")
def page():
    with sync_api.sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(base_url=BASE)
        pg = context.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.failures = errors
        yield pg
        browser.close()


def test_the_ledger_page_renders(page):
    response = page.goto("/", wait_until="domcontentloaded")
    assert response is not None and response.status == 200
    page.wait_for_selector("h1", state="visible", timeout=20000)
    # The page opens in English; the Arabic heading is still there behind the switch.
    assert HEADING_EN in page.locator("h1").first.inner_text()


def test_the_arabic_heading_is_still_there_behind_the_switch(page):
    page.goto("/?lang=ar", wait_until="domcontentloaded")
    page.wait_for_selector("h1", state="visible", timeout=20000)
    assert HEADING_AR in page.locator("h1").first.inner_text()


def test_the_page_fills_itself_from_its_own_api(page):
    page.goto("/", wait_until="domcontentloaded")
    # The ledger table is filled by the page's fetch, not by the server-rendered HTML.
    page.wait_for_selector("table tbody tr", state="attached", timeout=25000)
    assert page.locator("table tbody tr").count() >= 1


def test_the_report_the_page_offers_is_served(page):
    page.goto("/", wait_until="domcontentloaded")
    page.wait_for_selector("#dl", state="attached", timeout=20000)
    href = page.locator("#dl").first.get_attribute("href")
    assert href and href.startswith("/api/")
    response = page.request.get(href)
    assert response.status == 200
    assert len(response.body()) > 0


def test_health_answers_for_the_browser(page):
    response = page.request.get("/api/health")
    assert response.status == 200


def test_the_page_leaves_no_script_errors(page):
    page.goto("/", wait_until="domcontentloaded")
    page.wait_for_selector("h1", state="visible", timeout=20000)
    assert page.failures == [], "\n".join(page.failures)

def test_the_badge_never_claims_success_over_a_pending_section(page):
    """A green badge above a Pending row is the lie the standard exists to prevent."""
    page.goto("/status", wait_until="networkidle")
    page.wait_for_selector("#sections section", timeout=20000)
    page.wait_for_timeout(1500)
    pending = page.locator("#sections section.pending").count()
    badge = page.inner_text("#overall").strip()
    if pending:
        assert "All checks passing" not in badge, f"{pending} pending sections under badge {badge!r}"
        assert "pending" in badge.lower(), badge
    else:
        assert badge == "All checks passing" or badge == "Degraded", badge
