# Prompt: cancel a PaymentIntent

Used on 7 Dec 2026 to generate `tests/test_stripe_cancel.py`.
Structure from the tester's earlier prompts; expected results from the tester's reading of the Stripe docs.

## Experiment: same task, two prompts

The same model (Gemini), each prompt in a separate new chat.

| | Prompt A (short) | Prompt B (this file) |
|---|---|---|
| Prompt | "Write a pytest test for cancelling a Stripe PaymentIntent." | Structured: role, context, task, expected results, rules, output |
| Tests the real Stripe API? | No — mock only | Yes |
| First run | Not worth running: asserts its own mock values | 2 passed |
| Fits our project? | No — needs the `stripe` package, no key handling | Yes — no changes needed |
| Assumptions | — | 4 marked, all confirmed by running |

**Result:** Prompt B kept. The short prompt didn't give a wrong answer — it answered a different question. Without context, "test" was read as "unit test with mocks".

## Prompt B

```markdown
## Role
You are a senior QA automation engineer testing a payments API.

## Context
- API: Stripe, test mode only. Base URL: https://api.stripe.com/v1
- Docs: https://docs.stripe.com/api/payment_intents/cancel
- Test cards: https://docs.stripe.com/testing
- Our project uses pytest + requests. Stripe expects form data (`data=`), not JSON.
- The secret key is read from the env variable STRIPE_SECRET_KEY.
- Existing pattern: a pytest fixture returns a requests.Session with the key
  in session.auth, so the key never appears in test output.

## Task
Write two pytest tests for cancelling a PaymentIntent:
1. Create a £20.00 GBP PaymentIntent without confirming it, then cancel it.
2. Create a £20.00 GBP PaymentIntent with Stripe's successful test card,
   confirm it so it succeeds, then try to cancel it.

My expected results:
- Test 1: HTTP 200, status = canceled
- Test 2: an error, because succeeded is not in the list of statuses that can
  be cancelled. HTTP code: not in the docs — mark it # ASSUMPTION.

## Rules
- Use only parameters that exist in the current Stripe API version.
  If you are not sure a parameter is still supported, say so.
- Use only test cards listed on https://docs.stripe.com/testing.
  If a value is NOT FOUND, do not use a guess in the code — stop and ask.
- Amounts are in pence: write 2000 for £20.00.
- Never print, log or return the secret key.
- Skip the test if the key is missing or does not start with sk_test_.
- Every assertion must check one exact value, not a range.
- Mark anything you assumed without a source with # ASSUMPTION.

## Output
One Python file, tests/test_stripe_cancel.py, with short comments.
After the code, list any assumptions you made.
```

## What I would change next time
- Ask for a third case: cancelling a `requires_capture` payment (releases a card hold).
