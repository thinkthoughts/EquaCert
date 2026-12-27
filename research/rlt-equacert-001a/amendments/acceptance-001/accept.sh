#!/usr/bin/env bash
# RLT-EQUACERT-001A Stage 1 · independent acceptance runner.
#
#   accept.sh WORK all            every stage in order
#   accept.sh WORK STAGE...       preflight fetch agda lean kernels finite negative report
#   accept.sh WORK extended       supplementary X01; needs RLT_APPROVE_X01=yes
#
# Run as an ordinary user, inside tmux. Everything is written under WORK. A finished step is
# skipped when a stage is started again; delete WORK/status/ID to repeat step ID on purpose.
# Installed binaries can be named with NANODA_BIN and OXILEAN_BIN; otherwise both are built.
# JOB_LIMIT (seconds, default 21600) bounds each step. The script judges nothing: evaluate.py does.
set -uo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
STUDY=$(cd "$HERE/../.." && pwd); S1=$STUDY/amendments/stage1; REPO=$(cd "$STUDY/../.." && pwd)
[ $# -ge 2 ] || { sed -n '2,13p' "$0"; exit 64; }
mkdir -p "$1"; W=$(cd "$1" && pwd); shift
SUBJECT=8636c25b2385105b7d54b54c5a6dae5416beee7f
RV_PIN=5b8a95e3541be478cee18e3a52305681daa41641
OXI_PIN=fb610ffe3c2b3228f0ce064af50f89efe50ba484
L4E_PIN=a3e35a584f59b390667db7269cd37fca8575e4bf
MAIN=QCert.Alt16RevCir.MainTheorem
MATHLIB_ROOTS="Mathlib.Algebra.BigOperators.Group.List.Basic Mathlib.Algebra.FreeMonoid.Basic Mathlib.Algebra.Group.End Mathlib.Algebra.Group.Equiv.Opposite Mathlib.Algebra.Group.Opposite Mathlib.Algebra.Group.Subgroup.Lattice Mathlib.Algebra.Group.Submonoid.Membership Mathlib.Data.List.OfFn Mathlib.GroupTheory.Congruence.Basic Mathlib.GroupTheory.SpecificGroups.Alternating Mathlib.Tactic.DeriveFintype"
JOB_LIMIT=${JOB_LIMIT:-21600}
mkdir -p "$W"/{logs,status,dl,tools,ev,scratch}
export PATH="$W/tools/lean/bin:$PATH" LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1
export Agda_datadir="$W/tools/agda-data" AGDA_DIR="$W/tools/agda-app"
export MATHLIB_CACHE_DIR="$W/dl/mathlib-cache" MATHLIB_NO_CACHE_ON_UPDATE=1
SUB=$W/subject

# step ID COMMAND...: run once, keep output and exit code. Never stops the script.
step() {
  local id=$1 t0=$SECONDS c; shift
  [ -f "$W/status/$id" ] && { echo "  $id kept: $(cat "$W/status/$id")"; return 0; }
  timeout -k 30 "$JOB_LIMIT" "$@" > "$W/logs/$id.log" 2>&1; c=$?
  echo "exit $c seconds $((SECONDS-t0))" | tee "$W/status/$id" | sed "s/^/  $id /"
}
clone() { [ -d "$3/.git" ] || { git init -q "$3" && git -C "$3" remote add origin "$1"; }
  git -C "$3" fetch -q --depth 1 origin "$2" && git -C "$3" -c advice.detachedHead=false checkout -q "$2" && git -C "$3" rev-parse HEAD; }
get() { [ -f "$W/dl/$2" ] || curl -fsSL --retry 3 -o "$W/dl/$2.part" "$1" && { [ -f "$W/dl/$2" ] || mv "$W/dl/$2.part" "$W/dl/$2"; }; echo "$3  $W/dl/$2" | sha256sum -c; }
inlean() { (cd "$SUB/Lean" && "$@"); }
agda_run() { # DIR extra-args... FILE ; DIR holds the Agda tree
  local d=$1; shift
  (cd "$d" && "$W/tools/agda/agda" --safe --no-default-libraries --library-file="$W/tools/libs" +RTS -M6G -RTS "$@"); }
probe() { # name: probe file against the checked tree
  mkdir -p "$W/scratch/$1"; cp "$S1/agda/$1.agda.txt" "$W/scratch/$1/$1.agda"
  (cd "$W" && "$W/tools/agda/agda" --safe --no-default-libraries --library-file="$W/tools/libs" -l standard-library-2.4 -l EucDomain \
    -WnoUnsupportedIndexedMatch -i agda-src -i agda-src/Agda -i "scratch/$1" +RTS -M6G -RTS "scratch/$1/$1.agda"); }
leanpath() { inlean lake env printenv LEAN_PATH; }
audit() { (cd "$W/scratch/lean" && LEAN_PATH="$(leanpath):$W/scratch/lean/o" lean --run Audit.lean "$@"); }
export -f clone get inlean agda_run probe leanpath audit
export W SUB S1 STUDY HERE SUBJECT MAIN MATHLIB_ROOTS

preflight() {
  step host bash -c '. /etc/os-release; echo "os $PRETTY_NAME"; uname -srm; echo "uid $(id -u)"; nproc; free -m; df -m "$W"; python3 -V; gcc --version | head -1; ldd --version | head -1; dpkg-query -W -f="\${Package} \${Version}\n" libc6-dev libgcc-11-dev libgcc-13-dev 2>/dev/null; rustc +1.97.0 -V; git --version; true'
  local bad=0 mem disk
  [ "$(id -u)" -ne 0 ] || { echo "  refuse: run as an ordinary user"; bad=1; }
  for t in git curl python3 gcc rustup tar xz zstd sha256sum timeout; do command -v $t >/dev/null || { echo "  missing: $t"; bad=1; }; done
  rustc +1.97.0 -V >/dev/null 2>&1 || { echo "  missing: Rust 1.97.0 (rustup toolchain install 1.97.0 --profile minimal)"; bad=1; }
  python3 -c 'import sys; sys.exit(sys.version_info < (3,8))' || { echo "  Python 3.8 or later needed"; bad=1; }
  mem=$(awk '/MemTotal/{print int($2/1024)}' /proc/meminfo); disk=$(df -Pm "$W" | awk 'NR==2{print $4}')
  [ "$mem" -ge 7000 ] || echo "  warning: $mem MiB of memory; the developer run had 7,900. A step killed for memory is BLOCKED."
  [ "$disk" -ge 15000 ] || { echo "  refuse: $disk MiB free, 15,000 needed"; bad=1; }
  (cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || { echo "  refuse: this handoff is not as sealed"; bad=1; }
  (cd "$STUDY/amendments" && sha256sum -c --quiet SHA256SUMS) || { echo "  refuse: the developer evidence is not as sealed"; bad=1; }
  python3 -I "$STUDY/tools/check_registration.py" || bad=1
  git -C "$REPO" rev-parse HEAD > "$W/ev/handoff-commit.txt"; echo "  handoff $(cat "$W/ev/handoff-commit.txt")"
  rm -f "$W/status/preflight-ok"; [ $bad -eq 0 ] || exit 1
  touch "$W/status/preflight-ok"
}

fetch() {
  step P01 bash -c 'clone https://github.com/thinkthoughts/EquaCert "$SUBJECT" "$SUB" && git -C "$SUB" rev-parse "HEAD^{tree}" HEAD:Agda HEAD:Lean && git -C "$SUB" ls-remote origin refs/heads/main'
  step P02 bash -c 'get https://zenodo.org/records/24562505/files/equacert-proofs.zip equacert-proofs.zip d2f44db55c15ed4c9ab7d696587c8753f8b300c3351cbabeaaa6fc9742abd7cd && rm -rf "$W/scratch/zip" && mkdir -p "$W/scratch/zip" && python3 -I -m zipfile -e "$W/dl/equacert-proofs.zip" "$W/scratch/zip" && cd "$W/scratch/zip/equacert-proofs" && sha256sum -c --quiet MANIFEST.sha256 && wc -l MANIFEST.sha256 && sha256sum paper.pdf'
  step agda-get bash -c 'get https://github.com/agda/agda/releases/download/v2.8.0/Agda-v2.8.0-linux.tar.xz agda.tar.xz 824081b8dcbe431289a50ac6bd83e451f390c51c3884ac7a8c4a5c0df2632faf && mkdir -p "$W/tools/agda" && tar -xJf "$W/dl/agda.tar.xz" -C "$W/tools/agda" && A=$(find "$W/tools/agda" -type f -name agda | head -1) && { [ "$A" = "$W/tools/agda/agda" ] || mv "$A" "$W/tools/agda/agda"; } && sha256sum "$W/tools/agda/agda" && "$W/tools/agda/agda" --version'
  step lean-get bash -c 'get https://github.com/leanprover/lean4/releases/download/v4.30.0/lean-4.30.0-linux.tar.zst lean.tar.zst 4dad74141c2c119ca1aa626656be83b8e14238afba97271fd7bf1eb3f081b319 && mkdir -p "$W/tools/lean" && zstd -dcq "$W/dl/lean.tar.zst" | tar -xf - -C "$W/tools/lean" --strip-components=1 && lean --version && sha256sum "$W/tools/lean/bin/lean" "$W/tools/lean/bin/leanchecker"'
  step P03a bash -c 'clone https://github.com/agda/agda-stdlib 2a5a0dec0a3cb5c87468ce101388a513d39dbf10 "$W/tools/stdlib-2.4" && clone https://github.com/onestruggler/EucDomain 948db98b7786196defa0e8c3851ce9ba2115684d "$W/tools/euc" && printf "%s\n" "$W/tools/stdlib-2.4/standard-library.agda-lib" "$W/tools/euc/EucDomain.agda-lib" > "$W/tools/libs"'
  step cache bash -c 'inlean lake exe cache get $MATHLIB_ROOTS'
  step P03b python3 -I "$HERE/tools/lake_pins.py" "$SUB/Lean"
  step P04 bash -c 'n=$( (find "$SUB/Lean/.lake/build" -name "*.olean" 2>/dev/null; find "$SUB" "$W/tools/stdlib-2.4" "$W/tools/euc" -name "*.agdai") | wc -l); echo "compiled files before the build: $n"; [ "$n" -eq 0 ]'
}

agda() {
  [ -d "$W/agda-src" ] || (cd "$SUB" && mkdir "$W/agda-src" && git archive HEAD | tar -xf - -C "$W/agda-src")
  step agda-setup bash -c 'mkdir -p "$Agda_datadir" "$AGDA_DIR"; "$W/tools/agda/agda" --setup; "$W/tools/agda/agda" --print-agda-data-dir'
  step A01 bash -c 'agda_run "$W/agda-src" Agda/Examples/Groups/Alt16-RevCir/MainTheorem.agda'
  step A03 bash -c 'probe A03Probe'
  step A05 python3 -I "$HERE/tools/agda_census.py" "$W/logs/A01.log" "$W" "$W/ev/agda-census.json"
}

lean() {
  step L01 bash -c 'inlean lake build "$MAIN"'
  mkdir -p "$W/scratch/lean/o"; for f in "$S1"/lean/*.lean.txt; do cp "$f" "$W/scratch/lean/$(basename "$f" .txt)"; done
  step L03 bash -c 'inlean lake env lean "$W/scratch/lean/L03_Probe.lean"'
  step L05 bash -c 'audit $MAIN $MAIN.soundR $MAIN.completeR $MAIN.presentationR $MAIN.complete₁ $MAIN.complete₂ $MAIN.complete₃'
  step L07 bash -c 'n=0; bad=0; for f in $(cd "$SUB/Lean/.lake/build/lib/lean" && find QCert -name "*.olean" | sort); do m=$(echo "${f%.olean}" | tr / .); inlean lake env leanchecker "$m"; c=$?; echo "$c $m"; n=$((n+1)); [ $c -eq 0 ] || bad=$((bad+1)); done; echo "modules $n failed $bad"; [ $bad -eq 0 ]'
}

kernels() {
  step l4e bash -c 'clone https://github.com/leanprover/lean4export "$0" "$W/tools/l4e" && cd "$W/tools/l4e" && lake build && sha256sum .lake/build/bin/lean4export' "$L4E_PIN"
  step export bash -c 'inlean lake env "$W/tools/l4e/.lake/build/bin/lean4export" $MAIN -- $MAIN.completeR $MAIN.soundR > "$W/ev/rev.export" && sha256sum "$W/ev/rev.export"'
  step canon python3 -I "$HERE/tools/canon_export.py" "$W/ev/rev.export" "$W/ev/inventory.tsv"
  if [ -z "${NANODA_BIN:-}" ]; then
    step nanoda-build bash -c 'clone https://github.com/thinkthoughts/rlt-rv "$0" "$W/tools/rv" && rm -rf "$W/tools/nanoda" && sh "$W/tools/rv/backends/nanoda/build.sh" pinned "$W/tools/nanoda"' "$RV_PIN"
    NANODA_BIN=$W/tools/nanoda/rlt-oxi-nanoda-perdecl; fi
  if [ -z "${OXILEAN_BIN:-}" ]; then
    step oxilean-build bash -c 'clone https://github.com/thinkthoughts/oxilean "$0" "$W/tools/oxi" && cd "$W/tools/oxi" && RUSTUP_TOOLCHAIN=1.97.0 bash rlt-oxi-001/baseline.sh "$W/tools/oxi-out" --skip-tests' "$OXI_PIN"
    OXILEAN_BIN=$W/tools/oxi-out/oxilean-verify; fi
  export NANODA_BIN OXILEAN_BIN
  step identity bash -c 'sha256sum "$NANODA_BIN" "$OXILEAN_BIN"; for b in "$NANODA_BIN" "$OXILEAN_BIN"; do echo "comment $(readelf -p .comment "$b" 2>/dev/null | grep -oE "GCC: .*")"; done; "$OXILEAN_BIN" --version'
  sed "s#EXPORT_PATH#$W/ev/rev.export#" "$HERE/tools/nanoda-config.json" > "$W/ev/nanoda.json"
  step L08 bash -c '"$NANODA_BIN" "$W/ev/nanoda.json" > "$W/ev/nanoda.jsonl"'
  cp "$W/ev/rev.export" "$W/ev/rev.ndjson"
  step L08b bash -c '"$OXILEAN_BIN" --quiet --no-color --limits corpus --decl-timeout none --json-full --json "$W/ev/oxilean.json" "$W/ev/rev.ndjson"'
  rm -f "$W/ev/rev.ndjson"
}

finite() { step S bash -c 'python3 -I "$S1/tools/compare.py" "$SUB" "$W/ev/finite"'; }

negative() {
  for n in N05 N06 N07; do step "$n-agda" bash -c "probe ${n}Probe"; done
  step fault-files python3 -I "$HERE/tools/make_faults.py" "$SUB" "$W/agda-src" "$W/scratch"
  local M=Agda/Examples/Groups/Alt16-RevCir/MainTheorem.agda
  step N02 bash -c 'agda_run "$W/scratch/agda-false-r7" "$0"' $M
  step N14-agda bash -c 'agda_run "$W/scratch/agda-no-r7" "$0"' $M
  step N13-memory bash -c 'cp -r "$W/scratch/agda-no-r7" "$W/scratch/agda-mem" && rm -rf "$W/scratch/agda-mem/_build" && cp "$SUB/Agda/Examples/Groups/Alt16-RevCir/Theory.agda" "$W/scratch/agda-mem/Agda/Examples/Groups/Alt16-RevCir/" && cd "$W/scratch/agda-mem" && "$W/tools/agda/agda" --safe --no-default-libraries --library-file="$W/tools/libs" +RTS -M60M -RTS "$0"' $M
  step N13-time bash -c 'rm -rf "$W/scratch/agda-mem/_build"; cd "$W/scratch/agda-mem" && timeout 5 "$W/tools/agda/agda" --safe --no-default-libraries --library-file="$W/tools/libs" "$0"' $M
  step N01 bash -c 'inlean lake env lean "$W/scratch/N01_Theory.lean"'
  step N03 bash -c 'cd "$W/scratch/lean" && LEAN_PATH="$(leanpath)" lean -o o/N03_Sorry.olean N03_Sorry.lean && audit N03_Sorry RLT.unfinished'
  step N04 bash -c 'cd "$W/scratch/lean" && lean -o o/N04_LookAlike.olean N04_LookAlike.lean && audit N04_LookAlike QCert.lookAlike'
  step N07-lean bash -c 'inlean lake env lean "$W/scratch/lean/N07_WrongTheorem.lean"'
  step N14-lean bash -c 'rm -rf "$W/scratch/lean-no-r7" && cp -a "$SUB/Lean" "$W/scratch/lean-no-r7" && cp "$W/scratch/N14_Theory.lean" "$W/scratch/lean-no-r7/QCert/Alt16RevCir/Theory.lean" && cd "$W/scratch/lean-no-r7" && lake build "$MAIN"'
  rm -rf "$W/scratch/lean-no-r7"
}

extended() {
  [ "${RLT_APPROVE_X01:-}" = yes ] || { echo "  X01 is supplementary and needs Dan's approval: RLT_APPROVE_X01=yes"; return 0; }
  export NANODA_BIN=${NANODA_BIN:-$W/tools/nanoda/rlt-oxi-nanoda-perdecl}
  step X01-export bash -c 'inlean lake env "$W/tools/l4e/.lake/build/bin/lean4export" $MAIN -- $MAIN.completeR $MAIN.soundR $MAIN.presentationR $MAIN.complete₁ $MAIN.complete₂ $MAIN.complete₃ $MAIN.presentation₁ $MAIN.presentation₂ $MAIN.presentation₃ > "$W/ev/x01.export" && sha256sum "$W/ev/x01.export"'
  sed "s#EXPORT_PATH#$W/ev/x01.export#" "$HERE/tools/nanoda-config.json" > "$W/ev/x01.json"
  step X01 bash -c '"$NANODA_BIN" "$W/ev/x01.json" > "$W/ev/x01.jsonl"'
}

report() {
  rm -f "$W/status/P05"
  step P05 bash -c 'git -C "$SUB" diff --quiet HEAD && [ -z "$(git -C "$SUB" status --porcelain --untracked-files=no)" ] && git -C "$SUB" rev-parse HEAD && git -C "$SUB" ls-remote origin refs/heads/main'
  python3 -I "$HERE/tools/evaluate.py" "$W" "$HERE"; local c=$?
  local T=$W/rlt-equacert-001a-acceptance.tar.gz
  (cd "$W" && gzip -9nkf ev/nanoda.jsonl ev/inventory.tsv ev/oxilean.json 2>/dev/null; find logs status ev -type f ! -name "*.export" ! -name "*.jsonl" ! -name inventory.tsv ! -name oxilean.json | sort | xargs sha256sum > SHA256SUMS \
    && tar --sort=name --owner=0 --group=0 --numeric-owner -czf "$T" -T <(awk '{print $2}' SHA256SUMS) SHA256SUMS RESULT.md results.json)
  sha256sum "$T"; ls -l "$T"
  return $c
}

[ "$1" = all ] && set -- preflight fetch agda lean kernels finite negative report
for s in "$@"; do
  [ "$s" = preflight ] || [ -f "$W/status/preflight-ok" ] || { echo "run preflight first"; exit 1; }
  case $s in preflight|fetch|agda|lean|kernels|finite|negative|extended|report) echo "== $s"; $s || exit $? ;; *) echo "unknown stage: $s"; exit 64 ;; esac
done
