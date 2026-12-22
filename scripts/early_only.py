"""Print only sentences that name a year up to 1985 and no later year; count what is held back."""
import re, sys, html
t = open(sys.argv[1], errors="ignore").read()
t = html.unescape(re.sub(r"<[^>]*>", " ", t))
t = re.sub(r"-\n(?=[a-z])", "", t); t = re.sub(r"\s+", " ", t)
ref = re.search(r"LITERATURE CITED|References Cited", t); t = t[: ref.start()] if ref else t
kept = held = 0
for s in re.split(r"(?<=[.!?]) (?=[A-Z])", t):
    bare = re.sub(r"\([^()]*(?:et al|and|&|[a-z]) ?,? ?\d{4}[a-z]?[^()]*\)", "()", s)
    y = [int(v) for v in re.findall(r"\b(1[89]\d\d|20\d\d)\b", bare)]
    if y and max(y) <= 1985: kept += 1; print("-", s[:600])
    else: held += 1
print(f"[{kept} shown, {held} held back unread]")
