# Ажил 5б — AI-тай харьцуулалт

- AI: Google Gemini (gemini.google.com), загвар: Hydrogen
- Огноо: 2026-12-14

## Prompt (DATA_DICTIONARY.md бүтнээр + staff.csv-ийн толгой ба эхний 10 мөрийг хавсаргасан)

Доор өгөгдлийн толь (DATA_DICTIONARY.md) болон staff.csv-ийн эхний 10 мөр байна. Энэ датасетэд зориулж
өгөгдлийн чанарын шалгах дүрмүүдийн жагсаалт гарга. Дүрэм бүрийг ISO/IEC 25012-ийн аль хэмжүүрт
(Uniqueness, Completeness, Validity, Consistency, Accuracy, Timeliness) хамаарахыг заа.

## AI-ийн хариултын гол хэсэг (17 дүрэм)

- Uniqueness: U-01 бүтэн мөрийн давхардал; U-02 staff_id өөр овог/нэртэй хүнд.
- Completeness: CM-01 ext_phone, room-оос бусад 10 талбар хоосон биш; CM-02 заавал талбарт орлуулагч
  ("   ", -, 0, "мэдээлэл байхгүй" ба гарнаас буруу шивсэн хувилбар) байх ёсгүй.
- Validity: V-01 staff_id ^S\d{5}$; V-02 нэр зөвхөн кирилл + зураас; V-03 job_title 11 утга;
  V-04 education 3 утга; V-05 нэг нүдэнд яг нэг и-мэйл, локал@домэйн.tld; V-06 ext_phone ^\d{4}$;
  V-07 room ^\d{3}[а-яёөү]?$; V-08 hire_date YYYY-MM-DD, <= 2026-09-01; V-09 updated_at YYYY-MM-DD.
- Consistency: CN-01 нэр, овогт илүү зай; CN-02 education яг толины бичлэгээр (том/жижиг үсэг);
  CN-03 ижил unit_id-тай мөрүүд staff.csv дотроо ижил unit_name-тэй байх.
- Accuracy: A-01 unit_id units.csv-д байх; A-02 unit_name лавлахтай яг таарах.
- Timeliness: T-01 updated_at < 2024-09-01 бол хуучирсан.

Тэмдэглэл (AI): "эхний 10 мөр (S10001–S10010) бүх шаардлагыг бүрэн хангаж байна."
Тодруулах асуулт (AI): нэг хүн хоёр нэгжид өөр staff_id-тай бүртгэгдэж болох уу; updated_at < hire_date
эсвэл as-of-оос хойш байвал яах вэ; ext_phone, room-д "-" эсвэл "0" бичвэл зөвшөөрөх үү.
