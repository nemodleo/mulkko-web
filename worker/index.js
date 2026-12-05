// 정적 자산(web/) 앞의 작은 워커. 하는 일 하나: 설치 파일 주소를 GitHub 릴리스 자산으로 302.
//   /download/mac · /download/ios          → 지금 판(release.js, tools/build.py 가 release.json 에서 만듦)
//   /download/Mulkko-<버전>.dmg | .ipa       → 그 판의 자산(버전 고정 주소)
// 설치 파일은 이 저장소(공개 nemodleo/mulkko-web)의 릴리스에 둔다 — 사이트와 git 에는 넣지 않는다.
import { RELEASE } from "./release.js";

const RELEASES = "https://github.com/nemodleo/mulkko-web/releases";
const asset = (v, ext) => `${RELEASES}/download/v${v}/Mulkko-${v}.${ext}`;

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === "/download/mac") return Response.redirect(asset(RELEASE.version, "dmg"), 302);
    if (pathname === "/download/ios") return Response.redirect(asset(RELEASE.version, "ipa"), 302);
    const m = /^\/download\/Mulkko-(\d[\w.-]*)\.(dmg|ipa)$/.exec(pathname);
    if (m) return Response.redirect(asset(m[1], m[2]), 302);
    if (pathname.startsWith("/download")) return Response.redirect(`${RELEASES}/latest`, 302);
    return env.ASSETS.fetch(request);
  },
};
