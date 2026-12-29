"""Parser teks OCR struk -> transaksi terstruktur (fokus GoPay dulu)."""

import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal

WIB = timezone(timedelta(hours=7))

RP_RE = re.compile(r"(?:Rp\.?|IDR)\s*([0-9][0-9.,]*)", re.I)
INCOME_RE = re.compile(
    r"\b(diterima|menerima|dana masuk|uang masuk|transfer masuk|received|incoming)\b", re.I
)

MERCHANT_PATTERNS = [
    r"(?:pembayaran|bayar|transfer|kirim(?:\s+uang)?)[^\n]*?\b(?:ke|kepada)\s+([^\n]+)",
    r"(?:diterima|menerima|dana masuk|transfer masuk)[^\n]*?\b(?:dari|oleh)\s+([^\n]+)",
    r"(?:merchant|toko|nama merchant|nama)\s*[:\-]\s*([^\n]+)",
    r"^(?:ke|kepada|dari)\s+([^\n]+)",
]

CATEGORY_RULES = [
    (
        "Makanan & Minuman",
        r"kopi|kafe|cafe|resto|makan|bakso|mie|ayam|burger|pizza|starbucks|kenangan|"
        r"janji jiwa|tuku|gofood|grabfood|es teh|minuman|warung|warteg",
    ),
    (
        "Transportasi",
        r"gojek|grab|goride|gocar|ojek|taksi|taxi|bensin|pertalite|pertamax|parkir|"
        r"tol|transjakarta|mrt|lrt|krl|kereta|tiket",
    ),
    (
        "Belanja",
        r"indomaret|alfamart|alfamidi|supermarket|hypermart|transmart|shopee|tokopedia|"
        r"lazada|blibli|uniqlo|miniso",
    ),
    (
        "Tagihan",
        r"pln|listrik|pulsa|telkomsel|indosat|\bxl\b|axis|\btri\b|wifi|internet|bpjs|"
        r"pdam|tagihan|langganan|netflix|spotify",
    ),
]

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "mei": 5, "may": 5, "jun": 6,
    "jul": 7, "agu": 8, "ags": 8, "aug": 8, "sep": 9, "okt": 10, "oct": 10,
    "nov": 11, "des": 12, "dec": 12,
}


def _amount(text):
    values = []
    for raw in RP_RE.findall(text):
        raw = raw.rstrip(".,")
        if "," in raw:
            head, _, tail = raw.rpartition(",")
            raw = head if len(tail) == 2 else raw.replace(",", "")
        raw = raw.replace(".", "")
        if raw.isdigit() and int(raw) > 0:
            values.append(Decimal(raw))
    return max(values) if values else None


def _merchant(text):
    for pattern in MERCHANT_PATTERNS:
        m = re.search(pattern, text, re.I | re.M)
        if not m:
            continue
        name = re.split(r"\s*(?:Rp|IDR)\s*|\s{2,}|\s*[•|]\s*", m.group(1), maxsplit=1)[0]
        name = name.strip(" -:.,")
        if name and len(name) <= 80 and not re.search(r"\d{3,}", name):
            return name
    return None


def _date(text, now):
    patterns = [
        (r"(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T](\d{1,2})[:.](\d{2}))?", "ymd"),
        (r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})(?:[ ,]+(\d{1,2})[:.](\d{2}))?", "dmy"),
        (r"(\d{1,2})\s+([A-Za-z]{3,9})\s+(\d{4})(?:[ ,•|]+(\d{1,2})[:.](\d{2}))?", "dMy"),
    ]
    for pattern, kind in patterns:
        m = re.search(pattern, text)
        if not m:
            continue
        try:
            if kind == "ymd":
                y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
            elif kind == "dmy":
                d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            else:
                d, y = int(m.group(1)), int(m.group(3))
                mo = MONTHS.get(m.group(2).lower()[:3])
                if mo is None:
                    continue
            hh = int(m.group(4) or 0)
            mm = int(m.group(5) or 0)
            return datetime(y, mo, d, hh, mm, tzinfo=WIB)
        except (ValueError, TypeError):
            continue
    return now.astimezone(WIB)


def category_for(text, tx_type, merchant=None):
    if tx_type == "in":
        return "Pemasukan"
    haystack = f"{merchant or ''} {text}".lower()
    for name, pattern in CATEGORY_RULES:
        if re.search(pattern, haystack):
            return name
    return "Lainnya"


def parse_receipt(text, now=None):
    now = now or datetime.now(WIB)
    text = text or ""
    amount = _amount(text)
    tx_type = "in" if INCOME_RE.search(text) else "out"
    merchant = _merchant(text)
    return {
        "amount": amount,
        "type": tx_type,
        "merchant": merchant,
        "category": category_for(text, tx_type, merchant),
        "transaction_date": _date(text, now),
    }
