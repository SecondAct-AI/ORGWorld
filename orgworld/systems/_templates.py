import re

_PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}")


def template_text(world, name):
    want = f"{name} template".lower()
    for f in world.google_drive.files:
        if (f.name or "").lower() == want:
            return f.content
    return None


def template_fragments(text, min_len=15):
    frags = []
    for line in text.splitlines():
        if line.lower().startswith("subject:"):
            continue
        for piece in _PLACEHOLDER.split(line):
            piece = piece.strip()
            if len(piece) >= min_len:
                frags.append(piece.lower())
    return frags


def matches_template(world, name, body):
    tpl = template_text(world, name)
    if tpl is None or not body:
        return False
    low = body.lower()
    frags = template_fragments(tpl)
    return bool(frags) and all(fr in low for fr in frags)
