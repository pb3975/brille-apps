#!/bin/bash
# export-eye.sh FILE.iris OUT.png [SIDE]: the picture alone, as Iris exports it. Both paths have to be absolute.
set -euo pipefail
cd "$(dirname "$0")/../.."
program=build/o3/iris; [ "${FILM_PROVED:-}" != 1 ] || program=bazel-bin/iris/iris
mkdir -p "$(dirname "$2")"
rm -f "$2"
# Iris writes the file on a thread of its own. `wake` gives it 5 seconds for that, and then fails, since Iris wakes nobody.
printf 'key ctrl+o\nsettle\ntype %s\nkey Enter\nsettle\nkey ctrl+e\nsettle\nclick export/side/%s\nsettle\nclick export/go\nsettle\nkey ctrl+a\ntype %s\nkey Enter\nsettle\nwake 5\n' "$1" "${3:-3}" "$2" \
  | "$program" --size 1600x900 --script - > /dev/null 2>&1 || true
[ -s "$2" ] || { echo "export-eye.sh: Iris wrote no $2" >&2; exit 1; }
