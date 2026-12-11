# AI Findings Log

Every AI output in this project is reviewed by a human tester before it is trusted.
This log records what the AI got right, what had to be fixed, and why.

**Result:** Kept = correct as written · Fixed = needed a change · Rejected = thrown away · Open = not decided yet

## Week 1 (9–13 Nov 2026)

| Date | AI output | Result | What happened | Mistake type |
|------|-----------|--------|---------------|--------------|
| 9 Nov | Frankfurter: status-only test | Fixed | Passed against the wrong URL. Checking only the status code can't catch a wrong endpoint. | Weak assertion |
| 9 Nov | Postman `baseUrl` setup | Fixed | Variable wasn't defined in the active environment. Added it. | Setup |
| 9 Nov | Frankfurter: 8 Postman test ideas | Kept (6 of 8) | 6 ideas passed as written. | — |
| 9 Nov | Frankfurter: invalid currency test | Fixed | Accepted any 4xx code instead of one exact code. | Weak assertion |
| 9 Nov | Frankfurter: "date equals today" | Fixed | Failed: rates are published in the afternoon and not at weekends. AI assumed "always today". | Wrong assumption |
| 10 Nov | Repo setup: `.gitignore` | Kept | `.env` is ignored. Proved with `git check-ignore`. | — |
| 10 Nov | Repo setup: secret scan | Kept | No hard-coded keys. All 9 search hits were false alarms. | — |
| 10 Nov | Repo setup: `requirements.txt` | Open | pytest version pinned to 8.3.4; a newer version exists. | Outdated dependency? |
| 11 Nov | ReqRes: create customer payload | Fixed | Payload didn't match the ReqRes user model. | Wrong assumption |
| 11 Nov | ReqRes: API key header | Fixed | Not needed for this endpoint. Removed. | Outdated info |
| 11 Nov | ReqRes: create customer assertions | Fixed | Only checked status 201. Added checks for name, email, id and created date. | Weak assertion |
| 11 Nov | Test environment | Fixed | Tests ran with the wrong Python environment. Fixed with `python -m pytest`. | Setup |
| 12 Nov | Stripe: "create returns 200" | Fixed | Source was a third-party site, labelled as official docs. Verified on Stripe's docs. | Wrong source |
| 12 Nov | Stripe: duplicate email idea | Fixed | Expected result came from a blog, not Stripe docs. Needs a real run. | Wrong source |
| 12 Nov | Stripe: invalid email, uppercase currency | Open | Expected results not in the docs. To check when the tests run. | Assumption |
| 12 Nov | Stripe: customer with no fields | Kept | Correct per docs. Raised a question: should our app allow empty customers? | — |
| 12 Nov | Stripe: test ideas list | Fixed | Missed insufficient-funds decline and customer with tax address. I added both. | Missing case |
| 13 Nov | Test plan draft | Fixed | Claimed work that hadn't been run. Rewritten as a plan. | Overclaim |
| 13 Nov | Frankfurter: 3 pytest tests | Fixed | All passed, but the invalid-currency test accepts any 4xx code. | Weak assertion |

## Week 2 (16–20 Nov 2026)

