# 배포가 끝나면 IndexNow(네이버·Bing·Yandex 등)에 바뀐 페이지를 알린다. Google은 IndexNow를 쓰지 않는다(사이트맵·Search Console로).
#   python3 indexnow.py <host> <key> <경로> [<경로> ...]      예: python3 indexnow.py svc.example.com 3c12… / /ko/
# 키 파일(https://<host>/<key>.txt, 내용 = 키)이 먼저 올라가 있어야 검색엔진이 믿는다(seo.Site.write가 만든다).
# 알리기에 실패해도 배포는 이미 끝났으니 실패로 치지 않는다(종료 코드 0). 쓰는 법이 틀리면 종료 2.
# 보내는 곳은 INDEXNOW_ENDPOINT(없으면 https://api.indexnow.org/indexnow) — 시험에서는 127.0.0.1로 바꾼다.
import json, os, re, sys, urllib.request

ENDPOINT = "https://api.indexnow.org/indexnow"
KEY = re.compile(r"[A-Za-z0-9-]{8,128}")       # IndexNow 키 규격(8~128자, 영문·숫자·-)


def ping(host, key, paths, endpoint=None):
    """알리고 (성공 여부, 한 줄)을 돌려준다. 예외를 밖으로 내지 않는다"""
    urls = [f"https://{host}{p if p.startswith('/') else '/' + p}" for p in paths or ["/"]]   # "ko/"를 "https://hostko/"로 붙이던 것
    body = json.dumps({"host": host, "key": key, "keyLocation": f"https://{host}/{key}.txt", "urlList": urls}).encode()
    req = urllib.request.Request(endpoint or os.environ.get("INDEXNOW_ENDPOINT") or ENDPOINT, data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "servicekit"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r: return True, f"IndexNow {r.status} {', '.join(urls)}"
    except Exception as e:
        return False, f"IndexNow 알리기 실패(배포는 끝남): {e}"


def main(argv):
    if len(argv) < 2 or not KEY.fullmatch(argv[1]) or "/" in argv[0]:
        print("쓰는 법: indexnow.py <host> <key(영문·숫자·- 8~128자)> [경로 …]  예: indexnow.py svc.example.com 3c12… / /ko/", file=sys.stderr)
        return 2
    print(ping(argv[0], argv[1], argv[2:])[1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
