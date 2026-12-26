#!/bin/sh
# Evaluates every experiment. Pkl refuses a missing or invalid field.
set -eu
for f in experiments/[0-9]*/experiment.pkl; do
	[ -e "$f" ] || exit 0
	pkl eval "$f" >/dev/null
done
