# Contributing

Thanks for looking. Small, verified changes are the whole point of
this project, so please keep pull requests that way too.

## Setup

Python 3.10+, standard library only.

```bash
git clone https://github.com/t3hj/agent-receipts.git
cd agent-receipts
python -m unittest discover -s tests -v
```

## Making a change

1. One logical change per commit, with a plain-English message.
2. Add or update tests for behaviour you change.
3. Run the tests and `python -m agent_receipts verify`.
4. Record a receipt for your change if you can:

```bash
python -m agent_receipts record --title "Your change" \
  --run-test "python -m unittest discover -s tests" \
  --claim "What you verified" --unverified "What you did not"
```

## Ground rules

- No network calls, telemetry or cloud accounts — local-first is a feature.
- No new runtime dependencies without a strong reason.
- Receipts must stay honest: failed tests recorded as failed,
  unverified work listed as unverified.
- Security issues: please open an issue describing the threat model
  gap rather than a proof-of-concept against someone else's repo.