| Date | AI output | Result | What happened | Mistake type |
|------|-----------|--------|---------------|--------------|
| 16 Nov | Stripe test key setup | Kept | Key is in `.env` only. Proved with `git status` and `git grep`. | — |
| 16 Nov | Stripe: customer create / read / update / delete tests | Kept | All 4 passed first time. Update uses POST, as in Stripe docs. | — |
| 16 Nov | Stripe: read after delete | Kept | AI marked it as an assumption. Running the test confirmed it. | — |
| 16 Nov | Stripe: test data cleanup | Open | Cleanup doesn't check if the delete worked. Not yet verified: the Dashboard I checked was a different sandbox from the test key. | Silent failure |
| 16 Nov | AI check of cleanup | Fixed | AI said "0 customers, cleanup works" without checking which sandbox the key belonged to. I caught it. | Wrong assumption |
| 16 Nov | AI wording in this log | Fixed | AI suggested writing part of the Stripe key in this public file. Removed it. | Secret exposure |
| 17 Nov | Stripe: successful payment test | Fixed | First run failed: AI used `payment_method_types`, which Stripe no longer supports. Replaced with automatic payment methods, then it passed. | Outdated info |
| 17 Nov | Stripe tests: key handling | Fixed | When a test failed, pytest printed the full secret key. Key rotated. The test now hides the key inside a session object. | Secret exposure |
| 17 Nov | Stripe: status flow in the ticket | Kept | `requires_confirmation → succeeded` confirmed, but only because the card was attached when the payment was created. | — |
| 17 Nov | Stripe: amount received vs net | Kept | `amount_received` = 2000 (£20.00) is what the customer paid; net after Stripe fee was £19.17. Tests check the charge, not the payout. | — |
| 19 Nov | Decline test: my first prompt | Fixed | My first prompt mixed a decline test with an amount limit test, said "decline the payment" (the bank declines, not us), had a vague expected result, and would have overwritten an existing file. | Prompt gap |
| 19 Nov | Card rule in the prompt | Kept | Asking AI to use only Stripe's test-cards page made it flag the token as NOT FOUND. But AI still put a guessed token in the code. | — |
| 19 Nov | Insufficient-funds decline test | Kept | Passed first time: 402, card_declined, insufficient_funds, nothing charged. Dashboard confirms card ending 9995. | — |
| 19 Nov | Test card token | Fixed | AI used `pm_card_chargeDeclinedInsufficientFunds`, which is not on Stripe's test-cards page. It worked anyway, probably as an undocumented alias. Replaced with the documented `pm_card_visa_chargeDeclinedInsufficientFunds`. | Invented value |
| 19 Nov | Amount test prompt | — | Written by AI, not by me (time-limited day). | — |
| 19 Nov | Amount edge cases: GBP (6 rows) | Kept | All passed first time, including min £0.30, zero, negative and decimal. | — |
| 19 Nov | Amount edge cases: JPY minimum | Fixed | ¥50 and ¥51 were rejected: our account settles in GBP, so the amount must also convert to at least 30p. The docs table alone wasn't enough. Redesigned the JPY rows to avoid an exchange-rate-dependent (flaky) boundary. | Missing context |
| 19 Nov | JPY zero-decimal rule | Kept | Confirmed by Stripe's error: it read 50 as ¥50. | — |

## Week 3 (23–27 Nov 2026)

| Date | AI output | Result | What happened | Mistake type |
|------|-----------|--------|---------------|--------------|
| 23 Nov | Stripe: customer tests key handling | Fixed | The customer tests from 16 Nov still passed the raw key to each test, so a failure could print it. Switched to the same session fixture as the payment tests. | Secret exposure |
| 23 Nov | My expected results for idempotency | Fixed | I guessed a repeat request would return an error; Stripe docs say it returns the same result. 1 of my 3 guesses was right — expected results must come from the docs. | Wrong assumption (human) |
| 23 Nov | Idempotency tests (2) | Kept | Both passed first time. Same key + same params returns the same PaymentIntent (no double charge). Same key + different amount returns idempotency_error with HTTP 400 — the 400 was confirmed by running, not found in the docs. | — |
| 24 Nov | Refund tests: full + partial (AI) | Kept | Both passed. AI's 2 assumptions (card refunds succeed at once in test mode; refunded total lives on the charge) were confirmed by running. | — |
| 24 Nov | Refund edge cases: over-refund + partial refunds above the payment | Kept | Both rejected with HTTP 400, nothing extra refunded. Docs say these error, but don't give the HTTP code — confirmed by running. | — |
| 24 Nov | Refund edge-case expected results | — | Written by AI from Stripe docs (tester asked), not by me. | — |
| 24 Nov | First run of refund tests | Fixed | A new test was pasted inside another test (indentation), so only 3 tests ran and one failed for the wrong reason. Copy-paste error, not a Stripe or AI bug. | Setup |
| 25 Nov | Error tests: status codes and types (5) | Kept | AI guessed HTTP status and error type correctly in all 5 cases (401, 400, 402). | — |
| 25 Nov | Error tests: error codes | Fixed | AI invented 2 of 5 error codes (`api_key_invalid`, `invalid_currency`). Stripe sends no code for these errors; the currency error uses `param: currency` instead. | Invented value |
| 25 Nov | Generic decline token | Kept | `pm_card_visa_chargeDeclined` matches Stripe's test-cards page (Declined payments > PaymentMethods > Generic decline). | — |
| 26 Nov | PaymentIntent JSON schema (AI, from memory) | Kept | All 17 fields AI listed exist in a real response — none invented. | — |
| 26 Nov | PaymentIntent JSON schema: missing fields | Fixed | AI missed 28 of 45 real fields (38% field coverage), including critical ones: `last_payment_error`, `next_action`, `payment_method_types`. | Missing case |
| 26 Nov | Schema comparison method | Open | Only field names were compared, not types or allowed values. Needs a schema validator (e.g. jsonschema). | Test gap |
| 26 Nov | Creating the schema file | Fixed | Copy-paste lost the opening `{` and later added extra lines after the closing `}`. Fixed by writing the file from the terminal. | Setup |
| 27 Nov | AI triage of 3 real failing tests (fresh chat) | Kept (2 of 3) | Classified all 3 as test problems and found the right root cause for 2. Missed the copy-paste cause in case 3 because I left the key evidence (the misplaced `def` line) out of the prompt. | Missing context (prompt) |

