# Plan: Run the example checks in CI, and on a schedule

Issue: #7 · Status: done · Accepted: 2026-12-29

## Intent
`scripts/verify.sh` only runs by hand, so a README goes stale unnoticed when fieldworks-core or mqtt-mcp changes what an example prints (#5). CI should run it on every pull request and push to `main`, and once a week for releases that come without a commit here.

## Files that change
- `.github/workflows/ci.yml` (new):

  ```yaml
  name: CI

  on:
    push:
      branches: ["main"]
    pull_request:
    # The examples use the latest published fieldworks-core and mqtt-mcp, so
    # their output can change without a commit here (#5).
    schedule:
      - cron: "17 6 * * 1" # Mondays, 06:17 UTC
    workflow_dispatch:

  permissions:
    contents: read

  # Naming bash turns on pipefail. Without it, a step that pipes into tee
  # passes when the command before the pipe fails.
  defaults:
    run:
      shell: bash

  jobs:
    examples:
      name: Examples match their READMEs
      runs-on: ubuntu-latest
      timeout-minutes: 30

      steps:
        - uses: actions/checkout@v7.0.1

        - uses: astral-sh/setup-uv@v6

        - uses: dtolnay/rust-toolchain@stable

        # No cache: every run must get the versions a new user would.
        - name: Install fieldworks-core and black
          run: scripts/verify.sh --setup

        - name: Install mqtt-mcp
          run: cargo install mqtt-mcp

        # A first build can outlast check_examples.py's 300 s limit per command.
        - name: Build example 09
          run: cargo build --locked
          working-directory: 09_hello_adapter

        - name: Versions used
          run: |
            uv pip list --python .venv | grep -E '^(fieldworks-core|black) '
            cargo install --list | grep '^mqtt-mcp '

        # A skipped example passes the check, so fail on one here.
        - name: verify.sh
          run: |
            scripts/verify.sh | tee report.txt
            ! grep '^SKIP' report.txt
  ```

- `CLAUDE.md`, Testing: replace "No CI runs these checks yet." with:

  > CI (`.github/workflows/ci.yml`) runs these checks on every pull request and push to `main`, and every Monday against the latest published fieldworks-core and mqtt-mcp. If the Monday run fails, a dependency changed the output: update the README, or report the change to that repo. Don't loosen the check.

No example, README or script changes.

## Other repos
none.

## Order of work
1. Branch `ci/gh-7-example-checks`; commit this plan as accepted.
2. Add the workflow and the CLAUDE.md text. Run `scripts/verify.sh`.
3. Run the last step's commands locally with mqtt-mcp hidden, and with one README line changed in a scratch copy. Both must fail.
4. Open a draft PR with `Closes #7`. Its own run is the first test. Read the log for the versions and the nine `OK` lines.
5. After the merge, start one run by hand (`gh workflow run ci.yml`). GitHub offers that only once the file is on `main`.

## Risks
- **Slow runs.** mqtt-mcp and example 09 are each built from scratch, about 75 seconds each on a Mac when built side by side. A GitHub runner is likely slower. The job stops after 30 minutes.
- **A failure that isn't about output.** `black` and mqtt-mcp's own dependencies aren't pinned either, so a new release can fail the Monday run. The log shows the black and mqtt-mcp versions.
- **A quiet repo.** GitHub turns off scheduled workflows in a public repo after 60 days without activity. Someone then has to turn it on again.
- **Who hears about it.** GitHub emails a failed scheduled run to the person who last edited the schedule, if their notification settings allow it.

## Rejected alternatives
- **Cache the cargo builds:** faster, but it adds a way for an old mqtt-mcp to stay in use, for a job that runs about once a week.
- **A strict flag in `check_examples.py` that fails on SKIP:** a skip is right on a laptop without mqtt-mcp. fieldworks-adapters' CI already searches its report for skips the same way.
- **Have core's and the adapters' releases start this check:** faster notice, but it needs a token shared across repos.
- **Open an issue on failure:** decided against in #7.

## Proof
- The PR's run passes, with nine `OK` lines, no `SKIP`, and the fieldworks-core and mqtt-mcp versions in the log.
- With mqtt-mcp hidden, the last step's commands exit with an error (local run).
- With one expected line changed, the last step's commands exit with an error (local run, scratch copy).
- `scripts/verify.sh` ends with `VERIFY OK`.
- After the merge, a run started by hand on `main` passes.

## Changes during build
- The workflow went in as planned. The first pull request run took 2.5 minutes: nine `OK`, no `SKIP`, on fieldworks-core 1.13.1, mqtt-mcp 1.1.0 and black 26.12.0.
- Both failure cases exit 1 locally: mqtt-mcp hidden, and one wrong line in 04's README.
- After the merge, the push run and a run started by hand on `main` both passed, with nine `OK` and no `SKIP`. The first scheduled run is due on 2027-01-04.
