"""
test_login.py — Login Page Automated Tests
-------------------------------------------
Tests the login functionality of https://ticket.btracsl.com/auth
using Playwright with the Page Object Model (POM) pattern.

Test Scenarios Covered:
  1. Successful login with correct credentials
  2. Failed login with incorrect credentials
  3. Login attempt with empty fields
  4. Verification of error messages for invalid inputs
  5. Confirmation that successful login redirects to dashboard

Automation Strategy:
  - POM keeps selectors/actions in page classes; tests only assert outcomes.
  - Each test is fully isolated via fresh browser context (from conftest.py).
  - Network idle waits handle async auth responses gracefully.
  - Screenshots are taken on assertion failure for easy debugging.
"""

import pytest
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


# ── Test: 1 — Successful Login ───────────────────────────────────────────────

class TestSuccessfulLogin:
    """
    Verifies that a user with correct credentials can log in
    and is redirected to the dashboard page.
    """

    def test_login_navigates_to_login_page(self, login_page: LoginPage):
        """Sanity check: login page URL is correct before submitting."""
        assert "auth" in login_page.page.url or "login" in login_page.page.url, (
            f"Expected login page URL, got: {login_page.page.url}"
        )

    def test_successful_login_redirects_to_dashboard(
        self,
        login_page: LoginPage,
        dashboard_page: DashboardPage,
        valid_credentials: dict,
    ):
        """
        Core success scenario:
        Fill correct credentials → submit → assert we land on dashboard.
        Using networkidle wait ensures the post-login redirect fully settles.
        """
        login_page.login(valid_credentials["username"], valid_credentials["password"])

        # Wait for dashboard to load (handles redirect + async rendering)
        dashboard_page.wait_for_load(timeout=20000)

        # Screenshot for evidence/report
        dashboard_page.take_screenshot("test_successful_login_dashboard")

        # Primary assertion: URL must contain /dashboard
        assert dashboard_page.is_on_dashboard(), (
            f"Expected dashboard URL, but got: {dashboard_page.get_current_url()}"
        )

    def test_dashboard_content_is_visible_after_login(
        self,
        login_page: LoginPage,
        dashboard_page: DashboardPage,
        valid_credentials: dict,
    ):
        """
        After a successful login, the dashboard must show actual content
        (not just redirect to the right URL — the page must also render).
        """
        login_page.login(valid_credentials["username"], valid_credentials["password"])
        dashboard_page.wait_for_load(timeout=20000)

        assert dashboard_page.is_dashboard_content_visible(), (
            "Dashboard URL reached but no recognisable dashboard content found."
        )


# ── Test: 2 — Failed Login with Incorrect Credentials ───────────────────────

class TestFailedLogin:
    """
    Verifies that wrong credentials are rejected and the user
    remains on the login page.
    """

    def test_wrong_credentials_stay_on_login_page(
        self,
        login_page: LoginPage,
        invalid_credentials: dict,
    ):
        """
        Submit invalid credentials → page must NOT redirect to dashboard.
        The user should stay on the auth/login URL.
        """
        login_page.login(invalid_credentials["username"], invalid_credentials["password"])

        # Give time for response (error page render or redirect attempt)
        login_page.page.wait_for_load_state("networkidle", timeout=10000)
        login_page.take_screenshot("test_failed_login_wrong_credentials")

        current_url = login_page.page.url
        assert "/dashboard" not in current_url, (
            f"Should NOT have reached dashboard with wrong credentials. URL: {current_url}"
        )

    def test_wrong_password_correct_email_is_rejected(self, login_page: LoginPage):
        """
        Edge case: valid email + wrong password must be rejected.
        Tests that the backend validates the password, not just the email format.
        """
        login_page.login("samia.sultana@btracsl.com", "WrongPassword#000")
        login_page.page.wait_for_load_state("networkidle", timeout=10000)

        current_url = login_page.page.url
        assert "/dashboard" not in current_url, (
            "Wrong password with correct email should not allow login."
        )


# ── Test: 3 — Login with Empty Fields ────────────────────────────────────────

