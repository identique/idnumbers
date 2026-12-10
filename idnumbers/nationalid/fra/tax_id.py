import re

from ..metadata import IdMetadata
from ..util import match_regexp


class TaxIDNumber:
    """
    French individual tax identification number (numéro fiscal de référence or numéro SPI).

    The compact input has 13 ASCII digits. The first digit is 0, 1, 2 or 3, and the last three digits are the
    remainder of the first ten digits modulo 511, padded with leading zeros. Validation does not check issuance.
    """

    METADATA = IdMetadata(
        **{
            "iso3166_alpha2": "FR",
            "min_length": 13,
            "max_length": 13,
            "parsable": False,
            "checksum": True,
            "regexp": re.compile(r"^(?P<body>[0-3][0-9]{9})(?P<checksum>[0-9]{3})$"),
            "alias_of": None,
            "names": ["Tax Identification Number", "TIN", "Numéro fiscal de référence", "Numéro SPI"],
            "links": [
                "https://www.impots.gouv.fr/sites/default/files/media/1_metier/3_partenaire/tiers_declarants/spi/algorithme_spi.pdf",
                "https://www.oecd.org/content/dam/oecd/en/topics/policy-issue-focus/aeoi/france-tin.pdf",
            ],
            "deprecated": False,
            "country_name": "France",
            "id_type": "Tax Identification Number",
            "official_name": "Numéro fiscal de référence",
            "display_format": "{0123}#########CCC",
            "example": "0123456789211",
            "checksum_algorithm": "Mod 511 (first ten digits modulo 511, written as a three-digit key)",
            "masks": ("#############",),
        }
    )

    @staticmethod
    def validate(id_number: str) -> bool:
        """Return whether the number has the SPI format and a matching check key."""
        return TaxIDNumber.checksum(id_number)

    @staticmethod
    def checksum(id_number: str) -> bool:
        """Check the SPI key; return False for malformed input."""
        match = match_regexp(id_number, TaxIDNumber.METADATA.regexp)
        if match is None:
            return False
        return int(match.group("body")) % 511 == int(match.group("checksum"))
