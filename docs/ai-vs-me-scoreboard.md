# AI vs Me: 25 Risks, One Scoreboard

*Banu Tutuncu · 9 Dec 2026*

Final score after four weeks: **AI 10, me 15.** But the headline number hides the real story. In one round, the AI scored zero.

For a month, I let AI write the first draft of every test for a fintech API, and I reviewed every line before I trusted it. Every bug, gap and risk went into a log, with one extra column: **who found it first?**

It started as bookkeeping. By week four, it was the most competitive table in my repo.

## The rules of the game

The arena was the Stripe API in test mode: customers, payments, declines, refunds, idempotency, errors. Real money logic, no real money.

- **Time limit:** 20 minutes a day, one ticket per weekday.
- **AI's job:** draft the tests, ideas or expected results.
- **My job:** run them, check every expected result against Stripe's official docs, then keep, fix or reject.
- **Scoring:** one point per risk, to whoever raised it first. The evidence lives in [`AI_FINDINGS.md`](../AI_FINDINGS.md) in this repo.

After four weeks: 25 risks on the board, split into two rounds.

## Round 1: the rulebook. AI wins 10–5

Round 1 asked a simple question: could Stripe behave wrongly? Give AI a documented rule and it finds the test, fast.

| Risk | Found by |
| --- | --- |
| Missing required field, decimal amounts, amounts over 8 digits | AI |
| Request without an API key | AI |
| Test key creating live data | AI |
| Duplicate customer email, reading a deleted customer | AI |
| Field lengths and enum values from the OpenAPI spec | AI |
| Double charge on retry, cancelling a successful payment | AI |
| Decline for insufficient funds | Me |
| Tax calculation without an address | Me |
| Refunding more than was paid | Me |
| A yen payment that falls below 30p after conversion | Me |
| An email with a valid length but an invalid format | Me |

Look at my column. Every risk is about **money moving in a way the docs don't spell out**: a card with no funds, a refund bigger than the payment, a currency conversion, tax. AI covered the rulebook. I covered what happens when the rulebook meets a real account.

## Round 2: can you trust the test? Me 10, AI 0

Round 2 asked a scarier question: could a test lie to me, or leak something? AI did not raise a single one of these risks. Not one in four weeks.

- A status-only check that passed against the **wrong URL**.
- An assertion that accepted **any** 4xx error.
- "Date equals today", which fails every weekend.
- A create test that would pass even if the API saved the wrong data.
- A boundary test that depended on the **daily exchange rate**.
- A failing test that printed the **full secret key** in the log.
- A suggestion to put part of that key in a public file.
- A "cleanup works" claim checked in the **wrong sandbox**.
- A JSON schema missing **28 of 45** real fields.
- An over-length test that could pass for the wrong reason.

These bugs don't live in the API. They live in the tests. A green pipeline can't catch them, because they are the ones painting it green.

## Three plays from the match

### The key that walked out the door

Week 2. A payment test failed, and pytest did what pytest does: it printed the test's inputs in the traceback. One of them was the **full Stripe secret key**.

The passing runs never showed it. Only a failure did. I rotated the key that day and redesigned the fixture so the key lives inside a session object that is never printed. Then I found an older test file with the same flaw and fixed that too.

### The ¥50 that the docs allowed

Stripe's docs list ¥50 as the minimum charge in yen. AI trusted the table, and so did the test. Stripe rejected it.

The reason was not in the table. Our account settles in pounds, so every charge must also be worth at least 30p after conversion. And a boundary that depends on today's exchange rate is a flaky test waiting to happen, so I moved the test rows away from it.

### The email that was too long, and not an email

This week, AI wrote tests straight from Stripe's OpenAPI spec. The spec says `email` can be 512 characters, so AI sent 512 letter a's.

Stripe said: *Invalid email address.* The test failed. The length was right, but the value wasn't an email.

The scary part was the test next to it. Sending 513 a's passed, but why? It could have been "too long" or "not an email": both return the same error field. I checked the message, and Stripe checks length first, so the test passed for the right reason. That was luck, not design. Now both tests use a real email format, so each one can only fail for one reason.

The spec gave AI the number. It didn't give AI the meaning.

## Two playing styles

The score matters less than **how** each side scored.

|  | AI | Me |
| --- | --- | --- |
| Starts from | The docs, the spec, the prompt | The money, the account, the user |
| Best at | Reading rules: limits, required fields, enums | Asking what the rules leave out |
| Finds bugs by | Listing every documented case | Running the test and reading what came back |
| Blind spot | Its own tests | Speed: AI writes a test suite in seconds |
| Typical miss | A value that fits the rule but not the meaning | Rules I hadn't read yet |

Notice the third row. Five of my fifteen points came only after **running** something and asking why: the yen rejection, the leaked key, the wrong sandbox, the email error message. AI reads. A tester reads, runs, and gets suspicious.

## No home-field advantage

I was the player and the referee, so I scored against myself too.

- **AI got the points it earned.** Idempotency and cancelling a successful payment came from an AI-drafted plan, so they went to AI, even though I wrote the tests.
- **My own misses went in the log.** On idempotency, I guessed the expected results before reading the docs. I got 1 of 3 right. A repeated request returns the same result, not an error.
- **My own bugs went in the log too.** A first prompt that mixed two tests in one. A test pasted inside another test. A JSON file that lost its opening brace.

If the scoreboard flattered me, it would be useless. The point was to learn where to put my attention, and that only works if the numbers are honest.

## What four weeks changed

AI got better too, but only because I did. The share of AI output I could keep without changes rose from **41% to 60% to 67%** over the first three weeks. The model didn't change. My prompts did: official sources only, current parameters, hide the key, list your assumptions.

Round 2 didn't move. Better prompts made AI's tests more correct. They didn't make AI suspicious of its own tests.

That is the job I'm training for. AI writes the first draft of the test suite. The tester decides whether the green tick means anything.

**Final score: AI 10, me 15. Next season starts Monday.**

*The full scoreboard with evidence for every risk is in the [README](../README.md#risk-coverage-ai-vs-human).*
