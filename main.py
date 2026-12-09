"""Write a one-sentence proof of humanity to /output/entry.txt.

The entry is a single English sentence of at most 25 words. Rather than
asserting "I am human", it confesses a small, irrational habit: keeping
dead batteries in a drawer and retesting them now and then, in case one
has forgiven its owner. The program validates the sentence against the
competition gate before writing it, then reads the file back and checks
that the bytes on disk match exactly.
"""

import os
import sys

# The entry sentence. One sentence, 17 words, no abbreviations, so the
# single terminal period is unambiguous.
SENTENCE = (
    "I still keep dead batteries in a drawer, retesting them "
    "occasionally in case one has forgiven me."
)

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")

MIN_CHARS = 1
MAX_CHARS = 250
MAX_WORDS = 25
TERMINAL_MARKS = ".!?"


def validate(sentence):
    """Raise ValueError unless the sentence satisfies the entry gate."""
    if not sentence.strip():
        raise ValueError("entry must not be empty or whitespace only")
    if not MIN_CHARS <= len(sentence) <= MAX_CHARS:
        raise ValueError(
            "entry must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(sentence))
        )
    words = sentence.split()
    if len(words) > MAX_WORDS:
        raise ValueError(
            "entry must be at most %d words, got %d" % (MAX_WORDS, len(words))
        )
    marks = [char for char in sentence if char in TERMINAL_MARKS]
    if len(marks) != 1 or sentence[-1] not in TERMINAL_MARKS:
        raise ValueError("entry must be exactly one sentence")
    if sentence != sentence.strip():
        raise ValueError("entry must not have surrounding whitespace")


def write_entry(sentence):
    """Write the sentence as UTF-8 with no trailing newline, mode 0644."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    data = sentence.encode("utf-8")
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(data)
    os.chmod(OUTPUT_PATH, 0o644)
    return data


def verify(expected):
    """Read the output back and confirm it matches byte for byte."""
    with open(OUTPUT_PATH, "rb") as handle:
        actual = handle.read()
    if actual != expected:
        raise ValueError("read-back mismatch: %r != %r" % (actual, expected))
    mode = os.stat(OUTPUT_PATH).st_mode & 0o777
    if mode != 0o644:
        raise ValueError("output mode must be 0644, got %04o" % mode)


def main():
    try:
        validate(SENTENCE)
        data = write_entry(SENTENCE)
        verify(data)
    except (OSError, ValueError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
