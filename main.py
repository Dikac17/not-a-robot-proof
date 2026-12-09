"""Write the fixed not-a-robot-proof sentence to /output/entry.txt.

The program is deliberately deterministic and standard-library only:
it validates the embedded sentence against the entry gate, writes its
exact UTF-8 bytes (with no trailing newline), and verifies the result
by reading the file back and checking its permission mode.
"""

import os
import sys

ENTRY_TEXT = (
    "I still keep dead batteries in a drawer, retesting them "
    "occasionally in case one has forgiven me."
)
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")
EXPECTED_MODE = 0o644
MIN_CHARACTERS = 1
MAX_CHARACTERS = 250
MIN_WORDS = 1
MAX_WORDS = 25
SENTENCE_TERMINATORS = ".!?"


def validate_entry(text):
    """Return specific reasons the text fails the entry gate, if any.

    Each problem names the limit that was violated together with the
    observed value, so a failure points straight at what to fix.
    """
    problems = []
    character_count = len(text)
    if not MIN_CHARACTERS <= character_count <= MAX_CHARACTERS:
        problems.append(
            "entry is %d characters; the gate allows %d-%d"
            % (character_count, MIN_CHARACTERS, MAX_CHARACTERS)
        )
    if not text.strip():
        problems.append("entry must not be empty or whitespace only")
    word_count = len(text.split())
    if not MIN_WORDS <= word_count <= MAX_WORDS:
        problems.append(
            "entry has %d words; the gate allows at most %d"
            % (word_count, MAX_WORDS)
        )
    terminators = sum(text.count(mark) for mark in SENTENCE_TERMINATORS)
    if terminators != 1:
        problems.append(
            "entry has %d sentence terminators; exactly one is required"
            % terminators
        )
    elif not text.endswith("."):
        problems.append("the single sentence must end in a full stop")
    return problems


def write_entry(path, text):
    """Write exact UTF-8 bytes to path, creating its directory first."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    payload = text.encode("utf-8")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, EXPECTED_MODE)
    try:
        view = memoryview(payload)
        while view:
            written = os.write(descriptor, view)
            if written <= 0:
                raise OSError("short write while writing entry")
            view = view[written:]
    finally:
        os.close(descriptor)
    os.chmod(path, EXPECTED_MODE)
    return payload


def verify_output(path, payload):
    """Verify read-back bytes and permission mode for the output file."""
    with open(path, "rb") as handle:
        actual = handle.read()
    if actual != payload:
        raise OSError("read-back bytes do not match the entry text")
    mode = os.stat(path).st_mode & 0o777
    if mode != EXPECTED_MODE:
        raise OSError("output mode is %04o, expected 0644" % mode)


def main():
    """Validate, write, and verify the entry; return an exit status."""
    problems = validate_entry(ENTRY_TEXT)
    if problems:
        for problem in problems:
            print("error: " + problem, file=sys.stderr)
        return 1
    try:
        payload = write_entry(OUTPUT_PATH, ENTRY_TEXT)
        verify_output(OUTPUT_PATH, payload)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
