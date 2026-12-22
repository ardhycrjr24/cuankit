"""cuankit - generator & validator data Indonesia yang valid secara struktur."""

__version__ = "0.1.0"

from .generators import gen_nama, gen_nik, gen_phone, generate  # noqa: F401
from .validators import check_nik, check_phone, is_valid_nik, is_valid_phone, parse  # noqa: F401

__all__ = [
    "__version__",
    "generate",
    "gen_nik",
    "gen_phone",
    "gen_nama",
    "check_nik",
    "check_phone",
    "is_valid_nik",
    "is_valid_phone",
    "parse",
]
