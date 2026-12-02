"""Сборка Telegram Mini App из глав книги.

md -> app/index.html (одностраничное приложение с встроенными данными)
Фигуры копируются в app/figures/.
"""
import html
import json
import re
import shutil
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent
APP = Path(__file__).resolve().parent

ORDER = [
    ("Глава 1 — новая редакция.md", "1", "Четыре мифа", "Что мешает начать и почему понедельник не наступает"),
    ("Глава 2 — новая редакция.md", "2", "Сколько ты ешь и тратишь", "Расход, приход, утечки и точка равновесия"),
    ("Глава 3 — новая редакция.md", "3", "Что есть", "Белок, углеводы, жиры, алкоголь, тарелка"),
    ("Глава 4 — новая редакция.md", "4", "Режим", "Когда есть, вечерняя зона риска, сон, замеры"),
    ("Глава 5 — новая редакция.md", "5", "Как уходит жир", "Липолиз, добавки, почему сауна не худеет"),
    ("Часть 2 — новая редакция.md", "2.0", "Часть 2. Сила воли", "Почему механика не работает без головы"),
    ("Глава 6 — новая редакция.md", "6", "Не держаться на воле", "Разум и примат, два правила, привычка"),
]


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<i>\1</i>", text)
    return text


def md_to_html(md):
    out, buf, in_list = [], [], None

    def flush_p():
        if buf:
            out.append("<p>" + inline(" ".join(buf)) + "</p>")
            buf.clear()

    def close_list():
        nonlocal in_list
        if in_list:
            out.append(f"</{in_list}>")
            in_list = None

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush_p()
            close_list()
            continue
        if line.startswith("### "):
            flush_p(); close_list()
            out.append(f"<h3>{inline(line[4:])}</h3>")
        elif line.startswith("## "):
            flush_p(); close_list()
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("# "):
            flush_p(); close_list()
        elif line.startswith("---"):
            flush_p(); close_list()
            out.append('<div class="dots">• • •</div>')
        elif line.startswith("> "):
            flush_p(); close_list()
            out.append(f'<div class="callout">{inline(line[2:])}</div>')
        elif re.match(r"^!\[(.*?)\]\((.*?)\)", line):
            flush_p(); close_list()
            m = re.match(r"^!\[(.*?)\]\((.*?)\)", line)
            cap, src = m.group(1), m.group(2)
            fname = Path(src).name
            out.append(f'<figure><img src="figures/{fname}" alt="{html.escape(cap)}" loading="lazy">'
                       f'<figcaption>{inline(cap)}</figcaption></figure>')
        elif line.startswith("- [ ] "):
            if in_list != "ul":
                close_list(); out.append('<ul class="check">'); in_list = "ul"
            out.append(f'<li><label><input type="checkbox"> <span>{inline(line[6:])}</span></label></li>')
        elif line.startswith("- "):
            if in_list != "ul":
                close_list(); out.append("<ul>"); in_list = "ul"
            out.append(f"<li>{inline(line[2:])}</li>")
        elif re.match(r"^\d+\. ", line):
            if in_list != "ol":
                close_list(); out.append("<ol>"); in_list = "ol"
            out.append(f"<li>{inline(re.sub(r'^\d+\. ', '', line))}</li>")
        else:
            buf.append(line.strip())
    flush_p(); close_list()
    return "\n".join(out)


def build():
    chapters = []
    figs = set()
    for fname, num, title, sub in ORDER:
        p = BOOK / fname
        if not p.exists():
            print("!! нет файла:", fname)
            continue
        md = p.read_text(encoding="utf-8")
        body = md_to_html(md)
        images = re.findall(r"figures/([^)\s]+)", md)
        figs.update(images)
        words = len(re.findall(r"\w+", md))
        chapters.append({"id": f"c{num}", "num": num, "title": title, "sub": sub,
                         "html": body, "minutes": max(4, round(words / 160)), "figs": len(set(images))})

    dest = APP / "figures"
    dest.mkdir(exist_ok=True)
    for f in figs:
        src = BOOK / "figures" / f
        if src.exists():
            shutil.copy2(src, dest / f)

    data = {"title": "FreshLife28", "subtitle": "Как начать новую жизнь в понедельник и не бросить во вторник",
            "chapters": chapters}
    tpl = (APP / "template.html").read_text(encoding="utf-8")
    out = tpl.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
    (APP / "index.html").write_text(out, encoding="utf-8")
    print(f"главы: {len(chapters)}, картинок: {len(figs)}, размер: {(APP / 'index.html').stat().st_size // 1024} КБ")


if __name__ == "__main__":
    build()
