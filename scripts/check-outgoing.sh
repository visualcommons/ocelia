#!/bin/sh
# Every commit not yet on origin/main has a sign-off and a conventional message.
set -eu
scripts/sign-off.sh range origin/main HEAD
convco check origin/main..HEAD
