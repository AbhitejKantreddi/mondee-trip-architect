"""Lightweight currency inference used by the mock fallback and as a hint.

Real mode lets the LLM infer the destination's local currency. This module gives
the deterministic mock a sensible local currency + a rough USD scale factor so
budgets look plausible for any country (e.g. INR for India, JPY for Japan).
"""
from __future__ import annotations

# Approximate units per 1 USD — only used to make MOCK numbers look local.
SCALE_BY_CODE = {
    "USD": 1, "EUR": 0.92, "GBP": 0.79, "JPY": 155, "INR": 83, "AED": 3.67,
    "AUD": 1.52, "CAD": 1.36, "SGD": 1.35, "CNY": 7.2, "HKD": 7.8, "CHF": 0.9,
    "NZD": 1.63, "THB": 36, "MYR": 4.7, "IDR": 15800, "VND": 25000, "PHP": 58,
    "KRW": 1350, "TWD": 32, "ZAR": 18.5, "BRL": 5.1, "MXN": 17, "ARS": 900,
    "TRY": 32, "EGP": 48, "MAD": 10, "SAR": 3.75, "QAR": 3.64, "LKR": 300,
    "NPR": 133, "PKR": 278, "BDT": 118, "KES": 129, "NGN": 1500, "RUB": 92,
    "PLN": 4, "CZK": 23, "HUF": 360, "SEK": 10.6, "NOK": 10.7, "DKK": 6.9,
    "ILS": 3.7, "COP": 3900, "CLP": 950, "PEN": 3.7,
}

# destination keyword (lowercase substring) -> currency code
_KEYWORD_CURRENCY: list[tuple[tuple[str, ...], str]] = [
    (("india", "jaipur", "delhi", "new delhi", "mumbai", "bombay", "goa", "kerala",
      "kochi", "cochin", "agra", "bangalore", "bengaluru", "chennai", "hyderabad",
      "kolkata", "udaipur", "jodhpur", "varanasi", "rishikesh", "amritsar", "pune",
      "shimla", "manali", "darjeeling", "leh", "ladakh", "andaman", "mysore"), "INR"),
    (("japan", "tokyo", "kyoto", "osaka", "hokkaido", "okinawa", "nagoya"), "JPY"),
    (("uk", "united kingdom", "london", "england", "scotland", "edinburgh",
      "manchester", "wales"), "GBP"),
    (("dubai", "uae", "abu dhabi", "united arab"), "AED"),
    (("thailand", "bangkok", "phuket", "chiang mai", "krabi"), "THB"),
    (("singapore",), "SGD"),
    (("australia", "sydney", "melbourne", "brisbane", "perth"), "AUD"),
    (("canada", "toronto", "vancouver", "montreal"), "CAD"),
    (("china", "beijing", "shanghai", "shenzhen", "guangzhou"), "CNY"),
    (("hong kong",), "HKD"),
    (("switzerland", "zurich", "geneva"), "CHF"),
    (("new zealand", "auckland", "queenstown"), "NZD"),
    (("malaysia", "kuala lumpur", "langkawi"), "MYR"),
    (("indonesia", "bali", "jakarta", "ubud"), "IDR"),
    (("vietnam", "hanoi", "ho chi minh", "saigon", "da nang"), "VND"),
    (("philippines", "manila", "cebu", "boracay"), "PHP"),
    (("korea", "seoul", "busan"), "KRW"),
    (("taiwan", "taipei"), "TWD"),
    (("south africa", "cape town", "johannesburg"), "ZAR"),
    (("brazil", "rio", "sao paulo"), "BRL"),
    (("mexico", "cancun", "mexico city", "tulum"), "MXN"),
    (("turkey", "istanbul", "cappadocia", "antalya"), "TRY"),
    (("egypt", "cairo", "luxor"), "EGP"),
    (("morocco", "marrakech", "fez", "casablanca"), "MAD"),
    (("saudi", "riyadh", "jeddah"), "SAR"),
    (("qatar", "doha"), "QAR"),
    (("sri lanka", "colombo", "kandy"), "LKR"),
    (("nepal", "kathmandu", "pokhara"), "NPR"),
    (("pakistan", "lahore", "karachi", "islamabad"), "PKR"),
    (("bangladesh", "dhaka"), "BDT"),
    (("kenya", "nairobi"), "KES"),
    (("nigeria", "lagos", "abuja"), "NGN"),
    (("russia", "moscow", "st petersburg"), "RUB"),
    (("poland", "warsaw", "krakow"), "PLN"),
    (("czech", "prague"), "CZK"),
    (("hungary", "budapest"), "HUF"),
    (("sweden", "stockholm"), "SEK"),
    (("norway", "oslo", "bergen"), "NOK"),
    (("denmark", "copenhagen"), "DKK"),
    (("israel", "tel aviv", "jerusalem"), "ILS"),
    (("colombia", "bogota", "medellin", "cartagena"), "COP"),
    (("chile", "santiago"), "CLP"),
    (("peru", "lima", "cusco", "machu"), "PEN"),
    (("usa", "united states", "new york", "los angeles", "san francisco", "miami",
      "chicago", "las vegas", "hawaii", "boston", "seattle", "orlando"), "USD"),
    # Eurozone
    (("france", "paris", "nice", "lyon", "spain", "madrid", "barcelona", "seville",
      "italy", "rome", "venice", "florence", "milan", "naples", "germany", "berlin",
      "munich", "portugal", "lisbon", "porto", "netherlands", "amsterdam", "greece",
      "athens", "santorini", "ireland", "dublin", "austria", "vienna", "belgium",
      "brussels", "croatia", "dubrovnik", "finland", "helsinki"), "EUR"),
]


def infer_currency(destination: str | None, fallback: str = "USD") -> str:
    d = (destination or "").lower()
    for keywords, code in _KEYWORD_CURRENCY:
        if any(k in d for k in keywords):
            return code
    return fallback


def scale_amount(usd: float, code: str) -> int:
    """Scale a USD amount to a local-currency amount and round it nicely (mock only)."""
    v = usd * SCALE_BY_CODE.get(code, 1)
    if v >= 100000:
        return int(round(v, -3))
    if v >= 10000:
        return int(round(v, -2))
    if v >= 1000:
        return int(round(v, -2))
    if v >= 100:
        return int(round(v, -1))
    return int(round(v))
