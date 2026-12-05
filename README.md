# mulkko-web — 물꼬 설치 사이트

https://mulkko.d-t-it.com · 앱 저장소는 비공개 `nemodleo/mulkko`. 이 저장소는 공개(설치 파일을 GitHub 릴리스 자산으로 두기 위해).

- 만들기: `npm run build`(= `python3 tools/build.py`) — `src/` 틀 + `release.json` → `web/`·`worker/release.js`
- 로컬: `npm run dev`(wrangler dev, http://127.0.0.1:8787)
- 배포: push → Cloudflare Workers Builds(`npm run build` → `npm run deploy`, 끝에 IndexNow)
- 새 판: 앱 저장소에서 `make release SITE=../mulkko-web` — `release.json`·피드를 고치고 `gh release create … -R nemodleo/mulkko-web` 명령을 보여 준다
- 설치 파일 주소: `/download/mac`·`/download/ios`(지금 판), `/download/Mulkko-<버전>.dmg|.ipa`(버전 고정) → 워커가 릴리스 자산으로 302
- 피드: `/version.json`(맥 앱 새 버전 확인), `/sidestore.json`(SideStore 소스)
- 방문 통계: Workers Builds 환경 값 `CF_BEACON_TOKEN`(Cloudflare Web Analytics, 쿠키 없음) — 비우면 비컨을 넣지 않는다
- 연락: `CONTACT` 한 줄, 바꿀 때 `tools/set_contact.sh 새주소`
- 개인정보 처리방침: `src/privacy.html`(앱이 보내는 것이 생기면 같은 커밋에서 고치고 `tools/build.py`의 PRIVACY_DATE를 바꾼다)
- servicekit 기록: `servicekit.json`
