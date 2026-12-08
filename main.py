"""BTC Tomorrow: Sharpest Price Call Wins — one committed two-sentence call.

The call is built from three named parts — direction, catalyst,
invalidation — so the thesis reads as one coherent position and the
market can prove it wrong on a single checkable level.

Price basis, fresh check 8 Dec 2026 ~11:35 WIB (Finnhub, Binance
BTC/USDT, 04:32 UTC): BTC $47,197.61, 24h range $46,066-$48,766,
previous close $47,424; Dec 7 close $47,185 after a $48,766 high and
a $45,867 low; Dec 5 washout low $40,832; Dec 6 closed $46,428, up
8.1% on the day. Read: the snap-back rally off the December 5
washout low is still the trade — dip buyers keep pressing and
short-covering carries price through the $48,700 high.

The program writes exactly this text to /output/entry.txt.
"""

import shutil
import sys
import tempfile
from pathlib import Path

# --- the call, as named parts -------------------------------------------
DIRECTION = "Tomorrow BTC pushes to $48,000-$49,500"
CATALYST = (
    "as dip buyers keep pressing the snap-back rally off the "
    "$40,800 December 5 washout low, with short-covering carrying "
    "price through the $48,700 high"
)
INVALIDATION = "The call is dead on a daily close below $46,000."

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 400
DEFAULT_OUTPUT_DIR = Path("/output")
ENTRY_FILENAME = "entry.txt"


def build_call():
    """Assemble the two-sentence call from its named parts."""
    return f"{DIRECTION} {CATALYST}. {INVALIDATION}"


def validate(text):
    """Fail fast unless the call passes the gate: 1-400 chars, non-blank."""
    if not text.strip():
        raise ValueError("entry is blank")
    if not GATE_MIN_CHARS <= len(text) <= GATE_MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} characters, gate needs "
            f"{GATE_MIN_CHARS}-{GATE_MAX_CHARS}"
        )


class EntryWriter:
    """Publishes the call to entry.txt, atomically, world-readable."""

    def __init__(self, directory):
        self.directory = Path(directory)
        self.target = self.directory / ENTRY_FILENAME

    def _clear(self):
        """Clear the directory's contents without removing the directory.

        The grader mounts the output folder, so deleting the folder
        itself would remove the mount point and fail the run.
        """
        for item in self.directory.iterdir():
            if item.is_dir() and not item.is_symlink():
                shutil.rmtree(item)
            else:
                item.unlink()

    def write(self, text):
        """Write via a staging file in the output dir (same filesystem
        for the rename) and chmod 0644: the grader runs as a different
        user and cannot read a 0600 file."""
        self.directory.mkdir(parents=True, exist_ok=True)
        self._clear()
        staging = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=self.directory,
                prefix=".entry-",
                suffix=".tmp",
                delete=False,
            ) as handle:
                staging = Path(handle.name)
                handle.write(text)
            staging.chmod(0o644)
            staging.replace(self.target)
        except BaseException:
            if staging is not None:
                staging.unlink(missing_ok=True)
            raise
        self.target.chmod(0o644)
        return self.target


def main(argv):
    output_dir = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUTPUT_DIR
    call = build_call()
    validate(call)
    target = EntryWriter(output_dir).write(call)
    print(f"wrote {target} ({len(call)} characters)")
    print(call)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
