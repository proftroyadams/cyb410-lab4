# CYB 410 Lab 4: fuzz a small parser and triage the crashes

50 points. Individual work. Due Monday, March 22, 2027, 11:59 PM Arizona time.
Plan on about six hours, including reading.

## Background
A fuzzer runs a program with many changed inputs and watches for failures. In this lab you fuzz `card.py`, a small Python parser for restaurant booking cards, then sort the failures, repair the causes and look for a flaw that never crashes.

Lecture 8 runs AFL++ on a C program. This lab uses a small Python fuzzer in its place, so that you can read the whole tool. You do not need AFL++ here. The ideas are the same:

- `seeds/` is the seed corpus, and `out/.../queue` is the queue.
- An edge is a jump from one line to another, recorded while the parser runs.
- `min` does the work of `afl-tmin`.
- An exception takes the place of a signal or a sanitizer report. `BadCard` is not a failure: it is the right answer to bad input.

Work only on this code.

## Setup
1. Create your own copy of the template repository. Set Visibility to Private, because GitHub starts with Public. Open your copy in Codespaces. The first start takes a few minutes. If asked whether you trust the folder, choose Trust Folder & Continue.
2. Run `make test`. Both tests pass.
3. Read the rules at the top of `card.py`, then read `fuzz.py`. Do not repair anything before Part 3.

## Part 1: run campaigns (12 points)
1. Run `python3 fuzz.py blind 40000 1` and `python3 fuzz.py guided 40000 1`. Repeat both with seeds 2 and 3. Put the edges, the queue and the crashes of all six runs in the table in `WRITEUP.md`. (4 points)
2. Look in `out/guided-1/queue`. Copy two inputs that were kept, and say what new part of the parser each one reached. Then say why the blind run throws such inputs away. (3 points)
3. The only seed has just a name. Add at least three valid cards of your own to `seeds/`, one card in each file, so that every record except the coupon appears. Leave the coupon out, to see whether the fuzzer finds it. Repeat the six runs in a second table. (3 points)
4. Compare the two tables. What helped more, the feedback or the seeds? (2 points)

## Part 2: triage (14 points)
The folder `saved/` holds 12 inputs from an earlier campaign. Everyone gets the same 12.

1. Run `make replay`. Each line shows the kind of failure and the calls that led to it.
2. Fill in `triage.csv`. In `cause`, use a short label of your own, and give inputs with the same cause the same label. In `failure`, copy the kind of failure. Two failures have one cause if one sensible repair stops both, so read the code: the place where the program fails is not always the place that is wrong. (8 points)
3. Take one input for each cause and shrink it with `python3 fuzz.py min saved/crash01` (use your own file name). Record the result. A few inputs are already as short as the tool can make them. If yours is, say so. (4 points)
4. A correct answer has four causes. On how many different lines do the 12 inputs fail? Explain the difference. (2 points)

## Part 3: repair (12 points)
Repair each cause in `card.py`, so that the bad card is refused with `BadCard`. (3 points for each of four causes)

- Repair the cause. Do not catch every exception, and do not refuse good cards.
- Add a test to `test_card.py` for each repair, with your shrunk input. It must fail before the repair and pass after it.
- At the end, `make test` passes and `make replay` reports no failure for all 12 inputs.

## Part 4: a wrong answer is not a crash (6 points)
One flaw is left, and it raises no exception. The rules at the top of `card.py` make a promise about the result.

1. Add that rule to `target.py`, as an `assert` about `result`. (2 points)
2. Run a guided campaign with your seeds. Shrink one input that breaks the rule and record it. (2 points)
3. Repair the flaw, add a test, and run the campaign again. (2 points)

## Part 5: explain (6 points)
In `WRITEUP.md`, in your own words (about 150 words):

1. Your last campaign found nothing. Write two or three sentences for a release note: what ran, with what seeds and limits, and what the result does not show. (2 points)
2. Before Part 4, how could the fuzzer run the faulty line thousands of times and report nothing? (2 points)
3. In a C program, a similar mistake can damage memory without stopping the program. What would you add to an AFL++ campaign, and why? (2 points)

## Submit in Canvas
A zip of `card.py`, `target.py`, `test_card.py`, `triage.csv`, your `seeds` folder and `WRITEUP.md`. If you used generative AI, name the tool and say how you used it. You must be able to explain everything you submit.
