"""공개 웹 배포 묶음 만들기 (Cloudflare Pages, 두피온과 같은 방식).

실행(이 폴더에서):  python build_public.py
결과: 공개배포/ 폴더 + 공개배포/robot-arm-studio-web.zip (Cloudflare 대시보드에 끌어다 놓을 파일)

올리는 것: index.html, lib/manifold.wasm, img/lineup.webp, _headers(보안 헤더)
※ manifold 엔진(embind)이 new Function을 써서 script-src에 'unsafe-eval'이 필요함(빼면 3D 설계가 안 만들어짐)
올리지 않는 것: site.html(아티팩트 원본), 문서(.md), 스크립트(.py) 등 나머지 전부
"""
import pathlib, shutil, zipfile, subprocess, sys, re

HERE = pathlib.Path(__file__).parent
OUT = HERE / "공개배포"
ZIP = OUT / "robot-arm-studio-web.zip"
FILES = ["index.html", "lib/manifold.wasm", "img/lineup.webp"]

HEADERS = """/*
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' 'wasm-unsafe-eval' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: blob:; connect-src 'self' https://cdn.jsdelivr.net; worker-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Cross-Origin-Opener-Policy: same-origin

/lib/manifold.wasm
  Content-Type: application/wasm
  Cache-Control: public, max-age=604800
"""


def main():
    subprocess.run([sys.executable, str(HERE / "build_index.py")], check=True)
    html = (HERE / "index.html").read_text(encoding="utf-8")
    # 공개본 검사: 개인 연락처·비밀 값이 들어가지 않았는지
    assert not re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", html), "index.html에 이메일 주소가 있습니다."
    assert "gho_" not in html and "sk-" not in html, "index.html에 토큰처럼 보이는 값이 있습니다."
    if OUT.exists():
        for p in OUT.iterdir():
            if p.is_dir(): shutil.rmtree(p)
            else: p.unlink()
    OUT.mkdir(exist_ok=True)
    for f in FILES:
        dst = OUT / f; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(HERE / f, dst)
    (OUT / "_headers").write_text(HEADERS, encoding="utf-8")
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in FILES + ["_headers"]:
            z.write(OUT / f, f)
    for f in FILES + ["_headers", ZIP.name]:
        print(f"{f:28s} {(OUT / f).stat().st_size:>9,d} bytes")


if __name__ == "__main__":
    main()
