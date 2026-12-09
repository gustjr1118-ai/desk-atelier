#!/usr/bin/env bash
# DESK ATELIER — GitHub 퍼블리시 스크립트
# 사용법:  bash tools/publish.sh [owner/repo]
# 전제:    gh 로그인 상태, 해당 이름의 빈 저장소가 이미 만들어져 있어야 합니다.
#          (Pickle GitHub 앱에는 저장소 생성 권한이 없어 저장소는 웹에서 먼저 만들어야 합니다.)
set -euo pipefail

REPO="${1:-gustjr1118-ai/desk-atelier}"
cd "$(dirname "$0")/.."

echo "▶ 대상 저장소: $REPO"

if ! gh repo view "$REPO" >/dev/null 2>&1; then
  echo "✗ $REPO 저장소가 없습니다."
  echo "  https://github.com/new 에서 이름을 desk-atelier, Public, README 없이 생성한 뒤 다시 실행하세요."
  exit 1
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/${REPO}.git"
fi

git push -u origin main

echo "▶ GitHub Pages 활성화 (main / root)"
if gh api "repos/${REPO}/pages" >/dev/null 2>&1; then
  echo "  이미 활성화되어 있습니다."
else
  gh api -X POST "repos/${REPO}/pages" \
    -f "source[branch]=main" -f "source[path]=/" >/dev/null
  echo "  활성화 요청 완료."
fi

echo "▶ 빌드 상태 확인 (최대 3분)"
for i in $(seq 1 18); do
  STATUS=$(gh api "repos/${REPO}/pages" --jq '.status' 2>/dev/null || echo "unknown")
  echo "  [$i] status=$STATUS"
  if [ "$STATUS" = "built" ]; then break; fi
  sleep 10
done

URL=$(gh api "repos/${REPO}/pages" --jq '.html_url' 2>/dev/null || echo "")
echo "▶ 배포 주소: ${URL:-https://$(echo "$REPO" | cut -d/ -f1).github.io/$(echo "$REPO" | cut -d/ -f2)/}"
