"""Small helpers for the report content model."""


def chapter(num, title):
    return {"t": "chapter", "num": str(num), "title": title}


def section(num, title):
    return {"t": "section", "num": str(num), "title": title}


def subsection(num, title):
    return {"t": "subsection", "num": str(num), "title": title}


def p(text):
    return {"t": "p", "text": text}


def bullets(items):
    return {"t": "bullets", "items": items}


def numbered(items):
    return {"t": "numbered", "items": items}


def figure(num, path, caption, width=6.2):
    return {"t": "figure", "num": str(num), "path": path, "caption": caption, "width": width}


def graph(num, path, caption, width=6.2):
    return {"t": "graph", "num": str(num), "path": path, "caption": caption, "width": width}


def table(num, caption, headers, rows, widths=None, font=8.0):
    return {"t": "table", "num": str(num), "caption": caption, "headers": headers,
            "rows": rows, "widths": widths, "font": font}


def equation(num, image, explanation):
    return {"t": "equation", "num": str(num), "image": image, "explanation": explanation}


def code(text, caption=None):
    return {"t": "code", "text": text, "caption": caption}


def references(items):
    return {"t": "references", "items": items}


def pagebreak():
    return {"t": "pagebreak"}


def quote(text):
    return {"t": "quote", "text": text}
