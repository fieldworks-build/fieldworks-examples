# fieldworks-examples

Small standalone examples, each proving one fieldworks-core primitive in isolation. [README.md](README.md) holds the charter, the example list and the conventions; read it before adding or changing an example.

## How work flows here

1. **Intent** is a GitHub issue: problem, outcome, constraints, open questions. Assignee = in progress; a merged PR with `Closes #N` = done.
2. **Plan** before code. A new example uses the `plan-change` skill, which writes `docs/plans/gh-<n>-<slug>.md`; a bug uses `fix-bug`.
3. **Build** against the plan. If the work departs from it, update the plan file in the same commit.
4. **Verify**: `scripts/verify.sh` must end with `VERIFY OK`. Paste the output before calling anything done.
5. **Review** against `REVIEW.md` before merge.
6. **Parallel work**: one issue per git worktree (`claude --worktree gh-<n>`), and only when the plans touch different files.

The skills and hooks come from the `dev-workflow` plugin, which `.claude/settings.json` enables. Install it once per machine: `claude plugin marketplace add smslavin/dev-workflow`, then `claude plugin install dev-workflow@dev-workflow`. Its hooks read `.claude/workflow.json`: black runs on every edited `.py`, `*/target/` is never edited, and the examples' READMEs can't be edited while `.claude/state/tests-locked` exists.

## Rules

- **A README's "Expected output" is the test.** `scripts/check_examples.py` runs each example's commands in a fresh copy of the repo and compares stdout with that block: `...` in an expected line matches anything, and timestamps match any timestamp. When output changes on purpose, update the README in the same commit. For `fix-bug`, decide first which side is wrong: if the code is, the failing check is this one and the lock freezes the README; if the README is stale, fix it as a doc change.
- **Published core only.** `requirements.txt` pins `fieldworks-core` from PyPI, so the examples prove what users can install. For an unreleased core change, swap in `-e ../core[trust]` locally and never commit it.
- **Nothing plant-specific.** Each example has its own small generic fixture, never a copy of waterworks-ai's config.
- **Every example runs in under a minute** from a clean checkout and writes only inside its own directory (gitignored).

## Testing

```bash
scripts/verify.sh          # black --check, then every example against its README
scripts/verify.sh 04 09    # only those examples
scripts/verify.sh --setup  # .venv from requirements.txt
```

Healthy output ends with `VERIFY OK` (9 OK in ~5s once 09 is built). `09_hello_adapter` is Rust and needs the `mqtt-mcp` binary (`cargo install mqtt-mcp`, or `MQTT_MCP_BIN`); without it the check reports `SKIP` for 09. CI (`.github/workflows/ci.yml`) runs these checks on every pull request and push to `main`, and every Monday against the latest published fieldworks-core and mqtt-mcp. If the Monday run fails, a dependency changed the output: update the README, or report the change to that repo. Don't loosen the check.
