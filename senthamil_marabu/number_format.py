"""எண் வெளியீட்டு நெறி.

- மூல நூற்பா உள்ளடக்கத்தில் எண் சொல்லைத் திருத்துவதில்லை.
- நூல்வழிப் பெயராக்கத்துக்கு இங்கே உள்ள `nool_enn` `senthamil_marabu.en.peyar`-ஐ பயன்படுத்துகிறது.
- வாசகருக்கான நூல், தொகுப்பு, அட்டவணை வெளியீடுகளில் சாதாரண இலக்க வடிவமே பயன்படுகிறது.
"""

from __future__ import annotations

from decimal import Decimal
from numbers import Integral, Real


def nool_enn(value: int) -> str:
    """நூல்விதிக்கு அமைந்த எண்ணுப்பெயர் (1–100000)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("நூல்வழி எண் முழு எண்ணாக இருக்க வேண்டும்")
    if not 1 <= value <= 100000:
        raise ValueError("நூல்வழி எண் 1 முதல் 100000 வரை இருக்க வேண்டும்")
    from .en import peyar

    return peyar(value)["peyar"]


def reader_enn(value: int | float | Decimal) -> str:
    """வாசகருக்கான சாதாரண இலக்க வடிவம்."""
    if isinstance(value, bool):
        raise TypeError("பூலியன் எண் அல்ல")
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("தசம எண் முடிவுள்ளதாக இருக்க வேண்டும்")
        return str(value)
    if isinstance(value, Integral):
        return str(int(value))
    if isinstance(value, Real):
        if not float(value) == float(value) or float(value) in (float("inf"), float("-inf")):
            raise ValueError("எண் முடிவுள்ளதாக இருக்க வேண்டும்")
        return str(value)
    raise TypeError("வாசகருக்கான எண் முழு, தசம அல்லது மெய் எண்ணாக இருக்க வேண்டும்")


def reader_percent(value: Real) -> str:
    """சதவீதத்தை சாதாரண வாசக வடிவில் தரும்."""
    return f"{reader_enn(value)}%"


def preserve_sutra_moolam(moolam: str) -> str:
    """மூலச்சூத்திரப் பாடத்தை எந்த எண் மாற்றமும் இல்லாமல் அப்படியே தரும்."""
    if not isinstance(moolam, str):
        raise TypeError("சூத்திரப் பாடம் உரையாக இருக்க வேண்டும்")
    return moolam
