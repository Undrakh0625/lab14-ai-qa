import pytest
import validators


@pytest.mark.parametrize(
    "email, expected",
    [
        # Хүчинтэй и-мэйл хаягууд (Бүх 4 нөхцөл биелсэн)
        ("user@example.com", True),
        ("a@b.co", True),  # Хамгийн богино зааг утга (local=1, domain=b.co)
        ("first.last@sub.domain.mn", True),  # Олон цэгтэй домэйн болон local хэсэг
        ("user@mytest.com", True),  # test.com биш төстэй домэйн
        ("user@test.com.mn", True),  # test.com-оор эхэлсэн өөр домэйн
        ("test.com@example.com", True),  # local хэсэгт test.com орсон
        # 1. '@' тэмдэгт яг НЭГ байх ёстой
        ("", False),  # Хоосон тэмдэгт мөр
        ("userexample.com", False),  # '@' огт байхгүй
        ("user@@example.com", False),  # Дараалсан хоёр '@'
        ("user@sub@example.com", False),  # Хоёр '@' тэмдэгттэй
        # 2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой
        ("user@localhost", False),  # Домэйнд цэг байхгүй
        ("user.name@domain", False),  # Цэг зөвхөн '@'-ийн өмнө байгаа
        ("user@", False),  # Домэйн хэсэг хоосон
        # 3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой
        ("@example.com", False),  # Local хэсэг хоосон
        ("@b.co", False),  # Local хэсэг хоосон (зааг утга)
        # 4. test.com домэйныг хүлээж авахгүй
        ("user@test.com", False),  # Яг test.com домэйн
        ("USER@TEST.COM", False),  # Том үсгээр бичигдсэн test.com домэйн
        # Спек тодорхойгүй: спек яг "test.com" домэйныг л хаадаг. Дэд домэйныг хаах нь
        # толинд байхгүй дүрэм зохиох болох тул хүлээж авна гэсэн тайлбарыг сонгосон.
        ("admin@sub.test.com", True),  # test.com дэд домэйн
    ],
)
def test_is_valid_email(email, expected):
    assert validators.is_valid_email(email) is expected


@pytest.mark.parametrize(
    "pw, expected",
    [
        # 'weak' — урт < 8 (Зааг утгууд: урт 0, 1, 7)
        ("", "weak"),  # Урт = 0
        ("a", "weak"),  # Урт = 1
        ("1234567", "weak"),  # Урт = 7 (зөвхөн тоо)
        ("abcdefg", "weak"),  # Урт = 7 (зөвхөн үсэг)
        ("abc1234", "weak"),  # Урт = 7 (үсэг + тоо хосолсон ч урт хүрэхгүй)
        # 'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу (Зааг утгууд: урт 8, 9+)
        ("abcdefgh", "medium"),  # Урт = 8 (зааг утга), зөвхөн үсэг
        ("ABCDEFGH", "medium"),  # Урт = 8, зөвхөн том үсэг
        ("12345678", "medium"),  # Урт = 8 (зааг утга), зөвхөн тоо
        ("!@#$%^&*", "medium"),  # Урт = 8, үсэг ч үгүй, тоо ч үгүй
        ("abcd!@#$", "medium"),  # Урт = 8, үсэг + тусгай тэмдэгт (тоо дутуу)
        ("1234!@#$", "medium"),  # Урт = 8, тоо + тусгай тэмдэгт (үсэг дутуу)
        ("abcdefghij", "medium"),  # Урт = 10, зөвхөн үсэг
        # 'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй (Зааг утгууд: урт 8, 9+)
        ("abcdefg1", "strong"),  # Урт = 8 (зааг утга), 7 үсэг + 1 тоо
        ("1234567a", "strong"),  # Урт = 8 (зааг утга), 7 тоо + 1 үсэг
        ("A1!@#$%^", "strong"),  # Урт = 8, 1 үсэг + 1 тоо + тусгай тэмдэгт
        ("Passw0rd123", "strong"),  # Урт = 11, стандарт хүчтэй нууц үг
    ],
)
def test_password_strength(pw, expected):
    assert validators.password_strength(pw) == expected
