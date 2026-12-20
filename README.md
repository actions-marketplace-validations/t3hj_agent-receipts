# Agent Receipts

[![CI](https://github.com/t3hj/agent-receipts/actions/workflows/ci.yml/badge.svg)](https://github.com/t3hj/agent-receipts/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

A tamper-evident proof ledger for coding-agent work.

![Agent Receipts demo](docs/demo.gif)

Agent tools can change code fast. Maintainers still need to answer:
what exactly changed, what evidence was checked, what was *not*
verified, and who approved it? Agent Receipts records that as a
hash-chained local ledger you can commit alongside your code.

Deterministic. Local-first. No model calls, no cloud account, no
telemetry, nothing uploaded.

## Install

```bash
pip install "git+https://github.com/t3hj/agent-receipts.git"
```

Or clone and run it in place — Python 3.10+, standard library only,
nothing else to install.

## Quick start

```bash
python -m agent_receipts init

python -m agent_receipts record \
  --title "Fix triple-captain scoring" \
  --run-test "python -m unittest discover -s tests" \
  --url "https://example.com/live-page" \
  --claim "Captain score now counts three times" \
  --unverified "Mobile layout" \
  --approver "Tehj"

python -m agent_receipts verify   # fails if history was rewritten
python -m agent_receipts summary  # Markdown block for a pull request
```

`--run-test` runs the command and records its real exit code, so a
failing build is recorded as failing. `--test "pytest=0"` records a
result you already have.

## Example output

```text
$ agent-receipts verify
OK: 1 receipt(s), chain intact
```

```markdown
### Receipt #0: Agent Receipts MVP

- Head commit: `b0646f72810a`
- Test `python3 -m unittest discover -s tests`: passed
- Claim: Tampering breaks verification
- Not verified: PyPI packaging
- Approved by: Tehj Patel
- Receipt hash: `cc028182db7288d8…`
```

Full example: [examples/dogfood-summary.md](examples/dogfood-summary.md).

## What a receipt contains

- Timestamp, title, summary, actor and approver
- Git head commit and changed files
- Test commands with exit codes
- URLs verified live
- Claims made, and an explicit list of what was not verified
- SHA-256 hash chained to the previous receipt

Likely secrets and email addresses are redacted before writing.

## GitHub Action

```yaml
- uses: t3hj/agent-receipts@v1
```

Verifies the chain in CI and adds the latest receipt summary to the
job summary. A tampered ledger fails the build.

## Threat model

Receipts prove a record has not been altered since it was written and
that entries were not quietly removed or reordered. They do not prove
the claims inside a receipt are true — that is what the recorded
tests, URLs and human approval are for. Anyone with write access can
start a fresh ledger; pair receipts with signed commits or branch
protection if you need stronger guarantees.

## What this is not

Not surveillance: receipts are opt-in and written by whoever runs the
command. Not an agent: it never edits code. Not a cloud service:
everything stays in `.agent-receipts/receipts.jsonl` in your repo.

## Development

```bash
python -m unittest discover -s tests -v
```

MIT licensed. Built by Tehj Patel.
