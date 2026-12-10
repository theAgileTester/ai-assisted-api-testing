# AI-Assisted API Testing (Fintech)

API test suite built with an AI-assisted workflow: AI drafts, a human tester
reviews, and every AI mistake is logged in `AI_FINDINGS.md`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Run

```bash
python -m pytest
```

## Test report

Generate an HTML report with [pytest-html](https://pypi.org/project/pytest-html/):

```bash
python -m pytest --html=reports/report.html --self-contained-html
open reports/report.html
```

`reports/` is git-ignored, so reports stay local.

![pytest-html report: 55 passed, 0 failed, 0 skipped](docs/images/pytest-html-report.png)

*Run on 10 Dec 2026: 55 passed, 0 failed, 0 skipped in 31 s.*

## Structure

| Path | Purpose |
|------|---------|
| `tests/` | pytest + requests API tests |
| `postman/` | Postman collection for exploratory runs |
| `.env.example` | Config template (real `.env` is git-ignored) |
| `AI_FINDINGS.md` | Log of AI output reviewed, fixed or rejected |

## Test Plan

### Objective
Evaluate how reliable AI-generated API tests are for fintech APIs, and show
how a human tester reviews, fixes or rejects AI output before it is trusted.

### APIs in scope
| API | Why | What will be tested |
|-----|-----|---------------------|
| Frankfurter (`/latest`) | Simple read-only API to set up the workflow | Response structure, query parameters, negative cases |
| ReqRes (`/api/users`) | Public demo API that accepts writes | Create a customer (POST): status + response body |
| Stripe (test mode) | Real fintech API | Customers + PaymentIntents: creation, validation, card declines |

### Approach
1. AI generates the artefact (test ideas, code, data) from official docs.
2. A human tester reviews it: runs it, checks the expected result against a named source, then keeps, fixes or rejects it.
3. Every AI mistake is logged in `AI_FINDINGS.md` with a type.
4. Weekly metrics track how often AI output is accepted as-is.

### Test types
- Functional: happy path, parameters, required fields
- Negative: invalid input, missing parameters, missing auth
- Payment-specific (Stripe): declined cards, insufficient funds, amount format rules
- Security hygiene: `.env` git-ignored, no hard-coded secrets

### Tools
pytest · requests · python-dotenv · Postman

### Exit criteria
Every test has one specific expected result from a named source, and every
AI_FINDINGS item is either closed or marked open.

### Out of scope
Performance and load testing, UI testing, live (non-test-mode) payments.

### Known risks
- Demo APIs accept any payload, so a passing test proves little without body assertions.
- AI may present third-party sources as official docs.
- Time-dependent data (e.g. exchange-rate dates) can make tests fail depending on when they run.

### Progress
Week 1: workflow set up; all existing tests run (pytest 4/4 passed, Postman 7/8 passed); Stripe test ideas reviewed. See `AI_FINDINGS.md`.

## Test Cases

Status: **Run** = executed and results reviewed · **Designed** = idea reviewed, not yet coded

### AI-generated (reviewed by human)

| ID | API | Test case | Expected result | Source | Verdict | Status |
|----|-----|-----------|-----------------|--------|---------|--------|
| F1–F8 | Frankfurter | 8 Postman ideas for `GET /latest` (structure, base, symbols, amount, date, rates) | See Postman collection | AI, no docs given | ✅ 6 · ✏️ F4 weak · ✏️ F6 wrong assumption | Run — 7 passed, F6 failed |
| FP1–FP3 | Frankfurter | 3 pytest tests: structure, USD→GBP, invalid base | 200 + fields; only GBP; 4xx | AI | ✏️ invalid-base test accepts any 4xx | Run — 3 passed |
| R1 | ReqRes | Create a customer (POST `/users`) | 201 | ReqRes docs | ✏️ assertion only checked status | Run — passed |
| C1 | Stripe | Create customer with name + email | 200, `id` starts with `cus_`, email echoed | Stripe docs | ✅ | Designed |
| C2 | Stripe | Create customer with no fields | 200 — no required fields | Stripe docs | ✏️ raises requirement question | Designed |
| C3 | Stripe | Customer created with test key | `livemode` = false | Stripe docs | ✅ | Designed |
| C4 | Stripe | Same email twice | Two different customer IDs | 3rd-party blog | ✏️ source to verify; duplicate-data risk | Designed |
| C5 | Stripe | Invalid email format | Error — to be confirmed | Assumption | ✏️ expected result unknown | Designed |
| P1 | Stripe | `amount=2000`, `currency=gbp` | 200, `status` = `requires_payment_method` | Stripe docs | ✅ | Designed |
| P2 | Stripe | Missing `amount` | 400 | Stripe docs | ✅ | Designed |
| P3 | Stripe | Decimal amount (`20.00`) | Error — integer in smallest unit | Stripe docs | ✅ | Designed |
| P4 | Stripe | 9-digit amount | Error — max 8 digits | Stripe docs | ✅ | Designed |
| P5 | Stripe | Uppercase currency (`GBP`) | To be confirmed | Assumption | ✏️ check real response | Designed |
| P6 | Stripe | PaymentIntent linked to customer | `customer` = the `cus_` ID | Stripe docs | ✅ | Designed |
| P7 | Stripe | No API key | 401 | Stripe errors docs | ✏️ AI had no source; confirmed | Designed |

### Added by human tester

| ID | API | Test case | Expected result | Why it was added |
|----|-----|-----------|-----------------|------------------|
| R1+ | ReqRes | Create a customer — body checks | `first_name`, `last_name`, `email` echoed; `id` not empty; `createdAt` present | AI test would pass even if the data was wrong |
| C6a | Stripe | Customer with address + tax info | 200, address saved | Docs: address required when calculating tax — AI didn't test it |
| C6b | Stripe | Tax calculation without address | Error — to be confirmed | Negative side of C6a |
| P8 | Stripe | £30.00 with an insufficient-funds test card | 402, `decline_code` = `insufficient_funds`, `amount_received` = 0 | Real payment risk AI missed |

**Summary:** 24 AI-generated tests and ideas reviewed (8 Postman, 3 pytest, 1 ReqRes, 12 Stripe) · 4 cases added by the human tester, all for payment risks or weak assertions the AI missed.

## Risk Coverage: AI vs Human

Who first raised each risk across Weeks 1–4 (9 Nov – 8 Dec 2026). Evidence is in `AI_FINDINGS.md` and the test case tables above.

### A. Product / payment risks (could Stripe behave wrongly?)

| # | Risk | First raised by | Evidence |
|---|------|-----------------|----------|
| 1 | Missing required field (`amount`) | 🤖 AI | P2 |
| 2 | Decimal amount (smallest-unit rule) | 🤖 AI | P3 |
| 3 | Amount over 8 digits | 🤖 AI | P4 |
| 4 | Request without an API key (401) | 🤖 AI | P7 |
| 5 | Test key creating live data (`livemode`) | 🤖 AI | C3 |
| 6 | Two customers with the same email | 🤖 AI | C4 |
| 7 | Deleted customer can still be read | 🤖 AI | 16 Nov |
| 8 | Field lengths and enum values | 🤖 AI (from OpenAPI spec) | 8 Dec |
| 9 | Double charge on retry (idempotency) | 🤖 AI | 23 Nov |
| 10 | Cancelling a payment that already succeeded | 🤖 AI | 7 Dec |
| 11 | Decline for insufficient funds | 👩‍💻 Human | P8, 12 Nov |
| 12 | Tax calculation without an address | 👩‍💻 Human | C6a/b |
| 13 | JPY amount below 30p after conversion to GBP | 👩‍💻 Human (by running) | 19 Nov |
| 14 | Refunding more than was paid | 👩‍💻 Human | 24 Nov |
| 15 | Email with valid length but invalid format | 👩‍💻 Human | 8 Dec |

### B. Test reliability / security risks (could a test lie or leak?)

| # | Risk | First raised by |
|---|------|-----------------|
| 16 | Status-only check passes against the wrong URL | 👩‍💻 Human |
| 17 | Weak assertion accepting any 4xx | 👩‍💻 Human |
| 18 | "Date equals today" fails at weekends (flaky) | 👩‍💻 Human |
| 19 | ReqRes test passes with wrong data (no body checks) | 👩‍💻 Human |
| 20 | Exchange-rate-dependent JPY boundary (flaky) | 👩‍💻 Human |
| 21 | Secret key printed in a failing test's traceback | 👩‍💻 Human |
| 22 | Part of the key suggested for a public file | 👩‍💻 Human |
| 23 | Cleanup "verified" in the wrong sandbox | 👩‍💻 Human |
| 24 | JSON schema missing 28 of 45 fields | 👩‍💻 Human (by comparison) |
| 25 | Over-length email test could pass for the wrong reason | 👩‍💻 Human |

| | 🤖 AI | 👩‍💻 Human |
|---|---|---|
| A. Product / payment (15) | 10 | 5 |
| B. Test reliability / security (10) | 0 | 10 |
| **Total (25)** | **10 (40%)** | **15 (60%)** |

**Takeaway:** AI was strong at the rules written in the docs (required fields, limits, enums). The human tester found most of the money edge cases (insufficient funds, over-refund, currency conversion, tax) and every risk of a test lying or leaking a secret.

Full story: [AI vs Me: 25 Risks, One Scoreboard](docs/ai-vs-me-scoreboard.md)
