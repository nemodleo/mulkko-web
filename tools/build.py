#!/usr/bin/env python3
"""물꼬 설치 사이트 만들기: src/ 틀 + release.json → web/ · worker/release.js.

release.json 은 앱 저장소의 `make release` 가 쓴다(버전·파일 이름·크기·sha256·날짜·최소 OS).
만드는 것: web/index.html · web/privacy/index.html · web/404.html · web/sitemap.xml · web/robots.txt
          web/version.json(맥 앱 새 버전 확인 피드) · web/sidestore.json(SideStore·AltStore 소스)
방문 통계: 환경 값 CF_BEACON_TOKEN(Cloudflare Web Analytics, 쿠키 없음)이 있을 때만 비컨을 넣는다. 비면 아무것도 넣지 않는다.
"""
import datetime, html, json, os, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, WEB = ROOT / "src", ROOT / "web"
HOST = "https://mulkko.d-t-it.com"
ASSETS = "https://github.com/nemodleo/mulkko-web/releases/download"
PRIVACY_DATE = "2026-12-05"   # 방침 글을 고치면 이 날짜도 바꾼다


def human(n):
    if not n:
        return "?"
    mb = n / 1_000_000
    return f"{mb:.1f}MB" if mb < 10 else f"{mb:.0f}MB"


def load_release():
    p = ROOT / "release.json"
    if not p.exists():
        print("· release.json 없음 — 버전 0.0 자리 값으로 만든다(첫 릴리스 전 미리 보기)", file=sys.stderr)
        return {"version": "0.0", "date": datetime.date.today().isoformat(), "min_macos": "14.0", "min_ios": "17.0",
                "dmg": {"file": "Mulkko-0.0.dmg", "size": 0, "sha256": ""},
                "ipa": {"file": "Mulkko-0.0.ipa", "size": 0, "sha256": ""}}
    return json.loads(p.read_text())


def main():
    r = load_release()
    # 설치 파일은 GitHub 릴리스 자산(공개 nemodleo/mulkko-web). 워커가 지금 판을 알게 release.js 를 만든다.
    (ROOT / "worker" / "release.js").write_text(
        "// tools/build.py 가 release.json 에서 만든다 — 손으로 고치지 않는다\n"
        f"export const RELEASE = {json.dumps({'version': r['version']})};\n")
    token = os.environ.get("CF_BEACON_TOKEN", "").strip()
    beacon = (f'<script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
              f'data-cf-beacon=\'{{"token": "{token}"}}\'></script>') if token else ""
    minmac = r["min_macos"].removesuffix(".0")
    minios = r["min_ios"].removesuffix(".0")
    vals = {"{{VERSION}}": r["version"], "{{DMG_SIZE}}": human(r["dmg"]["size"]),
            "{{IPA_SIZE}}": human(r["ipa"]["size"]),
            "{{MIN_MACOS}}": minmac, "{{MIN_IOS}}": minios, "{{ANALYTICS}}": beacon, "{{PRIVACY_DATE}}": PRIVACY_DATE}

    def render(src, dst):
        s = (SRC / src).read_text()
        for k, v in vals.items():
            s = s.replace(k, v)
        left = [k for k in vals if k in s]
        assert not left, f"{src}: 안 채운 자리 {left}"
        dst = WEB / dst
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(s)

    render("index.html", "index.html")
    render("privacy.html", "privacy/index.html")
    render("404.html", "404.html")
    # 라이선스 쪽: licenses/ 의 글(앱 저장소 make release 가 맞춰 넣음)을 그대로
    lic = ROOT / "licenses"
    vals["{{APP_TERMS}}"] = html.escape((lic / "APP-TERMS.txt").read_text().strip())
    vals["{{NOTICES}}"] = html.escape((lic / "THIRD-PARTY-NOTICES.txt").read_text().strip())
    render("licenses.html", "licenses/index.html")

    today = r["date"]
    (WEB / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{HOST}/</loc><lastmod>{today}</lastmod></url>\n'
        f'  <url><loc>{HOST}/privacy/</loc><lastmod>{PRIVACY_DATE}</lastmod></url>\n'
        f'  <url><loc>{HOST}/licenses/</loc><lastmod>{today}</lastmod></url>\n</urlset>\n')
    (WEB / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {HOST}/sitemap.xml\n")

    # 맥 앱 새 버전 확인 피드(servicekit release 모듈 형식). 앱에 확인 기능을 붙이기 전에도 미리 둔다.
    feed = {"version": r["version"], "url": f"{ASSETS}/v{r['version']}/{r['dmg']['file']}"}
    if r.get("min_macos_raised"):
        feed["min_os"] = r["min_macos"]
    (WEB / "version.json").write_text(json.dumps(feed, ensure_ascii=False) + "\n")

    # SideStore(AltStore 소스 형식). marketplaceID·Build 칸은 넣지 않는다(SideStore가 공증 소스로 보고 막음).
    ipa_url = f"{ASSETS}/v{r['version']}/{r['ipa']['file']}"
    desc = "아이폰이 붙은 Wi-Fi나 셀룰러를 개인용 핫스팟 없이 케이블이나 근처 무선으로 맥에서 써요. 맥에는 물꼬 메뉴바 앱이 필요해요."
    src = {
        "name": "물꼬", "identifier": "com.d-t-it.mulkko.source", "sourceURL": f"{HOST}/sidestore.json",
        "website": f"{HOST}/", "iconURL": f"{HOST}/apple-touch-icon.png", "tintColor": "#0B6E6E",
        "apps": [{
            "name": "물꼬", "bundleIdentifier": "dev.nemo.mulkko", "developerName": "d-t-it",
            "subtitle": "아이폰 인터넷을 핫스팟 없이 맥에서", "localizedDescription": desc,
            "iconURL": f"{HOST}/apple-touch-icon.png", "tintColor": "#0B6E6E",
            "version": r["version"], "versionDate": today, "downloadURL": ipa_url, "size": r["ipa"]["size"],
            "versions": [{"version": r["version"], "date": today, "size": r["ipa"]["size"], "downloadURL": ipa_url,
                          "minOSVersion": r["min_ios"], "localizedDescription": r.get("notes", "")}],
            "appPermissions": {"entitlements": [], "privacy": {
                "NSLocalNetworkUsageDescription": "맥이 이 아이폰의 인터넷 연결을 쓰도록 근처 맥과 연결합니다."}},
        }],
        "news": [],
    }
    (WEB / "sidestore.json").write_text(json.dumps(src, ensure_ascii=False, indent=2) + "\n")
    print(f"✓ web/ 만듦 — 버전 {r['version']}, 통계 {'켬' if token else '끔(CF_BEACON_TOKEN 없음)'}")


if __name__ == "__main__":
    main()
