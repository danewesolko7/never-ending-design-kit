#!/usr/bin/env bash
# Short kit gate for CI and local checks: setup cache, kitcheck, explorer rebuild matches committed pages,
# sample fixture builds, and comply.py --plan passes. Does not launch Chromium or run pass.py.
# Full studio checks stay in selftest.sh. Exit 1 on any failure.
set -euo pipefail
K="$(cd "$(dirname "$0")/.." && pwd)"
KR="$(cd "$K/.." && pwd)"
[ -f "$KR/.node" ] || { echo "smoke: run tools/setup.sh first"; exit 1; }
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
W="$T/kit"
mkdir -p "$W"
rsync -a --exclude=/projects --exclude=/studio --exclude=/engine/out --exclude=/.current --exclude=/.git "$KR/" "$W/"
cp -R "$W/studio.example" "$W/studio"
mkdir -p "$W/projects"
cp -R "$W/engine/fixtures/sample" "$W/projects/fx"
export KIT_HOME="$W" KIT_PROJECT=fx NODE_PATH="$(cat "$KR/.node")"
cd "$W/engine"
python3 - <<'PY'
import json
f = "../projects/fx/brief.json"
d = json.load(open(f))
d["project"] = "fx"
json.dump(d, open(f, "w"))
PY

fail() { echo "FAIL  $1"; echo "$2" | tail -8 | sed 's/^/      /'; exit 1; }
pass() { echo "PASS  $1"; }

out="$(bash tools/kitcheck.sh 2>&1)" || fail "kitcheck.sh" "$out"
pass "kitcheck.sh"

out="$(python3 tools/explorer.py --build 2>&1)" || fail "explorer.py --build" "$out"
pass "explorer.py --build"

# Rebuild must match the committed explorer pages (kitcheck writes into the throwaway copy).
if ! diff -rq "$KR/engine/explorer" "$W/engine/explorer" >/tmp/smoke-explorer-diff.$$ 2>&1; then
  fail "explorer rebuild matches committed pages" "$(cat /tmp/smoke-explorer-diff.$$)"
fi
rm -f /tmp/smoke-explorer-diff.$$
pass "explorer rebuild matches committed pages"

for page in index.html controls.html components.html jurisdictions.html; do
  [ -f "explorer/$page" ] || fail "explorer page $page" "missing explorer/$page"
done
grep -q 'href="/controls.html"' explorer/index.html || fail "explorer rail" "index missing Controls"
grep -q 'href="/components.html"' explorer/index.html || fail "explorer rail" "index missing Components"
grep -q 'class="nav nav--child" href="/jurisdictions.html"' explorer/index.html || fail "explorer rail" "index missing Compliance under Controls"
python3 - <<'PY' || fail "explorer rail" "Compliance is not directly under Controls"
from pathlib import Path
html = Path("explorer/index.html").read_text()
nav = html.split('<nav aria-label="Explorer">', 1)[1].split("</nav>", 1)[0]
controls = nav.find('href="/controls.html"')
compliance = nav.find('href="/jurisdictions.html"')
components = nav.find('href="/components.html"')
assert 0 <= controls < compliance < components
PY
pass "explorer rail Controls, Compliance, Components"

out="$(python3 tools/build.py --all 2>&1)" || fail "build.py --all" "$out"
[ -f ../projects/fx/out/site/home.html ] || fail "build.py --all" "home.html missing"
pass "build.py --all"

out="$(python3 tools/comply.py --plan 2>&1)" || fail "comply.py --plan" "$out"
pass "comply.py --plan"

mkdir -p "$W/projects/civic"
cat > "$W/projects/civic/brief.json" <<'EOF'
{"project":"civic","site_name":"City services","site_url":"https://example.gov","lang":"en","wcag":"AA","lean_mode":true,"compliance":{"jurisdictions":["US"],"sector":"public","ecommerce":false,"accounts":false,"forms_personal_data":true,"newsletter":false,"children":false,"sells_or_shares":false,"third_parties":[],"security_contact":"mailto:security@example.gov","legal_review":"pending"}}
EOF
out="$(KIT_PROJECT=civic python3 tools/civic_site.py 2>&1)" || fail "civic_site.py" "$out"
out="$(KIT_PROJECT=civic python3 tools/build.py --all 2>&1)" || fail "civic build" "$out"
[ -f ../projects/civic/out/site/home.html ] || fail "civic build" "home.html missing"
[ -f ../projects/civic/out/site/permit-confirmation.html ] || fail "civic build" "permit confirmation missing"
[ -f ../projects/civic/out/site/records-status.html ] || fail "civic build" "records status missing"
grep -q 'type="radio"' ../projects/civic/out/site/permit-question.html || fail "civic journeys" "permit question has no radio"
grep -q '<form' ../projects/civic/out/site/permit-question.html || fail "civic journeys" "permit question has no form"
grep -q 'privacy.html' ../projects/civic/out/site/permit-question.html || fail "civic journeys" "permit question form has no privacy link"
grep -q 'k-summary-list' ../projects/civic/out/site/permit-check.html || fail "civic journeys" "check answers has no summary list"
grep -q '\$40.00' ../projects/civic/out/site/fees.html || fail "civic journeys" "fees page has no amount"
grep -q 'type="radio"' ../projects/civic/out/site/permiso-pregunta.html || fail "civic journeys" "Spanish permit question has no radio"
pass "civic_site.py builds a first site"

out="$(KIT_PROJECT=civic python3 tools/comply.py 2>&1)" || fail "civic comply" "$out"
pass "civic site passes comply"

echo "smoke: all steps pass"
