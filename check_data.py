import csv
import re
import sys

path = sys.argv[1]
with open(path, encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

print(f"{path}: {len(rows)} мөр (толгойг тооцохгүй)")
problems = 0

for n, r in enumerate(rows, start=2):
    for col, val in r.items():
        if val is None or val.strip() == "":
            print(f"Мөр {n}: {col} хоосон")
            problems += 1

EMAIL_RE = r"[^@\s]+@[^@\s]+\.[^@\s]+"
for n, r in enumerate(rows, start=2):
    email = (r.get("email") or "").strip()
    if email and not re.fullmatch(EMAIL_RE, email):
        print(f"Мөр {n}: email={email} — формат буруу")
        problems += 1

for n, r in enumerate(rows, start=2):
    age = (r.get("age") or "").strip()
    if not age:
        continue
    try:
        a = int(age)
    except ValueError:
        print(f"Мөр {n}: age={age} — тоо биш")
        problems += 1
        continue
    if not (0 < a < 120):
        print(f"Мөр {n}: age={a} — мужаас гадуур")
        problems += 1

seen = {}
for n, r in enumerate(rows, start=2):
    email = (r.get("email") or "").strip().lower()
    if email:
        seen.setdefault(email, []).append(n)
for email, lines in seen.items():
    if len(lines) > 1:
        print(f"Мөр {', '.join(map(str, lines))}: {email} давхардсан")
        problems += 1

print(f"Нийт асуудал: {problems}")
