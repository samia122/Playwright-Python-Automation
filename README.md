# Playwright-Python-Automation

Automated login page tests for [ticket.btracsl.com](https://ticket.btracsl.com/auth) using **Playwright** and **pytest** with the **Page Object Model (POM)** architecture.

---

## Project Structure

```
Playwright-Python-Automation/
├── pages/
│   ├── __init__.py
│   ├── login_page.py        # POM: login page selectors & actions
│   └── dashboard_page.py    # POM: dashboard page assertions
├── tests/
│   └── test_login.py        # All 5 test scenarios
├── screenshots/             # Auto-saved on test failure
├── conftest.py              # Shared fixtures (browser, page, credentials)
├── pytest.ini               # Pytest configuration
├── requirements.txt         # Python dependencies
├── .gitignore
└── README.md
```

---

## Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/Playwright-Python-Automation.git
cd Playwright-Python-Automation
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright browsers

```bash
playwright install chromium
```

---

## Running the Tests

### Run all tests

```bash
pytest
```

### Run with detailed output

```bash
pytest -v
```

### Run a specific test class

```bash
pytest tests/test_login.py::TestSuccessfulLogin -v
```

### Run a specific test function

```bash
pytest tests/test_login.py::TestDashboardRedirect::test_successful_login_url_contains_dashboard -v
```

### Run in headed mode (watch the browser)

Open `conftest.py` and change `headless=True` to `headless=False`, then run:

```bash
pytest -v
```

### Generate an HTML report

```bash
pytest --html=reports/report.html --self-contained-html
```

---

## Test Scenarios

| # | Scenario | Class |
|---|----------|-------|
| 1 | Successful login with correct credentials | `TestSuccessfulLogin` |
| 2 | Failed login with incorrect credentials | `TestFailedLogin` |
| 3 | Login attempt with empty fields | `TestEmptyFields` |
| 4 | Verification of error messages for invalid inputs | `TestErrorMessages` |
| 5 | Confirmation that successful login redirects to dashboard | `TestDashboardRedirect` |

---

## Branching Strategy

Each test scenario lives on its own Git branch before being merged into `main`.

| Branch | Content |
|--------|---------|
| `main` | Final merged code — always stable |
| `feature/successful-login` | TestSuccessfulLogin tests |
| `feature/failed-login` | TestFailedLogin tests |
| `feature/empty-fields` | TestEmptyFields tests |
| `feature/error-messages` | TestErrorMessages tests |
| `feature/dashboard-redirect` | TestDashboardRedirect tests |

### Merge flow

```
feature/successful-login ──┐
feature/failed-login ───────┤
feature/empty-fields ───────┼──► main
feature/error-messages ─────┤
feature/dashboard-redirect ─┘
```

---

## Automation Strategy

This project uses **Page Object Model (POM)** to separate page interactions from test logic:

- **`LoginPage`** encapsulates all selectors and actions (fill, click, read error).
- **`DashboardPage`** encapsulates URL and content checks for the post-login page.
- **`conftest.py`** provides shared fixtures: browser setup, page object instances, and credential dictionaries.

**Why these techniques?**

- **Role/label-based locators** (`get_by_label`, `get_by_role`) are more resilient than CSS selectors — they survive minor HTML restructuring.
- **`networkidle` waits** handle async login flows (JWT fetches, session redirects) without arbitrary `sleep()` calls.
- **Fallback locators** make tests resilient to label differences across environments.
- **Autouse screenshot fixture** captures page state on failure automatically — no manual screenshot code in tests.
- **Isolated browser contexts** per test ensure cookies and session state don't leak between scenarios.
