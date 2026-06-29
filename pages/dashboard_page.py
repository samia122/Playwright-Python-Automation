"""
Dashboard Page Object Model (POM)
-----------------------------------
Encapsulates all interactions and assertions for the dashboard page.
Kept separate from LoginPage so each page has a single responsibility.
"""

from playwright.sync_api import Page, expect


class DashboardPage:
    """
    Represents the Dashboard page at https://ticket.btracsl.com/dashboard
    Used to verify that a successful login redirects here correctly.
    """

    URL = "https://ticket.btracsl.com/dashboard"

    def __init__(self, page: Page):
        self.page = page

        # --- Locators ---
        # Dashboard typically has a header/nav or a greeting element
        self.dashboard_heading = page.locator(
            "h1, h2, [class*='dashboard'], [class*='header'], nav"
        )
        # Logout or profile menu — strong signal we're on the dashboard
        self.logout_or_profile = page.locator(
            "text=/logout|sign out|profile|account/i, [class*='avatar'], [class*='user']"
        )
        # A broader content container — fallback presence check
        self.main_content = page.locator("main, [class*='content'], [class*='main']")

    def wait_for_load(self, timeout: int = 15000):
        """
        Wait for the dashboard to fully load after redirect.
        Uses URL check + networkidle to confirm the page settled.
        """
        self.page.wait_for_url(f"**{self.URL.split('btracsl.com')[1]}**", timeout=timeout)
        self.page.wait_for_load_state("networkidle", timeout=timeout)

    def is_on_dashboard(self) -> bool:
        """
        Return True if the current URL matches the dashboard URL.
        This is the primary assertion for redirect verification.
        """
        return self.URL in self.page.url or "/dashboard" in self.page.url

    def get_current_url(self) -> str:
        """Return the browser's current URL for assertions."""
        return self.page.url

    def is_dashboard_content_visible(self) -> bool:
        """
        Return True if at least one recognizable dashboard element is visible.
        Provides a content-level check beyond just the URL.
        """
        return (
            self.dashboard_heading.first.is_visible()
            or self.main_content.first.is_visible()
            or self.logout_or_profile.first.is_visible()
        )

    def take_screenshot(self, name: str):
        """Save a screenshot to the screenshots/ directory for debugging."""
        self.page.screenshot(path=f"screenshots/{name}.png")
