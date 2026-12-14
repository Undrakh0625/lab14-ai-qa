"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest
from check_staff import check_uniqueness


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []

# TODO: U2 болон бусад 5 хэмжүүрийн тестүүд


from check_staff import (check_completeness, check_validity, check_consistency,
                         check_accuracy, check_timeliness, k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def codes(found):
    """[(мөр, шалтгаан), ...] -> [(мөр, код), ...]"""
    return [(n, why.split()[0]) for n, why in found]


# ---------------- Uniqueness: U2
def test_u2_same_id_different_person_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_id_same_person_not_counted_as_u2():
    # бүх талбараараа ижил бол U1 (U2 биш) — нэг мөрийг хоёр дүрмээр бүү тоол
    rows = rows_of(row(), row())
    assert codes(check_uniqueness(rows)) == [(3, "U1")]


# ---------------- Completeness
@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c1_required_placeholder_is_found(value):
    assert codes(check_completeness(rows_of(row(email=value)))) == [(2, "C1")]


def test_c2_optional_placeholder_found_but_true_empty_is_ok():
    rows = rows_of(row(room="-"), row(room=""), row(ext_phone=""))
    assert codes(check_completeness(rows)) == [(2, "C2")]


def test_completeness_clean_row_has_no_violation():
    assert check_completeness(rows_of(row())) == []


# ---------------- Validity
@pytest.mark.parametrize("kw, code", [
    ({"staff_id": "S1234"}, "V1"),
    ({"email": "a@b"}, "V2"),
    ({"email": "a@example.edu; b@example.edu"}, "V2"),
    ({"hire_date": "2019/03/15"}, "V3"),
    ({"hire_date": "2026-13-01"}, "V3"),
    ({"hire_date": "2026-09-02"}, "V4"),
    ({"ext_phone": "123"}, "V5"),
    ({"room": "30"}, "V6"),
])
def test_validity_violation_is_found(kw, code):
    assert codes(check_validity(rows_of(row(**kw)))) == [(2, code)]


def test_validity_boundaries_are_clean():
    # hire_date яг as-of өдөр, үсэгтэй өрөө, хоосон заавал биш талбар — зөрчил биш
    rows = rows_of(row(hire_date="2026-09-01", room="321а"), row(ext_phone="", room=""))
    assert check_validity(rows) == []


def test_validity_does_not_double_count_placeholder():
    # орлуулагч утга бол Completeness-ийн зөрчил, Validity дахин тоолохгүй
    assert check_validity(rows_of(row(email="", ext_phone="0", room="-"))) == []


# ---------------- Consistency
@pytest.mark.parametrize("kw, code", [
    ({"firstname": "Tэмүүлэн"}, "K1"),   # эхний T нь латин
    ({"lastname": " Сүх"}, "K2"),
    ({"firstname": "Бат "}, "K2"),
    ({"job_title": "Захирал"}, "K3"),
    ({"education": "MSc"}, "K4"),
    ({"education": "Магистр "}, "K4"),
])
def test_consistency_violation_is_found(kw, code):
    assert codes(check_consistency(rows_of(row(**kw)))) == [(2, code)]


def test_consistency_clean_names_and_hyphen_ok():
    rows = rows_of(row(lastname="Болд-Эрдэнэ", firstname="Тэмүүлэн", education="Доктор"))
    assert check_consistency(rows) == []


# ---------------- Accuracy
def test_accuracy_mismatch_and_unknown_unit_found():
    rows = rows_of(row(unit_name="Номын сан"), row(unit_id="U99"))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2"), (3, "A1")]


def test_accuracy_matching_unit_is_clean():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ---------------- Timeliness (зааг: 2024-09-01)
def test_timeliness_day_before_boundary_is_stale():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_timeliness_boundary_day_is_not_stale():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"), row())) == []


# ---------------- k-anonymity
def test_k_anonymity_unique_combo_is_found():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", job_title="Профессор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_shared_combo_is_not_k1():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх"))
    assert k_anonymity(rows) == []