## Week 4 (30 Nov – 4 Dec 2026)

| Date | AI output | Result | What happened | Mistake type |
|------|-----------|--------|---------------|--------------|
| 30 Nov | GitHub Actions workflow (AI) | Kept | Ran green first time: 34 passed, 0 skipped — so the Stripe secret was really read (Stripe tests skip without a key, and the run would still be green). | — |
| 30 Nov | Secret in CI logs | Kept | Searched the run log for `sk_test`: no hits. The key shows as `***` in the step's env. | — |
| 30 Nov | Workflow action versions | Open | AI used `actions/checkout@v4` and `actions/setup-python@v5`; GitHub warns they run on deprecated Node.js 20. To update from the actions' own pages. | Outdated info |
| 2 Dec | Parametrize refactor of the 5 error tests (AI) | Rejected | All checks survived and the 401 cases still ran without a key, but test names changed (breaks CI history), 4 comments were lost, and 8-value rows were hard to read. Kept the original 5 tests. | Readability / lost information |

## Week 5 (7–11 Dec 2026)

| Date | AI output | Result | What happened | Mistake type |
|------|-----------|--------|---------------|--------------|
| 7 Dec | Prompt A (short, one line) → Gemini: cancel PaymentIntent test | Rejected | Wrote mock-only tests: it asserted values it had put into the mock itself and never called Stripe. Also needed the extra `stripe` package. Proves nothing about the real API. | Missing context (prompt) |
| 7 Dec | Prompt B (structured) → Gemini: cancel PaymentIntent test | Kept | 2 passed first time against real Stripe, followed our session-fixture pattern, and all 4 assumptions were confirmed (HTTP 400, `invalid_request_error`, `payment_intent_unexpected_state`). Saved as `prompts/cancel-payment-intent.md`. | — |
| 7 Dec | Cancel PaymentIntent: state coverage | Open | The 2 cancel tests cover one cancellable state (`requires_payment_method`) and one error (`succeeded`). Stripe's docs list 4 more cancellable states. Not yet tested: `requires_capture` (cancel should release the held amount), `requires_confirmation`, `requires_action`, and cancelling an already-canceled payment. | Missing case |
| 8 Dec | ChatGPT: 19 tests for POST /v1/customers from Stripe's OpenAPI spec (stripe/openapi `spec3.json`, API 2026-09-30) | Fixed | Boundaries (256/257, 512/513, 20/21) and `tax_exempt` enum read correctly from the spec, and it did not invent an `error.code`. Used a `stripe_session` fixture that exists only in `test_stripe_cancel.py` — my prompt said "existing fixture" (prompt mistake, not AI). Fixture added to the file. | Missing context (prompt) |
| 8 Dec | Email boundary test (512 chars) | Fixed | Sent `"a" * 512`: right length but not an email, so Stripe returned 400 "Invalid email address". The AI followed `maxLength` but ignored what the field means. Fixed with a valid-format value (`a…@example.com`, exactly 512) → 200. | Wrong test data |
| 8 Dec | Email over-length test (513 chars) | Fixed | Passed, but could have passed for the wrong reason (invalid format and too long both return `param: email`). Checked the error message: "must be at most 512 characters", so Stripe checks length first. Now uses a valid-format value so the test can only fail on length. | Possible false positive |
| 8 Dec | "List your assumptions" instruction | Rejected | The prompt asked for the assumptions not in the spec excerpt; the output skipped it silently. | Ignored instruction |
| 9 Dec | Risk coverage: AI vs human (25 risks, Weeks 1–4) | — | Human review, not AI output. AI first raised 10 of 15 product risks, mostly documented rules; the human raised 5 money edge cases and all 10 test-reliability/security risks. Table in README. | — |
| 10 Dec | pytest-html report setup (AI): pinned `pytest-html==4.1.1`, `--self-contained-html`, output in git-ignored `reports/` | Kept | Report matched the terminal: 55 passed, 0 failed, 0 skipped, so no Stripe test was silently skipped. Environment section shows only Python, platform and plugin versions; the report text (checked via its PDF export) contains no `sk_test`. | — |
| 10 Dec | Sharing the report as a PDF | Rejected | The browser's PDF export printed the local file path, including the Mac username, in the footer. Not committed; the README uses a cropped screenshot instead. | Personal data exposure |

## Weekly metrics

Counted per AI output. Open items are not counted.

