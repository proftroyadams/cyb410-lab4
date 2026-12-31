"""What the fuzzer runs. BadCard is the expected answer to bad input. Anything else is a failure."""
import card


def target(text):
    try:
        result = card.read(text)
    except card.BadCard:
        return
    # Part 4: add your rule about `result` here.
