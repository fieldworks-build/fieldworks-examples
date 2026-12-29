# Plan: Update the sample Specialist prompt for the Affected units line

Issue: #5 · Status: done · Accepted: 2026-12-29

## Intent
On a new install, `04_build_specialist_prompt` prints something other than its README shows. The README should show real output from the current fieldworks-core, and every other README should match what its example prints today.

A run of all nine examples in a clean copy, with fieldworks-core 1.13.1 from PyPI and mqtt-mcp 1.1.0, gave seven OK and two FAIL:

| Example | What the README is missing |
|---|---|
| `04_build_specialist_prompt` | The `Affected units` line, the rules on writing the block, and the whole "Old readings" section |
| `09_hello_adapter` | The reading is `"quality": "uncertain"` with `"stale": true`. The README says `"good"`, with no `stale`. |

The issue names only 04. 09 is here because its README is wrong for the same reason, a dependency moved on, and `scripts/verify.sh` can't pass without it.

## Files that change
- `04_build_specialist_prompt/README.md`:
  - The expected output, pasted from a run on core 1.13.1.
  - The last paragraph. It says every line above the output format comes from `topology.yaml`, including "Do not invent readings". That isn't true: the "Diagnose using…" paragraph and the old-reading rules are core's fixed text. New wording:

    > The equipment sections come from `topology.yaml`, not from hand-authored prompt text: names, monitored attributes with units and normal ranges, and fault modes. Everything from "Diagnose using the available data" down is the same for every Specialist. fieldworks-core adds it: how to treat old readings (spec Part III, Old readings), and the FINDINGS block, which `parse()` in `fieldworks.agents.verdict` reads back (spec Part III, Verdict Blocks). Add a third pump to the fixture and rerun: a third `###` section appears with no code changes.

    The closing sentence, "That's the whole claim of Part II…", stays.
- `09_hello_adapter/README.md`:
  - The expected output, pasted from a run.
  - After the paragraph on the retained message, add:

    > That is also why the reading isn't `good`. The broker kept the value from before `mqtt-mcp` subscribed, so nothing says that the pump still reports it. The adapter marks it `"stale": true` with quality `uncertain` (spec Part I, Old values). The timestamp is when the adapter received the value, not when it was measured.

  - "Get `mqtt-mcp`": install the published crate with `cargo install mqtt-mcp`, 1.1.0 or later, instead of from the repo's main branch. CLAUDE.md already says it this way.
- `requirements.txt`: `fieldworks-core[trust]>=1.13.1`, so that an existing environment is upgraded too. An older core prints a different prompt.

No example's code changes.

## Other repos
none. The spec (v0.10), core 1.13.1 and the adapters are released.

## Order of work
1. Branch `docs/gh-5-refresh-expected-output`; commit this plan as accepted.
2. Raise the pin and rebuild the repo's `.venv` with `scripts/verify.sh --setup`. It holds core 1.7.0 today, which is why the check there doesn't show the 04 failure.
3. Run 04 and 09, and paste their output into the READMEs. Edit the text around it.
4. Run `scripts/verify.sh`, review against REVIEW.md, and open a draft PR with `Closes #5`.

## Risks
- **It will happen again.** No CI runs these checks, and `>=` lets a new core change the output at any time. This change doesn't fix that. A CI job is a separate issue, to be drafted if wanted.
- **The sample prompt gets long,** about 80 lines instead of 40. It is what a Specialist really gets, and the issue asks for real output.

## Rejected alternatives
- **Shorten the fixed text in 04's sample with `...`:** the check compares line by line, so `...` can't stand for a whole section. It would also hide what the issue asks to show.
- **Pin an exact core version:** the output would never drift, but a new install would then not show what users get today.
- **Make 09 publish a live value so that it reads `good`:** it would bring back the race that the retained message avoids, and the example shows more this way.
- **A separate issue for 09:** a two-line output fix, and the check fails until it is done.

## Proof
- `scripts/verify.sh` ends with `VERIFY OK`, with all nine examples `OK` and none skipped, on core 1.13.1 and mqtt-mcp 1.1.0 or later.
- `git diff` shows no change to any `.py`, `.rs` or `.yaml` file.

## Changes during build
- Upgraded the existing `.venv` in place instead of rebuilding it with `--setup`. It now holds core 1.13.1.
- `scripts/verify.sh`: nine examples `OK`, none skipped, `VERIFY OK`, on core 1.13.1 and mqtt-mcp 1.1.0.