| Week | Reviewed | Kept | Fixed | Rejected | Kept as written |
|------|----------|------|-------|----------|-----------------|
| 1 | 22 | 9 | 13 | 0 | 41% |
| 2 | 15 | 9 | 6 | 0 | 60% |
| 3 | 9 | 6 | 3 | 0 | 67% |
| 4 | 3 | 2 | 0 | 1 | 67% |
| 5 | 7 | 2 | 3 | 2 | 29% |
| **Total** | **56** | **28** | **25** | **3** | **50%** |

Not counted: Open items, the 9 Dec risk coverage review (human work) and the 10 Dec PDF export (made by the browser, not AI).

**Week 1 takeaway:** Most fixes were weak assertions and unverified sources. AI listed the documented parameters well but missed real payment risks, which I added. Running the tests raised the score: some AI ideas turned out to be correct only once they were run.

**Week 2 takeaway:** The share of AI output I could use without changes rose from 41% to 60%,
most likely because my prompts now state the context and rules up front (official sources only,
current API parameters, how to hide the key). The most serious AI mistake was a test that printed
the Stripe secret key when it failed; the key was rotated and the fixture redesigned. The JPY case
showed that docs tables can miss context: our account settles in GBP, so a ¥50 charge is rejected
even though ¥50 is the listed minimum.

### Week 2 test results (first run, per test case)

| Feature | Test cases | Passed first run | Wrong assertions |
|---------|------------|------------------|------------------|
| Customer CRUD | 4 | 4 | 0 |
| Successful payment | 1 | 0 | 0 |
| Card decline | 1 | 1 | 0 |
| Amount edge cases | 12 | 10 | 2 |
| **Total** | **18** | **15 (83%)** | **2 (11%)** |

**Week 3 takeaway:** The share of AI output I could use without changes rose again, to 67%.
AI got the general rules right (every HTTP status and error type) but invented details
(2 of 5 error codes) and missed fields and edge cases (28 of 45 PaymentIntent fields,
over-refunds). In triage, AI found the root cause when the error message stated it, but not
when the cause was in the code layout. Across three weeks, no failing test was a Stripe bug:
every failure came from the test itself.

### Week 3 test results (first run, per test case)

| Feature | Test cases | Passed first run | Wrong assertions |
|---------|------------|------------------|------------------|
| Idempotency | 2 | 2 | 0 |
| Refunds | 4 | 4 | 0 |
| Error responses | 5 | 3 | 2 |
| PaymentIntent schema | 1 | 1 | 0 |
| **Total** | **12** | **10 (83%)** | **2 (17%)** |

(The refund run that failed because of a copy-paste error is not counted against AI.)

**Week 4 takeaway:** AI's CI workflow worked first time and kept the Stripe key masked in the logs. The one rejection was a refactor that passed every check but made the tests harder to read and broke their names in CI history: a change can be correct and still not be worth keeping.

**Week 5 takeaway:** The kept-as-written share fell to 29%, because the tasks got harder, not because AI got worse. Generating tests from the OpenAPI spec, AI read every limit and enum correctly but used a 512-character value that was not an email. Prompt A was a deliberately weak prompt in a two-prompt experiment, so its rejection was expected. One fix (a missing fixture) came from my prompt, not from AI.

## Final metrics (9 Nov – 11 Dec 2026)

- **56** AI outputs reviewed: **28** kept as written (50%), **25** fixed, **3** rejected.
- Kept as written by week: 41% → 60% → 67% → 67% → 29%.
- **55** automated tests, all passing in the 10 Dec local run (pytest-html report).
- **25** risks found: AI raised 10 first, I raised 15 (see the Risk Coverage table in the README).
- No failing test in five weeks was a Stripe bug: every failure came from the test, the data or the setup.

## Top 5 lessons

1. **Expected results come from the official docs, and when the docs are silent, run it.** AI invented error codes and cited a third-party blog as docs; I got 1 of 3 idempotency results wrong by guessing. The JPY 30p minimum and the HTTP 400 codes were only found by running the tests.
2. **Green is not proof.** A status-only test passed against the wrong URL, an assertion accepted any 4xx, and an over-length test could pass for the wrong reason. Check what a test would catch, and check that nothing was skipped.
3. **AI tests one edge, not the whole boundary.** For cancel, AI tested one cancellable state and one error, while Stripe lists five cancellable states; `requires_capture`, where cancelling releases held money, was missed. For email, the length was right but the value was not an email.
4. **Secrets leak through side doors.** The Stripe key appeared in a failing test's traceback, AI suggested putting part of it in a public file, and a PDF export showed my local file path. Check logs, reports and exports, not just code.
5. **Better prompts make AI more correct, not more suspicious.** Clear context and rules raised the kept-as-written share from 41% to 67%, and the structured prompt beat the short one. But in the risk coverage review, AI found 0 of the 10 risks about tests lying or leaking: that part stays with the tester.
