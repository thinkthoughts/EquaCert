#!/usr/bin/env bash
# RLT-EQUACERT-001A X01: wider Nanoda export, run beside a finished acceptance run.
#
#   x01.sh BASE BASE_ARCHIVE_SHA256 OUT
#
# BASE is the finished work directory of accept.sh. OUT must not exist and must lie outside BASE.
# Nothing in the evidence of BASE is written. NANODA_BIN names another Nanoda binary if one was used.
set -uo pipefail
[ $# -eq 3 ] || { sed -n '2,8p' "$0"; exit 64; }
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); A1=$HERE/../acceptance-001
B=$(cd "$1" && pwd) || exit 1; WANT=$2
die() { echo "refuse: $*"; exit 1; }
[ ! -e "$3" ] || die "$3 exists; a new attempt needs a new directory"
P=$(cd "$(dirname "$3")" && pwd) || exit 1; O=$P/$(basename "$3")
case $O/ in "$B"/*) die "OUT lies inside BASE" ;; esac
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || die "this amendment is not as sealed"
(cd "$A1" && sha256sum -c --quiet SHA256SUMS) || die "the acceptance handoff is not as sealed"
T=$B/rlt-equacert-001a-acceptance.tar.gz
[ "$(sha256sum < "$T" | cut -c1-64)" = "$WANT" ] || die "the base archive has another digest"
(cd "$B" && sha256sum -c --quiet SHA256SUMS) || die "the base evidence is not as archived"
python3 -I -c 'import json,sys; v=json.load(open(sys.argv[1]))["verdict"]; print("base verdict", v); sys.exit(not v.startswith("REPLAY_PASS"))' "$B/results.json" || die "the base run did not pass"
snap() { (cd "$B" && find logs status ev RESULT.md results.json SHA256SUMS "$(basename "$T")" -type f | LC_ALL=C sort | xargs -d '\n' sha256sum); }
mkdir "$O" && mkdir "$O"/{logs,ev}; snap > "$O/ev/base-before.sha256"
export PATH="$B/tools/lean/bin:$PATH" LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1
N=${NANODA_BIN:-$B/tools/nanoda/rlt-oxi-nanoda-perdecl}; M=QCert.Alt16RevCir.MainTheorem
step() { local id=$1 t0=$SECONDS c; shift; timeout -k 30 "${JOB_LIMIT:-21600}" "$@" 2> "$O/logs/$id.err"; c=$?; echo "$id $c $((SECONDS-t0))" | tee -a "$O/ev/steps.txt" >&2; return $c; }
git -C "$HERE" rev-parse HEAD > "$O/ev/commit.txt"; sha256sum "$N" "$B/tools/l4e/.lake/build/bin/lean4export" > "$O/ev/binaries.sha256"
cd "$B/subject/Lean" || exit 1
step export lake env "$B/tools/l4e/.lake/build/bin/lean4export" $M -- $M.completeR $M.soundR $M.presentationR $M.complete₁ $M.complete₂ $M.complete₃ $M.presentation₁ $M.presentation₂ $M.presentation₃ > "$O/x01.export"
cd "$O"; sha256sum x01.export > ev/export.sha256
step canon python3 -I "$A1/tools/canon_export.py" x01.export ev/inventory.tsv > ev/canon.json
sed "s#EXPORT_PATH#$O/x01.export#" "$A1/tools/nanoda-config.json" > ev/nanoda.json
step nanoda "$N" ev/nanoda.json > ev/nanoda.jsonl
snap > ev/base-after.sha256
python3 -I "$HERE/x01_evaluate.py" "$O" "$B" "$HERE"; c=$?
gzip -9n ev/inventory.tsv ev/nanoda.jsonl
find logs ev RESULT.md results.json -type f | LC_ALL=C sort | xargs sha256sum > SHA256SUMS
tar --sort=name --owner=0 --group=0 --numeric-owner -czf rlt-equacert-001a-x01.tar.gz -T <(awk '{print $2}' SHA256SUMS) SHA256SUMS
sha256sum rlt-equacert-001a-x01.tar.gz; exit $c
