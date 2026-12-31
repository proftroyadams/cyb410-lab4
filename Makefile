demo:
	python3 fuzz.py guided

test:
	python3 -m unittest

replay:
	python3 fuzz.py replay saved/*

.PHONY: demo test replay
