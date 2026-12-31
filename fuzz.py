"""A small fuzzer. You do not need to change this file, but do read it.

    python3 fuzz.py blind  [runs] [seed]    change the seeds, learn nothing
    python3 fuzz.py guided [runs] [seed]    keep each input that reaches something new
    python3 fuzz.py replay FILE...          run saved inputs and show where each one fails
    python3 fuzz.py min FILE                cut an input down while it still fails the same way
"""
import random
import sys
import traceback
from pathlib import Path

import card
from target import target

HERE = Path(__file__).parent
LETTERS = [chr(n) for n in range(32, 127)]


def run(text):
    """Run the target once. Return the edges it took (jumps between lines) and its failure."""
    edges, last = set(), [0]

    def trace(frame, event, _arg):
        if frame.f_code.co_filename != card.__file__:
            return None
        edges.add((last[0], frame.f_lineno))
        last[0] = frame.f_lineno
        return trace

    sys.settrace(trace)
    try:
        target(text)
        return edges, None
    except Exception as error:
        return edges, error
    finally:
        sys.settrace(None)


def where(error):
    """The failure in one line: kind of error, then the calls that led to it."""
    calls = [f"{f.name}:{f.lineno}" for f in traceback.extract_tb(error.__traceback__) if f.name not in ("run", "trace")]
    return f"{type(error).__name__} at " + " > ".join(calls)


def change(text, rng):
    """One to three small random changes."""
    for _ in range(rng.randint(1, 3)):
        at = rng.randint(0, len(text))
        kind = rng.randint(0, 3)
        if kind == 0:
            text = text[:at] + text[at + 1:]
        elif kind == 1:
            text = text[:at] + rng.choice(LETTERS) + text[at:]
        elif kind == 2:
            text = text[:at] + rng.choice(LETTERS) + text[at + 1:]
        else:
            start = rng.randint(0, len(text))
            text = text[:at] + text[start:start + rng.randint(1, 8)] + text[at:]
    return text[:200]


def campaign(mode, runs=20000, seed=1):
    rng = random.Random(seed)
    queue = [p.read_text().rstrip("\n") for p in sorted((HERE / "seeds").iterdir())]
    seen, seen_failing, crashes = set(), set(), []
    for text in queue:
        seen |= run(text)[0]
    for n in range(1, runs + 1):
        text = change(rng.choice(queue), rng)
        edges, error = run(text)
        if error:
            if edges - seen_failing:
                crashes.append((n, text))
            seen_failing |= edges
        elif edges - seen and mode == "guided":
            queue.append(text)
        seen |= edges
    out = HERE / "out" / f"{mode}-{seed}"
    for folder, items in (("queue", enumerate(queue)), ("crashes", crashes)):
        (out / folder).mkdir(parents=True, exist_ok=True)
        for old in (out / folder).iterdir():
            old.unlink()
        for n, text in items:
            (out / folder / f"{n:06}").write_text(text)
    print(f"{mode}, seed {seed}: {runs} runs, {len(seen)} edges, {len(queue)} in the queue, {len(crashes)} crashes saved")


def minimize(path):
    text = Path(path).read_text().rstrip("\n")
    error = run(text)[1]
    if not error:
        return print("this input does not fail")
    goal, size, at = where(error), len(text), 0
    while size > 0:  # try to cut long pieces first, then shorter ones
        shorter = text[:at] + text[at + size:]
        again = run(shorter)[1]
        if again and where(again) == goal:
            text, size, at = shorter, len(shorter), 0
        elif at + size < len(text):
            at += 1
        else:
            size, at = size - 1, 0
    print(f"{text}\n{goal}")


def main(mode="", *rest):
    if mode in ("blind", "guided"):
        campaign(mode, *map(int, rest))
    elif mode == "replay":
        for name in rest:
            error = run(Path(name).read_text().rstrip("\n"))[1]
            print(f"{Path(name).name}: {where(error) if error else 'no failure'}")
    elif mode == "min" and rest:
        minimize(rest[0])
    else:
        print(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
