"""API ReQup: catat transaksi dari teks OCR, list, dan ringkasan dashboard."""

import hashlib
import hmac
import os
import re
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Literal

import psycopg
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response
from psycopg.rows import dict_row
from pydantic import BaseModel

from parser import WIB, category_for, parse_receipt

app = FastAPI(title="ReQup API")

COLUMNS = (
    "id, amount, type, merchant, category, source, raw_text, transaction_date, created_at"
)


def require_token(authorization: str = Header(default="")):
    token = os.environ.get("API_TOKEN")
    if not token or authorization != f"Bearer {token}":
        raise HTTPException(401, "Unauthorized")


def get_db():
    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        raise HTTPException(500, "DATABASE_URL belum diatur")
    try:
        with psycopg.connect(dsn, row_factory=dict_row, connect_timeout=10) as conn:
            yield conn
    except psycopg.OperationalError:
        raise HTTPException(503, "Database tidak bisa dihubungi")


def month_range(month: str):
    if not re.fullmatch(r"\d{4}-\d{2}", month):
        raise HTTPException(422, "month harus format YYYY-MM")
    year, mon = int(month[:4]), int(month[5:])
    if not 1 <= mon <= 12:
        raise HTTPException(422, "month tidak valid")
    start = datetime(year, mon, 1, tzinfo=WIB)
    end = datetime(year + (mon == 12), mon % 12 + 1, 1, tzinfo=WIB)
    return start, end


class LoginIn(BaseModel):
    username: str
    password: str


@app.post("/api/login")
def login(payload: LoginIn):
    user = os.environ.get("APP_USERNAME")
    password = os.environ.get("APP_PASSWORD")
    token = os.environ.get("API_TOKEN")
    if not (user and password and token):
        raise HTTPException(500, "Login belum dikonfigurasi")
    user_ok = hmac.compare_digest(payload.username.encode(), user.encode())
    pass_ok = hmac.compare_digest(payload.password.encode(), password.encode())
    if not (user_ok and pass_ok):
        raise HTTPException(401, "Username atau kata sandi salah")
    return {"token": token}


class TransactionIn(BaseModel):
    raw_text: str | None = None
    amount: Decimal | None = None
    type: Literal["in", "out"] | None = None
    merchant: str | None = None
    category: str | None = None
    source: str = "gopay"
    transaction_date: datetime | None = None


@app.post("/api/transactions", dependencies=[Depends(require_token)])
def create_transaction(
    payload: TransactionIn,
    response: Response,
    conn=Depends(get_db),
):
    if not payload.raw_text and payload.amount is None:
        raise HTTPException(422, "Isi raw_text atau amount")

    parsed = parse_receipt(payload.raw_text) if payload.raw_text else {}
    amount = payload.amount if payload.amount is not None else parsed.get("amount")
    if amount is None or amount <= 0:
        raise HTTPException(422, "Nominal tidak terbaca, kirim amount eksplisit")

    tx_type = payload.type or parsed.get("type") or "out"
    merchant = payload.merchant if payload.merchant is not None else parsed.get("merchant")
    source = (payload.source or "gopay").strip().lower() or "gopay"
    tx_date = payload.transaction_date or parsed.get("transaction_date") or datetime.now(WIB)
    if tx_date.tzinfo is None:
        tx_date = tx_date.replace(tzinfo=WIB)

    category = payload.category or parsed.get("category") or category_for(
        payload.raw_text or "", tx_type, merchant
    )

    if payload.raw_text:
        basis = " ".join(payload.raw_text.split()).lower()
    else:
        basis = f"{source}|{tx_type}|{amount}|{merchant}|{tx_date.isoformat()}"
    dedup_key = hashlib.sha256(basis.encode()).hexdigest()

    with conn.cursor() as cur:
        cur.execute(
            f"""
            INSERT INTO transactions
                (amount, type, merchant, category, source, raw_text, dedup_key, transaction_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (dedup_key) DO NOTHING
            RETURNING {COLUMNS}
            """,
            (amount, tx_type, merchant, category, source, payload.raw_text, dedup_key, tx_date),
        )
        row = cur.fetchone()
        duplicate = row is None
        if duplicate:
            cur.execute(f"SELECT {COLUMNS} FROM transactions WHERE dedup_key = %s", (dedup_key,))
            row = cur.fetchone()
    conn.commit()
    response.status_code = 200 if duplicate else 201
    return {**row, "duplicate": duplicate}


@app.get("/api/transactions", dependencies=[Depends(require_token)])
def list_transactions(
    month: str | None = None,
    source: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    conn=Depends(get_db),
):
    where, params = [], []
    if month:
        start, end = month_range(month)
        where.append("transaction_date >= %s AND transaction_date < %s")
        params += [start, end]
    if source:
        where.append("source = %s")
        params.append(source.lower())
    clause = f"WHERE {' AND '.join(where)}" if where else ""
    params += [limit, offset]
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT {COLUMNS} FROM transactions {clause} "
            "ORDER BY transaction_date DESC, id DESC LIMIT %s OFFSET %s",
            params,
        )
        return cur.fetchall()


@app.get("/api/summary", dependencies=[Depends(require_token)])
def summary(month: str | None = None, conn=Depends(get_db)):
    month = month or datetime.now(WIB).strftime("%Y-%m")
    start, end = month_range(month)
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                COALESCE(SUM(amount) FILTER (WHERE type = 'in'), 0) AS total_in,
                COALESCE(SUM(amount) FILTER (WHERE type = 'out'), 0) AS total_out
            FROM transactions
            WHERE transaction_date >= %s AND transaction_date < %s
            """,
            (start, end),
        )
        totals = cur.fetchone()
        cur.execute(
            """
            SELECT COALESCE(SUM(CASE WHEN type = 'in' THEN amount ELSE -amount END), 0) AS balance
            FROM transactions
            """
        )
        balance = cur.fetchone()["balance"]
        cur.execute(
            """
            SELECT category, SUM(amount) AS total
            FROM transactions
            WHERE type = 'out' AND transaction_date >= %s AND transaction_date < %s
            GROUP BY category ORDER BY total DESC
            """,
            (start, end),
        )
        by_category = cur.fetchall()
    total_in, total_out = totals["total_in"], totals["total_out"]
    return {
        "month": month,
        "total_in": total_in,
        "total_out": total_out,
        "monthly_balance": total_in - total_out,
        "balance": balance,
        "by_category": by_category,
    }
