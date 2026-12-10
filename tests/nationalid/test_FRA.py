from unittest import TestCase, main

from idnumbers import get_country, get_validator, validate
from idnumbers.nationalid.constant import Gender
from idnumbers.nationalid import FRA


class TestFRAValidation(TestCase):
    def test_normal_case(self):
        self.assertTrue(FRA.NationalID.validate("255081416802538"))
        self.assertTrue(FRA.NationalID.validate("283209921625930"))
        self.assertTrue(FRA.NationalID.validate("255082a16802597"))

    def test_error_case(self):
        self.assertFalse(FRA.NationalID.validate("180126955222381"))
        self.assertFalse(FRA.NationalID.validate("255082e16802597"))

    def test_parse(self):
        result = FRA.NationalID.parse("255082a16802597")
        self.assertEqual(Gender.FEMALE, result["gender"])
        self.assertEqual("55", result["yy"])
        self.assertEqual("08", result["mm"])
        self.assertEqual("97", result["checksum"])

    def test_birth_department_96(self):
        # 91-96 were Algeria, Morocco and Tunisia before 1964; key = 97 - first 13 digits mod 97
        self.assertTrue(FRA.NationalID.validate("145089612304582"))
        self.assertTrue(FRA.NationalID.validate("145089512304512"))
        result = FRA.NationalID.parse("145089612304582")
        self.assertEqual({"department": "96", "city": "123", "country": ""}, result["birth_department"])

    def test_birth_department_96_wrong_key(self):
        self.assertFalse(FRA.NationalID.validate("145089612304583"))

    def test_parse_rejects_a_wrong_control_key(self):
        # issue #637: parse() used to return a result for numbers whose control key validate() rejects
        for number in ("255081416802530", "150019612345691"):
            with self.subTest(number=number):
                self.assertFalse(FRA.NationalID.validate(number))
                self.assertIsNone(FRA.NationalID.parse(number))
                self.assertIsNone(FRA.INSEE.parse(number))
        # the METADATA example, with its correct key 38, still parses
        self.assertIsNotNone(FRA.NationalID.parse("255081416802538"))

    def test_parse_rejects_a_wrong_corsica_control_key(self):
        # checksum() upper-cases the department and maps 2A to 19 and 2B to 18, so the lowercase letters take part in
        # the key: a wrong key on a lowercase Corsica number must not parse either
        for number in ("185052a12345634", "185052b12345633"):
            with self.subTest(number=number):
                self.assertFalse(FRA.NationalID.validate(number))
                self.assertIsNone(FRA.NationalID.parse(number))
                self.assertIsNone(FRA.INSEE.parse(number))
        # the right keys, 33 for 2a and 60 for 2b, still parse and keep the department as it was written
        for number, department in (("185052a12345633", "2a"), ("185052b12345660", "2b")):
            with self.subTest(number=number):
                self.assertTrue(FRA.NationalID.validate(number))
                result = FRA.NationalID.parse(number)
                self.assertIsNotNone(result)
                self.assertEqual(department, result["birth_department"]["department"])

    def test_birth_department_00(self):
        # correct key (55), but there is no department 00
        self.assertFalse(FRA.NationalID.validate("145080012304555"))
        self.assertIsNone(FRA.NationalID.parse("145080012304555"))

    def test_parse_gender(self):
        # 1 is male, 7 is a temporary number for a man (ameli: "commence par un 7 si vous etes un homme")
        self.assertEqual(Gender.MALE, FRA.NationalID.parse("145089512304512")["gender"])
        self.assertEqual(Gender.MALE, FRA.NationalID.parse("785087512304538")["gender"])
        # 2 is female, 8 is a temporary number for a woman
        self.assertEqual(Gender.FEMALE, FRA.NationalID.parse("285087512304594")["gender"])
        self.assertEqual(Gender.FEMALE, FRA.NationalID.parse("885087512304585")["gender"])

    def test_parse_gender_codes_3_and_4_as_unknown(self):
        # These checksummed identifiers are synthetic; the official INSEE source does not specify these gender codes.
        expected_results = (
            (
                "385087512304544",
                {
                    "gender": None,
                    "yy": "85",
                    "mm": "08",
                    "birth_department": {"department": "75", "city": "123", "country": ""},
                    "checksum": "44",
                },
            ),
            (
                "485087512304591",
                {
                    "gender": None,
                    "yy": "85",
                    "mm": "08",
                    "birth_department": {"department": "75", "city": "123", "country": ""},
                    "checksum": "91",
                },
            ),
        )
        for number, expected in expected_results:
            with self.subTest(number=number):
                self.assertTrue(FRA.NationalID.validate(number))
                self.assertEqual(expected, FRA.INSEE.parse(number))
                self.assertEqual(expected, FRA.NationalID.parse(number))

        for number in ("385087512304545", "485087512304592"):
            with self.subTest(number=number):
                self.assertFalse(FRA.NationalID.validate(number))
                self.assertIsNone(FRA.INSEE.parse(number))
                self.assertIsNone(FRA.NationalID.parse(number))


class TestFRATaxIDNumber(TestCase):
    def test_valid_compact_spis(self):
        # DGFiP's worked example, followed by synthetic values covering all leading digits
        # and check keys with two, one, and zero leading zeros.
        for number in ("3023217600053", "0123455565009", "1234567890066", "2345678901342", "0123455556000"):
            with self.subTest(number=number):
                self.assertTrue(FRA.TaxIDNumber.validate(number))
                self.assertTrue(FRA.TaxIDNumber.checksum(number))

    def test_rejects_invalid_spis(self):
        for number in (
            "3023217600054",  # wrong check key
            "4123456789032",  # correct check key but forbidden leading digit
            "302321760053",
            "30232176000530",
            "30 23 217 600 053",
            "3023217600053\n",
            "302321７600053",  # full-width digit at position seven
            "302321A600053",
            "",
            None,
            3023217600053,
            b"3023217600053",
        ):
            with self.subTest(number=number):
                self.assertFalse(FRA.TaxIDNumber.validate(number))
                self.assertFalse(FRA.TaxIDNumber.checksum(number))

    def test_tin_namespace_is_discovered_without_changing_the_primary_validator(self):
        self.assertIs(FRA.TIN.individual, FRA.TaxIDNumber)
        entry = get_country("FRA")
        assert entry is not None
        self.assertIn(FRA.TaxIDNumber, entry.id_types)
        self.assertIs(entry.national_id, FRA.NationalID)
        self.assertIs(get_validator("FR"), FRA.NationalID)
        self.assertIs(FRA.NationalID.METADATA.alias_of, FRA.INSEE)
        self.assertTrue(validate("FRA", FRA.INSEE.METADATA.example).is_valid)
        self.assertFalse(validate("FRA", FRA.TaxIDNumber.METADATA.example).is_valid)


if __name__ == "__main__":
    main()
