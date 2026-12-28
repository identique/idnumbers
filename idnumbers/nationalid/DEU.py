from types import SimpleNamespace

from .deu.tax_id import TaxID as TaxID
from .deu.tax_number import TaxNumber as TaxNumber
from .util import alias_of

NationalID = alias_of(TaxID)
"""alias of TaxID"""
IdNr = alias_of(TaxID)
"""alias of TaxID"""
Steuernummer = alias_of(TaxNumber)
"""alias of TaxNumber"""

TIN = SimpleNamespace(**{"individual": TaxID, "entity": TaxNumber})
"""
The OECD Germany TIN sheet lists the 11-digit IdNr for individuals and the Steuernummer as the fallback for entities:
https://www.oecd.org/content/dam/oecd/en/topics/policy-issue-focus/aeoi/germany-tin.pdf

The entity validator accepts only the 13-digit ELSTER format of the Steuernummer. It does not validate the separate
Wirtschafts-Identifikationsnummer (W-IdNr), which the BZSt is introducing in stages:
https://bzst.de/DE/Unternehmen/Identifikationsnummern/Wirtschafts-Identifikationsnummer/FAQ/faq_widnr.html
"""
