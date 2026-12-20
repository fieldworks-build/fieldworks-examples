"""Run every example and compare its stdout with its README's "Expected output".

Each NN_*/README.md has a "## Run" block (the commands) and a "## Expected output"
block. When the expected block holds "$ <command>" lines, those lines are the
commands and the text under each is that command's output. Examples run in a
fresh copy of the repo, so leftovers from earlier runs (audit logs, memory files)
can't change the output.

Matching, line by line, after trimming blank lines at either end:
  - "..." in an expected line matches any text
  - timestamps (2026-07-12T22:08:55.457Z, 2026-07-12 21:50) match any timestamp
  - pydantic's "For further information visit https://errors.pydantic.dev/..."
    line is dropped from the actual output (its URL carries pydantic's version)

`python` in a command runs this interpreter. `cargo` commands reuse the
example's own target/ dir. 09_hello_adapter needs the mqtt-mcp binary (on PATH,
or MQTT_MCP_BIN); without it, it is reported as SKIP.

    python scripts/check_examples.py [NN ...]
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2}(\.\d+)?)?Z?")
PYDANTIC_URL = re.compile(
    r"^\s*For further information visit https://errors\.pydantic\.dev/"
)


def block_after(readme: str, heading: str) -> str | None:
    """The first fenced block after `heading`, without its fences."""
    m = re.search(
        rf"^{re.escape(heading)}\s*$(.*?)^```[^\n]*\n(.*?)^```", readme, re.M | re.S
    )
    return m.group(2) if m else None


def steps(readme: str) -> list[tuple[str, str]]:
    """(command, expected output) pairs."""
    expected = block_after(readme, "## Expected output") or ""
    if any(line.startswith("$ ") for line in expected.splitlines()):
        pairs, cmd, out = [], None, []
        for line in expected.splitlines():
            if line.startswith("$ "):
                if cmd:
                    pairs.append((cmd, "\n".join(out)))
                cmd, out = line[2:], []
            else:
                out.append(line)
        pairs.append((cmd, "\n".join(out)))
        return pairs
    run = block_after(readme, "## Run") or ""
    cmds = [c for c in run.splitlines() if c.strip() and not c.lstrip().startswith("#")]
    return [(c, expected if i == len(cmds) - 1 else "") for i, c in enumerate(cmds)]


def trim(lines: list[str]) -> list[str]:
    while lines and not lines[0].strip():
        lines = lines[1:]
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    return lines


def line_matches(expected: str, actual: str) -> bool:
    expected, actual = TIMESTAMP.sub("<time>", expected), TIMESTAMP.sub(
        "<time>", actual
    )
    pattern = ".*".join(re.escape(part) for part in expected.split("..."))
    return re.fullmatch(pattern, actual) is not None


def compare(expected: str, actual: str) -> list[str]:
    exp = trim(expected.splitlines())
    act = trim([l for l in actual.splitlines() if not PYDANTIC_URL.match(l)])
    problems = []
    for i in range(max(len(exp), len(act))):
        e = exp[i] if i < len(exp) else "<nothing>"
        a = act[i] if i < len(act) else "<nothing>"
        if i >= len(exp) or i >= len(act) or not line_matches(e, a):
            problems.append(
                f"    line {i + 1}\n      expected: {e}\n      actual:   {a}"
            )
    return problems


def run_example(src: Path, copy: Path) -> tuple[str, list[str]]:
    readme = (src / "README.md").read_text()
    env = dict(os.environ, CARGO_TARGET_DIR=str(src / "target"))
    if (src / "Cargo.toml").exists() and not (
        os.environ.get("MQTT_MCP_BIN") or shutil.which("mqtt-mcp")
    ):
        return "SKIP", [
            "    mqtt-mcp not found: cargo install mqtt-mcp, or set MQTT_MCP_BIN"
        ]
    problems = []
    for cmd, expected in steps(readme):
        argv = cmd.split()
        if argv[0] == "python":
            argv[0] = sys.executable
        proc = subprocess.run(  # nosec B603: commands come from this repo's READMEs
            argv, cwd=copy, env=env, capture_output=True, text=True, timeout=300
        )
        if proc.returncode != 0:
            tail = "\n".join(proc.stderr.strip().splitlines()[-5:])
            return "FAIL", [f"    `{cmd}` exited {proc.returncode}\n{tail}"]
        problems += compare(expected, proc.stdout)
    return ("FAIL" if problems else "OK"), problems


def main() -> int:
    only = set(sys.argv[1:])
    files = subprocess.run(  # nosec B603 B607
        ["git", "ls-files", "-co", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    failed = False
    with tempfile.TemporaryDirectory() as tmp:
        for f in files:
            dest = Path(tmp, f)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / f, dest)
        for src in sorted(p for p in ROOT.glob("[0-9][0-9]_*") if p.is_dir()):
            if only and src.name[:2] not in only:
                continue
            status, problems = run_example(src, Path(tmp, src.name))
            print(f"{status:4}  {src.name}")
            for p in problems[:5]:
                print(p)
            if len(problems) > 5:
                print(f"    ... and {len(problems) - 5} more lines differ")
            failed |= status == "FAIL"
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
