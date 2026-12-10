from types import SimpleNamespace

from .fra.insee import INSEE as INSEE
from .fra.tax_id import TaxIDNumber as TaxIDNumber
from .util import alias_of

NationalID = alias_of(INSEE)
"""alias of INSEE"""

TIN = SimpleNamespace(individual=TaxIDNumber)
"""French tax identification numbers. Only the individual SPI is supported."""
