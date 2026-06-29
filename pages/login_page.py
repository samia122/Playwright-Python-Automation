"""
Login Page Object Model (POM)
-------------------------------
Encapsulates all interactions with the login page.
Using POM keeps test logic separate from page-specific selectors,
making it easier to maintain when the UI changes.
"""

from playwright.sync_api import Page, expect


class LoginPage:
    """
    Represents the Login page at https://ticket.btracsl.com/auth
    All element locators and actions are defined here.
    """

    URL = "https://ticket.btracsl.com/auth"

    def __init__(self, page: Page):
        self.page = page

        # --- Locators ---
        # Using role-based and label-based locators for resilience
        self.username_field = page.get_by_label("Email", exact=False)
        self.password_field = page.get_by_label("Password", exact=False)
        self.submit_button = page.get_by_role("button", name="Login", exact=False)

        # Fallback locators in case labels differ
        self._username_fallback = page.locator("input[type='email'], input[name='email'], input[placeholder*='email' i]")
        self._password_fallback = page.locator("input[type='password']")
        self._submit_fallback = page.locator("button[type='submit']")

        # Error message container (shown on failed login)
        self.error_message = page.locator(".error, .alert-danger, [class*='error'], [class*='alert']")

    def navigate(self):
        """Navigate to the login page and wait for it to be ready."""
        self.page.goto(self.URL)
        # Wait for the page to fully load before interacting
        self.page.wait_for_load_state("networkidle")

    def _get_username_input(self):
        """Return the correct username locator with fallback."""
        try:
            if self.username_field.is_visible(timeout=3000):
                return self.username_field
        except Exception:
            pass
        return self._username_fallback

    def _get_password_input(self):
        """Return the correct password locator with fallback."""
        try:
            if self.password_field.is_visible(timeout=3000):
                return self.password_field
        except Exception:
            pass
        return self._password_fallback

    def _get_submit_btn(self):
        """Return the correct submit locator with fallback."""
        try:
            if self.submit_button.is_visible(timeout=3000):
                return self.submit_button
        except Exception:
            pass
        return self._submit_fallback

    def enter_username(self, username: str):
        """Clear and type username into the username/email field."""
        field = self._get_username_input()
        field.clear()
        field.fill(username)

    def enter_password(self, password: str):
        """Clear and type password into the password field."""
        field = self._get_password_input()
        field.clear()
        field.fill(password)

    def click_submit(self):
        """
        Click the submit/login button and wait for navigation or response.
        We wait for either a navigation event or a network response
        to handle async login processing.
        """
        btn = self._get_submit_btn()
        # Wait for network response after clicking (handles async auth)
        with self.page.expect_response(lambda r: r.url.__contains__("btracsl.com"), timeout=15000):
            btn.click()

    def login(self, username: str, password: str):
        """
        High-level method: fill credentials and submit the form.
        Used in successful and failed login scenarios.
        """
        self.enter_username(username)
        self.enter_password(password)
        self.click_submit()

    def get_error_message(self) -> str:
        """
        Return visible error text after a failed login attempt.
        Waits up to 5 seconds for the error to appear (async rendering).
        """
        try:
            self.error_message.first.wait_for(state="visible", timeout=5000)
            return self.error_message.first.inner_text()
        except Exception:
            # Try any visible text containing 'invalid' or 'incorrect'
            fallback = self.page.locator("text=/invalid|incorrect|failed|wrong/i")
            if fallback.count() > 0:
                return fallback.first.inner_text()
            return ""

    def is_error_visible(self) -> bool:
        """Check whether an error message is currently displayed."""
        return self.error_message.first.is_visible() if self.error_message.count() > 0 else False

    def take_screenshot(self, name: str):
        """Save a screenshot to the screenshots/ directory for debugging."""
        self.page.screenshot(path=f"screenshots/{name}.png")
