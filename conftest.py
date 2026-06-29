"""
conftest.py — Pytest Fixtures
-------------------------------
Shared fixtures available to ALL test files automatically.
Using fixtures promotes DRY (Don't Repeat Yourself) principles:
- Browser setup/teardown is handled once here, not in every test.
- Page Object instances are created fresh per test for isolation.
- Screenshots are taken automatically on test failure for debugging.
"""

import os
import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


# ── Credentials & URLs (centralised so they're easy to update) ──────────────

VALID_USERNAME = "samia.sultana@btracsl.com"
VALID_PASSWORD = "Sultana#2025"


# ── Browser lifecycle (session-scoped = one browser per test session) ────────

@pytest.fixture(scope="session")
def browser_instance():
    """
    Launch a single Chromium browser for the entire test session.
    Session scope means startup/shutdown happens once — faster runs.
    """
    with sync_playwright() as pw:
        browser: Browser = pw.chromium.launch(
            headless=True,          # Set False to watch tests run live
            slow_mo=100             # 100ms delay between actions (easier debugging)
        )
        yield browser
        browser.close()


@pytest.fixture(scope="function")
def context(browser_instance: Browser):
    """
    Create a fresh BrowserContext per test function.
    Each context = isolated cookies, storage, and cache → tests don't bleed into each other.
    """
    ctx: BrowserContext = browser_instance.new_context(
        viewport={"width": 1280, "height": 720},
        ignore_https_errors=True,   # Ignore SSL cert issues on test environments
    )
    yield ctx
    ctx.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext):
    """
    Open a new Page (tab) in the isolated context.
    Playwright's Page is the main object for browser interactions.
    """
    p: Page = context.new_page()
    yield p
    p.close()


# ── Page Object fixtures ─────────────────────────────────────────────────────

@pytest.fixture(scope="function")
def login_page(page: Page) -> LoginPage:
    """
    Return a LoginPage instance and navigate to the login URL.
    Every test that needs the login page gets a fresh, pre-navigated instance.
    """
    lp = LoginPage(page)
    lp.navigate()
    return lp


@pytest.fixture(scope="function")
def dashboard_page(page: Page) -> DashboardPage:
    """
    Return a DashboardPage instance (without navigation).
    Navigation to dashboard happens via login — not directly.
    """
    return DashboardPage(page)


# ── Credential fixtures ──────────────────────────────────────────────────────

@pytest.fixture
def valid_credentials():
    """Provide valid login credentials as a dict."""
    return {"username": VALID_USERNAME, "password": VALID_PASSWORD}


@pytest.fixture
def invalid_credentials():
    """Provide deliberately wrong credentials for negative tests."""
    return {"username": "wrong.user@btracsl.com", "password": "WrongPass#999"}


# ── Auto-screenshot on failure ───────────────────────────────────────────────

@pytest.fixture(autouse=True)
def screenshot_on_failure(request, page: Page):
    """
    Automatically capture a screenshot when any test fails.
    'autouse=True' means this runs for every test without explicit use.
    The screenshot is saved to screenshots/<test_name>_FAILED.png.
    """
    yield  # Run the test first
    if request.node.rep_call.failed if hasattr(request.node, "rep_call") else False:
        os.makedirs("screenshots", exist_ok=True)
        test_name = request.node.name.replace(" ", "_")
        page.screenshot(path=f"screenshots/{test_name}_FAILED.png")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to expose test result to fixtures (needed by screenshot_on_failure)."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