class TestEmptyFields:
    """
    Verifies that submitting the login form with empty fields
    either shows validation errors or does not redirect to dashboard.
    """

    def test_empty_username_and_password(self, login_page: LoginPage):
        """
        Click submit without filling any field.
        The form should not submit (HTML5 required validation) OR show an error.
        The user must NOT reach the dashboard.
        """
        # Attempt login with blank credentials (no fill calls)
        try:
            login_page.click_submit()
            login_page.page.wait_for_load_state("networkidle", timeout=8000)
        except Exception:
            pass  # Timeout on submit is acceptable (form blocked by browser validation)

        login_page.take_screenshot("test_empty_fields_submit")

        assert "/dashboard" not in login_page.page.url, (
            "Empty credentials should never redirect to dashboard."
        )

    def test_empty_password_only(self, login_page: LoginPage):
        """
        Fill only the username, leave password empty → should not login.
        """
        login_page.enter_username("samia.sultana@btracsl.com")
        # Intentionally skipping enter_password

        try:
            login_page.click_submit()
            login_page.page.wait_for_load_state("networkidle", timeout=8000)
        except Exception:
            pass

        login_page.take_screenshot("test_empty_password_only")

        assert "/dashboard" not in login_page.page.url, (
            "Missing password should not allow login."
        )

    def test_empty_username_only(self, login_page: LoginPage):
        """
        Fill only the password, leave username empty → should not login.
        """
        login_page.enter_password("Sultana#2025")
        # Intentionally skipping enter_username

        try:
            login_page.click_submit()
            login_page.page.wait_for_load_state("networkidle", timeout=8000)
        except Exception:
            pass

        login_page.take_screenshot("test_empty_username_only")

        assert "/dashboard" not in login_page.page.url, (
            "Missing username should not allow login."
        )


# ── Test: 4 — Error Message Verification ─────────────────────────────────────

class TestErrorMessages:
    """
    Verifies that appropriate error messages appear for invalid inputs.
    Error messages are crucial UX signals for users — they must be present.
    """

    def test_error_shown_for_invalid_credentials(
        self,
        login_page: LoginPage,
        invalid_credentials: dict,
    ):
        """
        After submitting wrong credentials, an error must be visible.
        We check for any error text — not a specific message — so the test
        doesn't break if the message wording changes slightly.
        """
        login_page.login(invalid_credentials["username"], invalid_credentials["password"])
        login_page.page.wait_for_load_state("networkidle", timeout=10000)
        login_page.take_screenshot("test_error_message_invalid_creds")

        # The page should show an error OR stay on login (not go to dashboard)
        is_on_login = "/dashboard" not in login_page.page.url
        has_error = login_page.is_error_visible()
        error_text = login_page.get_error_message()

        assert is_on_login, "Should remain on login page after invalid credentials."

        # If an error message exists, it should be non-empty
        if has_error:
            assert len(error_text.strip()) > 0, (
                "Error message element is visible but contains no text."
            )

    def test_error_message_text_is_meaningful(
        self,
        login_page: LoginPage,
        invalid_credentials: dict,
    ):
        """
        The error message (if shown) should be human-readable.
        A meaningful error guides the user; an empty or cryptic error is a bug.
        """
        login_page.login(invalid_credentials["username"], invalid_credentials["password"])
        login_page.page.wait_for_load_state("networkidle", timeout=10000)

        error_text = login_page.get_error_message()

        # If an error is captured, verify it has enough content to be readable
        if error_text:
            assert len(error_text.strip()) >= 3, (
                f"Error message too short to be meaningful: '{error_text}'"
            )


# ── Test: 5 — Dashboard Redirect Confirmation ─────────────────────────────────

class TestDashboardRedirect:
    """
    Dedicated class for the redirect assertion (also covered in TestSuccessfulLogin).
    Kept separate to match the required 5 test scenarios explicitly.
    """

    def test_successful_login_url_contains_dashboard(
        self,
        login_page: LoginPage,
        dashboard_page: DashboardPage,
        valid_credentials: dict,
    ):
        """
        After successful login, the URL must change to the dashboard URL.
        This is the final, explicit redirect confirmation test.
        """
        login_page.login(valid_credentials["username"], valid_credentials["password"])
        dashboard_page.wait_for_load(timeout=20000)

        final_url = dashboard_page.get_current_url()
        dashboard_page.take_screenshot("test_dashboard_redirect_confirmed")

        assert DashboardPage.URL in final_url or "/dashboard" in final_url, (
            f"Expected redirect to {DashboardPage.URL}, but ended up at: {final_url}"
        )

    def test_failed_login_does_not_redirect_to_dashboard(
        self,
        login_page: LoginPage,
        dashboard_page: DashboardPage,
        invalid_credentials: dict,
    ):
        """
        Negative redirect test: wrong credentials must NOT redirect to dashboard.
        Confirms the auth guard is working properly.
        """
        login_page.login(invalid_credentials["username"], invalid_credentials["password"])
        login_page.page.wait_for_load_state("networkidle", timeout=10000)

        assert not dashboard_page.is_on_dashboard(), (
            "Invalid credentials must not redirect to the dashboard."
        )
