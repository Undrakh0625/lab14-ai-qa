import pytest
import validators


@pytest.mark.parametrize(
    "email, expected",
    [
        # Хүчинтэй утгууд (Valid cases)
        ("user@example.com", True),
        ("a@b.c", True),
        ("@", True),  # Функцийн логикийн дагуу зөвхөн '@' тэмдэгт орсон байхад хангалттай
        ("user@test.com.mn", True),  # '@test.com'-оор төгсөөгүй тул хүчинтэй
        ("test.com@example.com", True),
        # Зааг болон хүчингүй утгууд (Boundary & Invalid cases)
        ("", False),  # Хоосон тэмдэгт мөр
        ("userexample.com", False),  # '@' тэмдэгтгүй
        ("@test.com", False),  # Зааг утга: зөвхөн '@test.com'-оос бүрдсэн
        ("user@test.com", False),  # '@test.com'-оор төгссөн
        ("USER@TEST.COM", True),  # Том жижиг үсэг ялгах (case-sensitive) зааг тохиолдол
    ],
)
def test_is_valid_email(email, expected):
    assert validators.is_valid_email(email) == expected


@pytest.mark.parametrize(
    "pw, expected",
    [
        # "weak" - Урт нь 8-аас бага зааг утгууд (len < 8)
        ("", "weak"),  # Урт = 0
        ("a1B2c3D", "weak"),  # Урт = 7 (яг 8-ын өмнөх зааг утга, тоо ба үсэгтэй ч урт хүрэхгүй)
        ("1234567", "weak"),  # Урт = 7 (зөвхөн тоо)
        ("abcdefg", "weak"),  # Урт = 7 (зөвхөн үсэг)
        # "medium" - Урт нь 8 ба түүнээс дээш боловч зөвхөн үсэг эсвэл зөвхөн тоо (len >= 8)
        ("abcdefgh", "medium"),  # Урт = 8 (зааг утга, зөвхөн үсэг)
        ("12345678", "medium"),  # Урт = 8 (зааг утга, зөвхөн тоо)
        ("!@#$%^&*", "medium"),  # Урт = 8 (зааг утга, зөвхөн тусгай тэмдэгт)
        ("abcdefgh!", "medium"),  # Урт = 9 (үсэг + тусгай тэмдэгт, тоогүй)
        ("12345678!", "medium"),  # Урт = 9 (тоо + тусгай тэмдэгт, үсэггүй)
        ("        ", "medium"),  # Урт = 8 (зааг утга, зөвхөн хоосон зай)
        # "strong" - Урт нь 8 ба түүнээс дээш, мөн дор хаяж 1 тоо болон 1 үсэг агуулсан (len >= 8)
        ("abcdefg1", "strong"),  # Урт = 8 (зааг утга: 7 үсэг + 1 тоо)
        ("1234567a", "strong"),  # Урт = 8 (зааг утга: 7 тоо + 1 үсэг)
        ("Passw0rd!", "strong"),  # Урт = 9 (үсэг, тоо, тусгай тэмдэгт)
        ("1234567890a", "strong"),  # Урт = 11
    ],
)
def test_password_strength(pw, expected):
    assert validators.password_strength(pw) == expected
