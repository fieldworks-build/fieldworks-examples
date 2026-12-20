# Review instructions

Use for every change before merge (`/code-review`, or any review pass). Tag each
finding with its pass.

## Passes

- **Bugs**: an example that would fail on a clean checkout, depends on state from an
  earlier run, or writes outside its own directory.
- **Accuracy**: what the README says about core's API is true at the version
  `requirements.txt` pins. The "Proves" and "Does not touch" lines match what the script
  does. Output comparison is verify.sh's job; review the claims around it.
- **Charter**: one primitive per example; its own generic fixture; README has Proves,
  Does not touch, Depends on, Run and Expected output; runs in under a minute.
  `requirements.txt` still points at published core.
- **Plan compliance**: the diff matches `docs/plans/gh-<n>-*.md` for the issue the PR
  closes. Unplanned files changed, or "Proof" items not demonstrated, are Important.

## What Important means

Important: an example that fails or misleads a reader about what core does, a broken
charter rule, or a change that contradicts the accepted plan. Everything else, including
style and naming, is a Nit.

## Cap the nits

At most five nits; summarize the rest as a count.

## Do not report

`*/target/`, generated output under example directories, `Cargo.lock`, and anything
black or `scripts/check_examples.py` already enforce.
