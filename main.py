#!/usr/bin/env python3
"""Wi-Fi-dies backup-plan entry: Morse code through the wall.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 240 characters,
      not only white space.
    * The entry is one funny sentence stating a plan for
      when the Wi-Fi dies completely.

How the judge ranks sentences, most important first:
    1. A funny single sentence that states a plan for when
       the Wi-Fi dies; anything off that subject loses.
    2. The joke lands on a specific, surprising idea, not
       a shrug about being bored.
    3. One sentence, no links, no account names, no
       personal details, no file references.
    4. Reads cleanly aloud, crisp wording, no filler.
    5. Amusing enough to repeat to a friend.

Candidate adjudication against those five criteria:
    * Funeral draft: "When the Wi-Fi dies, I hold a tiny
      funeral for the router, then move in with the
      neighbor whose password never changed." The funeral
      image is specific, but the plan's second half leans
      on a password gag the judge has read a thousand
      times (criterion 2), and "move in" is a shrug
      dressed as a plan (criterion 1).
    * Library draft: "When the Wi-Fi dies, I march the
      family to the library and tell the kids the
      internet lives there now, in the atlas section."
      Warm and specific, but the laugh is gentle rather
      than surprising (criterion 2), and it needs the
      kids explained before it lands (criterion 4).
    * Morse draft, the winner: the plan is a mechanism,
      not a mood — knock HELP on the wall in Morse code
      until the neighbor's teenager comes over and fixes
      the router just to make the knocking stop. It is a
      stated plan with a goal (criterion 1), the idea is
      specific and surprising (criterion 2), it is one
      clean sentence with nothing banned in it
      (criterion 3), it reads aloud in one breath
      (criterion 4), and "knock HELP in Morse until the
      teenager fixes it" is exactly the kind of line a
      listener repeats (criterion 5).

Why the winner's exact wording is locked:
    * "When the Wi-Fi dies" puts the outage in the first
      four words, so criterion 1 is met before the joke.
    * "knock HELP on the wall in Morse code" is the
      surprising mechanism: a distress signal aimed at
      the one person who can actually help.
    * "the neighbor's teenager" names the only known
      cure for a dead router, which is the recognition
      laugh.
    * "just to make the knocking stop" closes on motive:
      the fix is not kindness, it is surrender, and that
      is the punchline.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 240

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
OUTAGE_OPENING = "When the Wi-Fi dies"
MECHANISM = "knock HELP on the wall in Morse code"
CURE = "the neighbor's teenager comes over and fixes our router"
PUNCHLINE = "just to make the knocking stop"

ENTRY = (
    "When the Wi-Fi dies, I knock HELP on the wall in Morse code "
    "until the neighbor's teenager comes over and fixes our router "
    "just to make the knocking stop."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and a single clean sentence.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    assert text.count(".") == 1 and text.endswith(".")
    # Criterion 1: outage first, then a stated plan.
    assert text.startswith(OUTAGE_OPENING)
    assert "I knock" in text and "until" in text
    # Criterion 2: the surprising mechanism and its cure,
    # arriving in order, mechanism before cure before motive.
    assert MECHANISM in text
    assert CURE in text
    assert PUNCHLINE in text
    assert text.index(MECHANISM) < text.index(CURE)
    assert text.index(CURE) < text.index(PUNCHLINE)
    # Criterion 3: no links, no account names, no file refs.
    assert "http" not in text and "www." not in text
    assert "@" not in text and ".txt" not in text
    # Criterion 4: crisp enough to read aloud in one breath.
    assert len(text.split()) <= 32, len(text.split())
    # Criterion 5: the repeatable core survives any trim.
    assert "Morse code" in text and "teenager" in text
    # Second-pass hardening (added after the first local
    # run): the distress signal must stay the uppercase
    # Morse word HELP, the sentence must carry no second
    # terminal punctuation, and the plan's verb chain
    # (knock -> fixes -> stop) must stay in that order so
    # the cause-and-effect reads in one pass.
    assert " HELP " in text and "help" not in text
    assert "!" not in text and "?" not in text and ";" not in text
    assert text.index("knock") < text.index("fixes") < text.index("stop")
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
