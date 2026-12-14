#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """Жишээ болгож U1-ийг бичиж өгсөн. U2-ийг (staff_id зөрчил) ТА нэм."""
    found = []
    seen = set()
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
    # U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон бол доод мөр нь зөрчил
    owner = {}
    for n, r in rows:
        sid, who = r["staff_id"], (r["lastname"], r["firstname"])
        if sid in owner and owner[sid] != who:
            found.append((n, f"U2 {sid} өөр хүнд давхар олгогдсон"))
        owner.setdefault(sid, who)
    return found


# ------------------------------------------------------------------ Completeness
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]


def is_placeholder(value):
    """Толины 'Дутуу утгын тухай тохиролцоо': хоосон, зөвхөн зай, '-', '0',
    'мэдээлэл байхгүй' (ү-ийн оронд латин v/y бичсэн хувилбарыг оролцуулан)."""
    v = value.strip()
    return v in ("", "-", "0") or re.fullmatch(r"мэдээлэл\s+байхг[үvy]й", v) is not None


def check_completeness(rows):
    found = []
    for n, r in rows:
        for col in REQUIRED:
            if is_placeholder(r[col]):
                found.append((n, f"C1 {col} заавал талбар хоосон/орлуулагч: {r[col]!r}"))
        for col in OPTIONAL:
            # заавал биш талбар хоосон ("") байж болно; харин орлуулагч бичсэн бол зөрчил
            if r[col] != "" and is_placeholder(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга: {r[col]!r}"))
    return found


# ------------------------------------------------------------------ Validity
EMAIL_RE = re.compile(r"[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}")


def parse_date(value):
    """YYYY-MM-DD хэлбэртэй, бодит огноо бол date, эс бөгөөс None."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def check_validity(rows):
    """Формат шалгалтыг утга байгаа үед л хийнэ (орлуулагчийг Completeness тоолсон)."""
    found = []
    for n, r in rows:
        if not is_placeholder(r["staff_id"]) and not re.fullmatch(r"S\d{5}", r["staff_id"]):
            found.append((n, f"V1 staff_id формат: {r['staff_id']!r}"))
        email = r["email"]
        if not is_placeholder(email) and not EMAIL_RE.fullmatch(email):
            many = email.count("@") > 1 and re.search(r"[,; ]", email)
            why = "нэг нүдэнд олон хаяг" if many else "формат буруу"
            found.append((n, f"V2 email {why}: {email!r}"))
        for col in ("hire_date", "updated_at"):
            v = r[col]
            if not is_placeholder(v) and parse_date(v) is None:
                found.append((n, f"V3 {col} YYYY-MM-DD биш эсвэл байхгүй огноо: {v!r}"))
        hd = parse_date(r["hire_date"])
        if hd is not None and hd > AS_OF:
            found.append((n, f"V4 hire_date as-of ({AS_OF})-оос хойш: {r['hire_date']}"))
        if not is_placeholder(r["ext_phone"]) and not re.fullmatch(r"\d{4}", r["ext_phone"]):
            found.append((n, f"V5 ext_phone 4 орон биш: {r['ext_phone']!r}"))
        if not is_placeholder(r["room"]) and not re.fullmatch(r"\d{3}[а-яёөү]?", r["room"]):
            found.append((n, f"V6 room формат: {r['room']!r}"))
    return found


# ------------------------------------------------------------------ Consistency
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}


def check_consistency(rows):
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if is_placeholder(v):
                continue
            if re.search(r"[A-Za-z]", v):
                found.append((n, f"K1 {col} кирилл биш (латин) үсэгтэй: {v!r}"))
            if v != v.strip() or "  " in v:
                found.append((n, f"K2 {col} илүү зайтай: {v!r}"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K3 job_title жагсаалтаас гадуур: {r['job_title']!r}"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"K4 education жагсаалтаас гадуур: {r['education']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад байхгүй: {uid!r}"))
        elif r["unit_name"] != units[uid]:
            found.append((n, f"A2 unit_name {r['unit_name']!r} != лавлах {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
STALE_BEFORE = date(2024, 9, 1)   # as-of-оос 2 жилийн өмнө


def check_timeliness(rows):
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at хуучирсан (< {STALE_BEFORE}): {r['updated_at']}"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combo = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if combo[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
