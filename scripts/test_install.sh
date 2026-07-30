#!/usr/bin/env bash

set -euo pipefail

repo_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
all_test_root="$(mktemp -d)"
single_test_root="$(mktemp -d)"

cleanup() {
  if [[ -n "$all_test_root" && -d "$all_test_root" ]]; then
    rm -rf -- "$all_test_root"
  fi
  if [[ -n "$single_test_root" && -d "$single_test_root" ]]; then
    rm -rf -- "$single_test_root"
  fi
}
trap cleanup EXIT

legacy_skills=(
  "xhs-trend-content"
  "xhs-daily-monitor"
  "xhs-competitor-research"
)
new_skills=(
  "xhs-trend-content-kimi-webbridge"
  "xhs-daily-monitor-kimi-webbridge"
  "xhs-competitor-research-kimi-webbridge"
)

mkdir -p "$all_test_root/skills"
for skill_name in "${legacy_skills[@]}"; do
  mkdir -p "$all_test_root/skills/$skill_name"
  printf 'legacy-sentinel:%s\n' "$skill_name" > "$all_test_root/skills/$skill_name/SENTINEL.txt"
done

CODEX_HOME="$all_test_root" "$repo_dir/install.sh" all

for skill_name in "${legacy_skills[@]}"; do
  expected="legacy-sentinel:$skill_name"
  actual="$(tr -d '\r\n' < "$all_test_root/skills/$skill_name/SENTINEL.txt")"
  [[ "$actual" == "$expected" ]] || {
    echo "Legacy Skill was modified: $skill_name" >&2
    exit 1
  }
done

for skill_name in "${new_skills[@]}"; do
  diff -qr "$repo_dir/$skill_name" "$all_test_root/skills/$skill_name"
done

if CODEX_HOME="$all_test_root" "$repo_dir/install.sh" all; then
  echo "Repeated installation should fail without overwriting targets." >&2
  exit 1
fi

for skill_name in "${new_skills[@]}"; do
  diff -qr "$repo_dir/$skill_name" "$all_test_root/skills/$skill_name"
done

CODEX_HOME="$single_test_root" "$repo_dir/install.sh" xhs-trend-content-kimi-webbridge
test -f "$single_test_root/skills/xhs-trend-content-kimi-webbridge/SKILL.md"
test "$(find "$single_test_root/skills" -name SKILL.md -type f | wc -l | tr -d ' ')" = "1"

echo "Validated side-by-side, non-overwriting installation for all and single Skill modes."
