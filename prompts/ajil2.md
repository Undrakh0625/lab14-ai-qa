# Ажил 2 — Код → нэгжийн тест

- AI: Google Gemini (gemini.google.com), загвар: Hydrogen (загвар сонгогч дээр харагдсан нэр)
- Огноо: 2026-12-14

## Prompt 1 — спецификаци + код (validators.py бүтнээр нь хавсаргасан)

Хавсаргасан validators.py-д pytest тестүүд бич. Docstring нь СПЕЦИФИКАЦИ, код нь хэрэгжүүлэлт.
Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич. Зааг утгууд, @pytest.mark.parametrize ашигла.
Зөвхөн `import validators` ашигла. Нэг Python кодын блокоор хариул.

Хариулт → tests_ai/test_validators.py (2 тест функц, 18 + 16 = 34 тохиолдол), өөрчлөлтгүйгээр хадгалсан.

## Prompt 2 — ЗӨВХӨН код (docstring-гүй), шинэ чат

Доорх Python кодод pytest тестүүд бич. Зааг утгууд, @pytest.mark.parametrize ашигла.
Зөвхөн `import validators` ашигла. Нэг Python кодын блокоор хариул.
(Starter-ийн validators.py-аас зөвхөн хоёр функцийг, docstring-гүйгээр хавсаргасан)

Хариулт → tests_ai_code_only/test_validators.py (10 + 14 = 24 тохиолдол). Гол мөрүүд:
  ("@", True),  # Функцийн логикийн дагуу зөвхөн '@' тэмдэгт орсон байхад хангалттай
  ("USER@TEST.COM", True),  # Том жижиг үсэг ялгах (case-sensitive) зааг тохиолдол
