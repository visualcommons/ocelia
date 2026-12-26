#!/bin/sh
# Checks every experiment against the schema and renders its README.md.
set -eu
pkl eval experiments/Sources.pkl >/dev/null
for f in experiments/[0-9]*/experiment.pkl; do
	[ -e "$f" ] || exit 0
	pkl eval "$f" -o "$(dirname "$f")/README.md"
done
