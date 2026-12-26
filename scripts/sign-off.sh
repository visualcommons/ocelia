#!/bin/sh
# DCO sign-off, for the hooks in hk.pkl.
#
#   sign-off.sh add <message-file>     add the committer's sign-off if missing
#   sign-off.sh check <message-file>   fail if it is missing
#   sign-off.sh range <base> <head>    fail if any commit lacks its author's
set -eu

trailer() {
	name=$(git config user.name || true)
	email=$(git config user.email || true)
	if [ -z "$name" ] || [ -z "$email" ]; then
		echo "sign-off: set git config user.name and user.email" >&2
		exit 1
	fi
	echo "Signed-off-by: $name <$email>"
}

case ${1-} in
add)
	line=$(trailer)
	# interpret-trailers keeps the line above comments and the scissors line.
	grep -qxF "$line" "$2" ||
		git interpret-trailers --in-place --if-exists addIfDifferent --trailer "$line" "$2"
	;;
check)
	line=$(trailer)
	grep -qxF "$line" "$2" || {
		echo "sign-off: message lacks '$line'" >&2
		exit 1
	}
	;;
range)
	missing=0
	for c in $(git rev-list "$2..$3"); do
		want=$(git log -1 --format='%an <%ae>' "$c")
		git log -1 --format='%(trailers:key=Signed-off-by,valueonly,unfold)' "$c" |
			grep -qxF "$want" || {
			echo "sign-off: $c lacks 'Signed-off-by: $want'" >&2
			missing=1
		}
	done
	exit $missing
	;;
*)
	sed -n '2,6s/^# \{0,1\}//p' "$0" >&2
	exit 2
	;;
esac
