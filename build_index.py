"""site.html(아티팩트용 본문) → index.html(PC에서 바로 여는 완전한 HTML)."""
import pathlib
here = pathlib.Path(__file__).parent
body = (here / "site.html").read_text(encoding="utf-8")
html = ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '</head>\n<body>\n' + body + '\n</body>\n</html>\n')
(here / "index.html").write_text(html, encoding="utf-8")
print("index.html", len(html))
