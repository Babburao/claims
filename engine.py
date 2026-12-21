"""
engine.py - the "brain" that cleans messy files and works out the money stuck.

Real distributor files are messy:
  - different column names ("Party Name", "Claim Amt", "कंपनी")
  - title rows on top (Tally exports start with the firm name and dates)
  - money written as "₹12,345", "Rs. 500/-", "12,345.00"
  - dates in many formats (05-07-2026, 2026/07/05, Excel numbers)
  - the same brand written 3 ways ("NIMBU DRINKS PVT LTD", "Nimbu drinks")
  - total rows, empty rows
  - sometimes no claim number on payments, sometimes no payments file at all

This file fixes all of that before any maths happens. No AI needed: rules + fuzzy matching.
"""

import re
from difflib import SequenceMatcher, get_close_matches

import pandas as pd

# ---------------------------------------------------------------------------
# 1) Words people actually use for each column (English, Hinglish, Hindi, Tally)
# ---------------------------------------------------------------------------
SYNONYMS = {
    "claim_id": ["claim id", "claim no", "claim number", "claim ref", "against claim", "against claim no",
                 "against ref", "adj claim", "ref no", "reference no", "reference",
                 "debit note no", "dn no", "voucher no", "vch no", "क्लेम नंबर", "क्लेम संख्या"],
    "brand": ["brand", "brand name", "company", "company name", "party", "party name", "principal",
              "supplier", "manufacturer", "firm", "ledger", "कंपनी", "ब्रांड", "पार्टी"],
    "claim_type": ["claim type", "type", "nature", "category", "claim nature", "scheme type", "particulars",
                   "प्रकार", "क्लेम प्रकार"],
    "amount_claimed": ["amount claimed", "claim amount", "claim amt", "claimed amount", "claim value", "amount",
                       "amt", "value", "debit amount", "rs", "rupees", "राशि", "रकम", "क्लेम राशि"],
    "date_raised": ["date raised", "claim date", "claim dt", "date", "dt", "raised on", "submitted on",
                    "submission date", "voucher date", "तारीख", "दिनांक", "क्लेम तारीख"],
    "amount_paid": ["amount paid", "paid amount", "paid", "received", "received amount", "recd amt", "recd",
                    "credit note amount", "cn amount", "cn amt", "settled amount", "settled", "credit amount",
                    "प्राप्त राशि", "मिला", "प्राप्त"],
    "date_paid": ["date paid", "paid date", "paid on", "received date", "recd dt", "recd date", "cn date",
                  "credit note date", "settlement date", "settled on", "प्राप्ति तारीख"],
    "sku": ["sku", "item", "item name", "product", "product name", "stock item", "particulars", "आइटम", "माल"],
    "cost_per_case": ["cost per case", "rate", "cost", "purchase rate", "price", "landing price", "rate per case",
                      "दर", "रेट"],
    "cases_bought": ["cases bought", "purchased", "purchase qty", "qty purchased", "inward", "inward qty",
                     "bought", "खरीदा", "खरीद"],
    "cases_sold": ["cases sold", "sold", "sales qty", "qty sold", "outward", "outward qty", "बेचा", "बिक्री"],
    "unsold_value": ["unsold value", "closing value", "stock value", "closing stock value", "value of stock",
                     "बचा माल मूल्य"],
    "closing_qty": ["closing qty", "closing stock", "balance qty", "stock qty", "unsold cases", "बचा माल"],
}

# Which fields each file needs. "need" must be found; "nice" are optional.
FILE_FIELDS = {
    "claims": {"need": ["brand", "amount_claimed", "date_raised"],
               "nice": ["claim_id", "claim_type", "amount_paid", "date_paid"]},
    "payments": {"need": ["amount_paid"], "nice": ["claim_id", "brand", "date_paid"]},
    "stock": {"need": ["brand"], "nice": ["sku", "cost_per_case", "cases_bought", "cases_sold",
                                          "unsold_value", "closing_qty"]},
}


def _norm(text):
    """Lower-case, keep letters/digits (incl. Hindi), single spaces."""
    text = str(text).lower().strip()
    text = re.sub(r"[_\-\.\(\)/#:]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _score(header, field):
    """How well a column header matches a field (0-100)."""
    h = _norm(header)
    if not h or h.startswith("unnamed"):
        return 0
    best = 0
    for syn in SYNONYMS[field]:
        s = _norm(syn)
        if h == s:
            return 100
        if len(s) > 1 and (f" {s} " in f" {h} "):
            best = max(best, 70 + min(25, len(s)))   # longer match = more sure
        best = max(best, int(SequenceMatcher(None, h, s).ratio() * 75))
    # "amount" alone is ambiguous: if the header says paid/received, it's a payment column
    if field == "amount_claimed" and re.search(r"paid|recd|receiv|settl|credit|cn ", h + " "):
        best = min(best, 30)
    if field == "claim_id" and re.search(r"amt|amount|value|date|dt|rs", h):
        best = min(best, 30)
    # "CN No" / "Credit Note No" is the credit note's own number, not the claim it pays
    if field == "claim_id" and re.search(r"\bcn\b|credit|receipt", h) and not re.search(r"claim|against|ref", h):
        best = min(best, 20)
    if re.fullmatch(r"(sr|s|sl)( no)?|serial( no)?|#", h):
        return 0
    if field == "date_raised" and re.search(r"paid|recd|receiv|settl|cn ", h + " "):
        best = min(best, 30)
    return best


def find_header_row(raw):
    """Tally/ERP exports often have title rows on top. Find the row that looks most like headers."""
    best_row, best_hits = 0, -1
    for i in range(min(15, len(raw))):
        cells = [c for c in raw.iloc[i].tolist() if isinstance(c, str) and c.strip()]
        hits = sum(1 for c in cells if max(_score(c, f) for f in SYNONYMS) >= 70)
        if hits > best_hits:
            best_row, best_hits = i, hits
    if best_hits >= 2:
        return best_row
    # Fallback: top row is all words, and the rows below have numbers/dates -> top row is the header
    if len(raw) >= 2:
        top = [c for c in raw.iloc[0].tolist() if pd.notna(c)]
        all_words = top and all(isinstance(c, str) and not re.fullmatch(r"[\d\s,./-]+", c) for c in top)
        below = raw.iloc[1:6].astype(str)
        has_values = below.apply(lambda col: parse_money(col).notna().mean() > .5 or
                                 parse_dates(col).notna().mean() > .5).any()
        if all_words and has_values and len(top) >= max(2, raw.shape[1] - 1):
            return 0
    return None


def prepare(raw):
    """Clean one raw sheet and find its real header row. Returns (DataFrame, had_header)."""
    raw = raw.dropna(how="all").dropna(axis=1, how="all").reset_index(drop=True)
    hdr = find_header_row(raw)
    if hdr is None:
        # No header at all: give columns simple names, guess later from the content
        raw.columns = [f"Column {i + 1}" for i in range(raw.shape[1])]
        return raw, False
    cols, seen = [], {}
    for i, c in enumerate(raw.iloc[hdr].tolist()):
        c = str(c).strip() if pd.notna(c) and str(c).strip() else f"Column {i + 1}"
        seen[c] = seen.get(c, 0) + 1
        cols.append(c if seen[c] == 1 else f"{c} ({seen[c]})")
    df = raw.iloc[hdr + 1:].copy()
    df.columns = cols
    return df.reset_index(drop=True), True


def read_table(file_or_path):
    """Read the first sheet of an Excel/CSV file (kept for old scripts/tests)."""
    name = getattr(file_or_path, "name", str(file_or_path)).lower()
    reader = pd.read_csv if name.endswith(".csv") else pd.read_excel
    return prepare(reader(file_or_path, header=None, dtype=object))


# ---------------------------------------------------------------------------
# 2) Guess which column is which (by name first, then by what's inside)
# ---------------------------------------------------------------------------
def _looks_like(series):
    """Describe column content: 'date', 'money', 'text' or 'id'."""
    s = series.dropna().astype(str).head(30)
    if s.empty:
        return "empty"
    dates = parse_dates(s).notna().mean()
    money = parse_money(s).notna().mean()
    if dates > 0.7 and not s.str.fullmatch(r"\d{1,6}(\.\d+)?").mean() > 0.7:
        return "date"
    if money > 0.8:
        return "money"
    if s.str.contains(r"\d").mean() > 0.8 and s.str.contains(r"[A-Za-z]").mean() > 0.5:
        return "id"
    return "text"


def guess_columns(df, kind):
    """Return {field: column_name or None} plus a confidence flag."""
    fields = FILE_FIELDS[kind]["need"] + FILE_FIELDS[kind]["nice"]
    pairs = sorted(((_score(col, f), f, col) for f in fields for col in df.columns), reverse=True)
    mapping, used = {}, set()
    for score, f, col in pairs:
        if score >= 60 and f not in mapping and col not in used:
            mapping[f] = col
            used.add(col)

    # Tally day books keep the company in "Particulars" (or "Ledger"): use it when no brand column exists
    if "brand" not in mapping and kind in ("claims", "payments"):
        col = next((c for c in df.columns if _norm(c) in ("particulars", "ledger", "ledger name", "account")), None)
        if col is not None:
            if mapping.get("claim_type") == col:
                del mapping["claim_type"]
            mapping["brand"] = col
            used.add(col)
    # Payment files often have one plain "Date" / "दिनांक" column: that is the date the money came
    if kind == "payments" and "date_paid" not in mapping:
        col = max((c for c in df.columns if c not in used), key=lambda c: _score(c, "date_raised"), default=None)
        if col is not None and _score(col, "date_raised") >= 60:
            mapping["date_paid"] = col
            used.add(col)

    # Fallback by content (for files with no header or odd names)
    kinds = {c: _looks_like(df[c]) for c in df.columns if c not in used}
    free = [c for c in df.columns if c not in used]
    if kind == "claims":
        if "date_raised" not in mapping:
            c = next((c for c in free if kinds[c] == "date"), None)
            if c: mapping["date_raised"] = c; used.add(c); free.remove(c)
        if "amount_claimed" not in mapping:
            c = next((c for c in free if kinds[c] == "money"), None)
            if c: mapping["amount_claimed"] = c; used.add(c); free.remove(c)
        if "claim_id" not in mapping:
            c = next((c for c in free if kinds[c] == "id"), None)
            if c: mapping["claim_id"] = c; used.add(c); free.remove(c)
        if "brand" not in mapping:
            texts = [c for c in free if kinds[c] == "text"]
            if texts:  # brand = text column with fewest different values
                c = min(texts, key=lambda c: df[c].nunique())
                mapping["brand"] = c; used.add(c); free.remove(c)
    if kind == "payments" and "amount_paid" not in mapping:
        c = next((c for c in free if kinds[c] == "money"), None)
        if c: mapping["amount_paid"] = c

    missing = [f for f in FILE_FIELDS[kind]["need"] if f not in mapping]
    confident = not missing and all(_score(mapping[f], f) >= 60 for f in FILE_FIELDS[kind]["need"])
    return {f: mapping.get(f) for f in fields}, missing, confident


# ---------------------------------------------------------------------------
# 3) Clean values
# ---------------------------------------------------------------------------
def parse_money(s):
    """'₹12,345', 'Rs. 500/-', '12,345.00', '(1,200)' -> numbers."""
    t = s.astype(str).str.strip()
    neg = t.str.match(r"^\(.*\)$")
    t = (t.str.replace(r"(?i)(₹|rs\.?|inr|/-|\s|,)", "", regex=True)
          .str.replace(r"^\((.*)\)$", r"\1", regex=True)
          .str.replace(r"(?i)(cr|dr)$", "", regex=True))
    out = pd.to_numeric(t, errors="coerce")
    return out.where(~neg, -out)


def _one_date(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return pd.NaT
    if hasattr(v, "year"):
        return pd.Timestamp(v)
    txt = str(v).strip()
    try:
        num = float(txt)
        if 30000 <= num <= 60000:        # Excel stores dates as numbers
            return pd.Timestamp("1899-12-30") + pd.Timedelta(days=num)
        return pd.NaT                     # a plain number is not a date
    except ValueError:
        pass
    if not re.search(r"[-/. ]", txt):
        return pd.NaT
    try:
        if re.match(r"^\d{4}[-/.]\d{1,2}[-/.]\d{1,2}", txt):     # 2026-07-05
            return pd.Timestamp(re.sub(r"[/.]", "-", txt[:10]))
        d = pd.to_datetime(txt, dayfirst=True)                     # 05-07-2026, 5/7/26, 05 Jul 2026
        return d if 2000 <= d.year <= 2100 else pd.NaT
    except (ValueError, OverflowError, pd.errors.OutOfBoundsDatetime):
        return pd.NaT


def parse_dates(s):
    """Handles 05-07-2026, 5/7/26, 2026-07-05, '05 Jul 2026' and Excel serial numbers."""
    return pd.to_datetime(pd.Series(s).map(_one_date), errors="coerce")


SUFFIXES = r"\b(pvt|private|ltd|limited|llp|inc|co|company|india|industries|enterprises|corp|corporation)\b\.?"


def clean_brand(s):
    """'NIMBU DRINKS PVT. LTD.' -> 'Nimbu Drinks'; keeps 'ZingCola' as it is."""
    def one(v):
        v = re.sub(r"[\.\,&]", " ", str(v).strip())
        v = re.sub(SUFFIXES, " ", v, flags=re.I)
        v = re.sub(r"\s+", " ", v).strip()
        return v.title() if (v.isupper() or v.islower()) else v
    return s.apply(one)


def merge_similar_brands(s):
    """Join near-identical spellings ('Nimbu Drink', 'NIMBU DRINKS') into one name."""
    counts = s.value_counts()
    key_to_name, canon, changes = {}, {}, {}
    for name in counts.index:                      # most common spelling wins
        key = re.sub(r"\s+", "", name.lower())
        match = get_close_matches(key, list(key_to_name), n=1, cutoff=0.86)
        if match:
            canon[name] = key_to_name[match[0]]
            if canon[name] != name:
                changes[name] = canon[name]
        else:
            key_to_name[key] = name
            canon[name] = name
    return s.map(canon), changes


def align_brands(s, reference):
    """Make brand names in another file (payments, stock) match the names used in the claims file."""
    ref = {re.sub(r"\s+", "", r.lower()): r for r in reference}
    def one(b):
        key = re.sub(r"\s+", "", str(b).lower())
        m = get_close_matches(key, list(ref), n=1, cutoff=0.8)
        return ref[m[0]] if m else b
    return s.apply(one)


TYPE_WORDS = {
    "Scheme": ["scheme", "offer", "discount", "promo", "target", "incentive", "योजना", "स्कीम"],
    "Expiry": ["expiry", "expired", "exp", "near expiry", "एक्सपायरी"],
    "Damage": ["damage", "damaged", "breakage", "leak", "broken", "नुकसान", "टूटा"],
    "Price drop": ["price", "rate diff", "rate difference", "price drop", "price protection", "रेट"],
}


def clean_type(s):
    def one(v):
        v = str(v).lower()
        for k, words in TYPE_WORDS.items():
            if any(w in v for w in words):
                return k
        return "Other"
    return s.apply(one)


def clean_id(s):
    return s.astype(str).str.strip().str.upper().str.replace(r"\s+", "", regex=True)


# ---------------------------------------------------------------------------
# 4) Build clean tables from a file + column mapping
# ---------------------------------------------------------------------------
TOTAL_ROW = r"(?i)^\s*(?:grand\s*)?total|^\s*कुल"


def build_claims(df, m):
    notes = {}
    out = pd.DataFrame(index=df.index)
    out["brand"] = clean_brand(df[m["brand"]])
    out["amount_claimed"] = parse_money(df[m["amount_claimed"]])
    out["date_raised"] = parse_dates(df[m["date_raised"]])
    out["claim_id"] = clean_id(df[m["claim_id"]]) if m.get("claim_id") else [f"ROW-{i + 1}" for i in range(len(df))]
    out["claim_type"] = clean_type(df[m["claim_type"]]) if m.get("claim_type") else "Other"
    if m.get("amount_paid"):
        out["amount_paid"] = parse_money(df[m["amount_paid"]]).fillna(0)
        out["date_paid"] = parse_dates(df[m["date_paid"]]) if m.get("date_paid") else pd.NaT

    total_rows = df.astype(str).apply(lambda r: r.str.contains(TOTAL_ROW).any(), axis=1)
    bad = total_rows | out["amount_claimed"].isna() | out["date_raised"].isna() | out["brand"].isin(["", "Nan", "None"])
    notes["rows_read"] = len(out)
    notes["rows_skipped"] = int(bad.sum())
    out = out[~bad].copy()
    out["brand"], notes["brands_merged"] = merge_similar_brands(out["brand"])
    return out.reset_index(drop=True), notes


def build_payments(df, m):
    out = pd.DataFrame(index=df.index)
    out["amount_paid"] = parse_money(df[m["amount_paid"]])
    out["claim_id"] = clean_id(df[m["claim_id"]]) if m.get("claim_id") else None
    out["brand"] = clean_brand(df[m["brand"]]) if m.get("brand") else None
    out["date_paid"] = parse_dates(df[m["date_paid"]]) if m.get("date_paid") else pd.NaT
    total_rows = df.astype(str).apply(lambda r: r.str.contains(TOTAL_ROW).any(), axis=1)
    out = out[~total_rows & out["amount_paid"].notna()].copy()
    return out.reset_index(drop=True)


def build_stock(df, m):
    out = pd.DataFrame(index=df.index)
    out["brand"] = clean_brand(df[m["brand"]])
    out["sku"] = df[m["sku"]].astype(str).str.strip() if m.get("sku") else "-"
    num = lambda f: parse_money(df[m[f]]) if m.get(f) else None
    cost, bought, sold = num("cost_per_case"), num("cases_bought"), num("cases_sold")
    value, closing = num("unsold_value"), num("closing_qty")
    if value is not None:
        out["unsold_value"] = value
        out["unsold_cases"] = closing if closing is not None else (bought - sold if bought is not None and sold is not None else None)
    elif closing is not None and cost is not None:
        out["unsold_cases"], out["unsold_value"] = closing, closing * cost
    elif bought is not None and sold is not None and cost is not None:
        out["unsold_cases"] = (bought - sold).clip(lower=0)
        out["unsold_value"] = out["unsold_cases"] * cost
    else:
        return None  # not enough info to value the stock
    out["sell_through"] = (100 * sold / bought).round(0) if bought is not None and sold is not None else None
    total_rows = df.astype(str).apply(lambda r: r.str.contains(TOTAL_ROW).any(), axis=1)
    out = out[~total_rows & out["unsold_value"].notna()].copy()
    out["brand"], _ = merge_similar_brands(out["brand"])
    return out.reset_index(drop=True)


# ---------------------------------------------------------------------------
# 5) Match claims to payments
# ---------------------------------------------------------------------------
def match_payments(claims, payments):
    """
    Three ways, depending on what the distributor has:
      A) claims file already has a 'received' column  -> use it
      B) payments have claim numbers                  -> match by claim number
      C) payments only have brand + amount            -> pay oldest claims first (per brand)
      D) no payments at all                           -> everything is pending
    """
    c = claims.copy()
    if "amount_paid" in c.columns:
        return c, "register"
    c["amount_paid"], c["date_paid"] = 0.0, pd.NaT
    if payments is None or payments.empty:
        return c, "none"

    # B) every payment that carries a known claim number is matched to that claim
    has_id = payments["claim_id"].notna() & payments["claim_id"].isin(c["claim_id"])
    by_id = payments[has_id]
    if not by_id.empty:
        p = by_id.groupby("claim_id").agg(paid=("amount_paid", "sum"), dp=("date_paid", "max"))
        c["amount_paid"] = c["claim_id"].map(p["paid"]).fillna(0)
        c["date_paid"] = c["claim_id"].map(p["dp"])

    # C) the rest (no claim number, or a number we don't know): pay that brand's oldest open claims first
    rest = payments[~has_id]
    used_brand = False
    if not rest.empty and rest["brand"].notna().any():
        rest = rest.copy()
        rest["brand"] = align_brands(rest["brand"], c["brand"].unique())
        known = set(c["brand"].unique())
        c = c.sort_values("date_raised")
        for brand, grp in rest.groupby("brand"):
            if brand not in known:
                continue                                    # payment from a brand with no claims here
            pot = grp["amount_paid"].sum()
            last = grp["date_paid"].max()
            for idx in c.index[(c["brand"] == brand)]:
                if pot <= 0:
                    break
                open_amt = c.at[idx, "amount_claimed"] - c.at[idx, "amount_paid"]
                if open_amt <= 0:
                    continue
                give = min(pot, open_amt)
                c.at[idx, "amount_paid"] += give
                if pd.isna(c.at[idx, "date_paid"]):
                    c.at[idx, "date_paid"] = last
                pot -= give
                used_brand = True
        c = c.sort_index()

    if not by_id.empty and used_brand:
        return c, "mixed"
    if not by_id.empty:
        return c, "by_claim_id"
    if used_brand:
        return c, "by_brand_oldest_first"
    return c, "none"


# ---------------------------------------------------------------------------
# 6) The final numbers
# ---------------------------------------------------------------------------
def analyse(claims, today):
    df = claims.copy()
    df["status"] = "paid"
    df.loc[df["amount_paid"] <= 0, "status"] = "pending"
    df.loc[(df["amount_paid"] > 0) & (df["amount_paid"] < df["amount_claimed"] - 1), "status"] = "short"
    df["pending_amt"] = df["amount_claimed"].where(df["status"] == "pending", 0)
    df["short_amt"] = (df["amount_claimed"] - df["amount_paid"]).where(df["status"] == "short", 0)
    df["money_due"] = df["pending_amt"] + df["short_amt"]
    df["days_open"] = (pd.Timestamp(today) - pd.to_datetime(df["date_raised"])).dt.days
    df["days_to_pay"] = (pd.to_datetime(df["date_paid"]) - pd.to_datetime(df["date_raised"])).dt.days
    return df


def brand_summary(cdf, stock=None):
    g = cdf.groupby("brand").agg(
        claimed=("amount_claimed", "sum"), pending=("pending_amt", "sum"), short=("short_amt", "sum"),
        avg_days=("days_to_pay", "mean"), n_claims=("brand", "size"),
        n_paid=("amount_paid", lambda x: (x > 0).sum()),
        n_short=("status", lambda x: (x == "short").sum()),
        n_old=("days_open", lambda x: 0),
    )
    old = cdf[(cdf["status"] != "paid") & (cdf["days_open"] > 90)].groupby("brand")
    g["old_amt"] = old["money_due"].sum()
    g["n_old"] = old.size()
    g = g.fillna({"old_amt": 0, "n_old": 0})
    g["short_ratio"] = (g["n_short"] / g["n_paid"].where(g["n_paid"] > 0)).fillna(0)
    g["pending_ratio"] = (g["pending"] / g["claimed"]).fillna(0)
    if stock is not None and not stock.empty:
        stock = stock.copy()
        stock["brand"] = align_brands(stock["brand"], cdf["brand"].unique())
        s = stock.groupby("brand").agg(unsold=("unsold_value", "sum"), unsold_cases=("unsold_cases", "sum"))
        if "sell_through" in stock and stock["sell_through"].notna().any():
            s["sell_through"] = stock.groupby("brand")["sell_through"].mean()
        g = g.join(s, how="outer")
    for col in ["unsold", "unsold_cases"]:
        if col not in g:
            g[col] = 0
    if "sell_through" not in g:
        g["sell_through"] = None
    g[["pending", "short", "unsold", "claimed", "old_amt", "n_old"]] = g[["pending", "short", "unsold", "claimed", "old_amt", "n_old"]].fillna(0)
    g["total_stuck"] = g["pending"] + g["short"] + g["unsold"]

    def light(r):
        bad = 0
        bad += (r["avg_days"] > 75) * 2 + (50 < r["avg_days"] <= 75) if pd.notna(r["avg_days"]) else 1
        bad += (r["short_ratio"] > 0.3) * 2 + (0.15 < r["short_ratio"] <= 0.3)
        bad += (r["pending_ratio"] > 0.5) * 2 + (0.25 < r["pending_ratio"] <= 0.5)
        st = r["sell_through"]
        if st is not None and pd.notna(st):
            bad += (st < 50) * 2 + (50 <= st < 75)
        return "red" if bad >= 5 else "yellow" if bad >= 2 else "green"

    g["light"] = g.apply(light, axis=1)
    return g.sort_values("total_stuck", ascending=False).reset_index()


# ---------------------------------------------------------------------------
# 7) ONE upload box: read every file and every sheet, work out what each one is
# ---------------------------------------------------------------------------
import io as _io

KINDS = ["claims", "payments", "stock"]

NAME_HINTS = {
    "payments": r"credit|\bcn\b|payment|receipt|received|recd|settle",
    "stock": r"stock|inventory|closing|godown|inward|item",
    "claims": r"claim|debit|\bdn\b|scheme|expiry|damage",
}
PAY_WORDS = r"credit|\bcn\b|receipt|received|recd|payment|settle"
CLAIM_WORDS = r"debit|\bdn\b|claim|scheme|expiry|damage"


def load_files(files):
    """files = [(name, bytes)]. Returns a list of raw sheets: {"file", "sheet", "raw"}."""
    out = []
    for name, data in files:
        low = name.lower()
        try:
            if low.endswith(".csv"):
                sheets = {"": pd.read_csv(_io.BytesIO(data), header=None, dtype=object)}
            else:
                sheets = pd.read_excel(_io.BytesIO(data), header=None, dtype=object, sheet_name=None)
        except Exception as e:  # damaged / password file etc.
            out.append({"file": name, "sheet": "", "raw": None, "error": str(e)[:120]})
            continue
        for sheet, raw in sheets.items():
            out.append({"file": name, "sheet": sheet if len(sheets) > 1 else "", "raw": raw})
    return out


def split_by_voucher(df):
    """
    Tally day books keep many voucher types in ONE sheet (Sales, Receipt, Debit Note, Credit Note...).
    Keep only Debit Notes (= claims) and Credit Notes (= money back from brands); skip everything else.
    """
    strict_pay = r"credit\s*note|\bcn\b"
    strict_claim = r"debit\s*note|\bdn\b|claim"
    for col in df.columns:
        v = df[col].dropna().astype(str).str.lower()
        if v.empty or v.nunique() > 15:
            continue
        pay = v.str.contains(strict_pay)
        clm = v.str.contains(strict_claim) & ~pay
        if pay.sum() >= 1 and clm.sum() >= 1 and (pay | clm).mean() >= 0.05:
            low = df[col].astype(str).str.lower()
            is_pay = low.str.contains(strict_pay)
            is_clm = low.str.contains(strict_claim) & ~is_pay
            claims = df[is_clm].drop(columns=[col]).reset_index(drop=True)
            pays = df[is_pay].drop(columns=[col]).reset_index(drop=True)
            g, _, _ = guess_columns(claims, "claims")
            ren = {}
            if g.get("amount_claimed"):
                ren[g["amount_claimed"]] = "Amount Paid"
            if g.get("date_raised"):
                ren[g["date_raised"]] = "Date Paid"
            return [(claims, "claims"), (pays.rename(columns=ren), "payments")], col
    return None, None


def classify(df, label=""):
    """Guess if a table is a claims list, a payments/credit-note list or a stock report."""
    best = {f: max((_score(c, f) for c in df.columns), default=0) for f in SYNONYMS}
    heads = " ".join(_norm(c) for c in df.columns)
    pts = {k: 0.0 for k in KINDS}
    stock_hits = sum(best[f] >= 70 for f in ["sku", "cost_per_case", "cases_bought", "cases_sold",
                                              "unsold_value", "closing_qty"])
    pts["stock"] += stock_hits * 2
    if best["amount_claimed"] >= 60:
        pts["claims"] += 3
    if best["date_raised"] >= 60:
        pts["claims"] += 1
    if best["claim_type"] >= 70:
        pts["claims"] += 2
    if best["amount_paid"] >= 60:
        pts["payments"] += 3
        if best["amount_claimed"] >= 60:          # a register with both: still a claims list
            pts["claims"] += 1
    if re.search(PAY_WORDS, heads):
        pts["payments"] += 1
    for k, rx in NAME_HINTS.items():
        if re.search(rx, label.lower()):
            pts[k] += 2.5
    winner = max(pts, key=pts.get)
    if winner == "claims" and re.search(r"invoice|\binv\b|bill no|sales|purchase bill", heads + " " + label.lower()) \
            and not re.search(CLAIM_WORDS, heads + " " + label.lower()):
        return "ignore"                             # looks like a sales/purchase register, not claims
    if max(pts.values()) == 0:                      # no useful headers: look at the content
        _, missing, _ = guess_columns(df, "claims")
        if not missing or best["brand"] >= 60:      # looks like claims, maybe with a column missing
            return "claims"
        return "ignore"
    return max(pts, key=pts.get)


def inspect(files):
    """Read everything, split day books, classify each table and guess its columns."""
    tables = []
    for item in load_files(files):
        label = item["file"] + (f" › {item['sheet']}" if item["sheet"] else "")
        if item.get("raw") is None:
            tables.append({"label": label, "kind": "ignore", "df": None, "error": item.get("error", "")})
            continue
        df, had_header = prepare(item["raw"])
        if df.shape[0] < 1 or df.shape[1] < 2:
            continue                                # empty sheet
        parts, vcol = split_by_voucher(df)
        pieces = parts if parts else [(df, None)]
        for part, forced in pieces:
            kind = forced or classify(part, label)
            extra = ""
            if forced:
                extra = " · " + ("Debit notes" if forced == "claims" else "Credit notes")
            tables.append({"label": label + extra, "kind": kind, "df": part,
                           "had_header": had_header, "split_on": vcol})
    for t_ in tables:
        refresh_mapping(t_)
    return tables


def refresh_mapping(tbl):
    """(Re)guess columns for a table after its kind is set."""
    if tbl.get("df") is None or tbl["kind"] not in KINDS:
        tbl.update(mapping={}, missing=[], confident=True)
        return tbl
    m, missing, conf = guess_columns(tbl["df"], tbl["kind"])
    tbl.update(mapping=m, missing=missing, confident=conf)
    return tbl


def _concat(frames):
    frames = [f for f in frames if f is not None and not f.empty]
    return pd.concat(frames, ignore_index=True) if frames else None


def build_all(tables, today):
    """Turn checked tables into the final numbers. Works with claims only, stock only, or both."""
    notes = {"rows_read": 0, "rows_skipped": 0, "brands_merged": {}, "stock_skipped": False, "duplicates": 0}
    claim_parts, pay_parts, stock_parts = [], [], []
    for t_ in tables:
        if t_.get("df") is None or t_["kind"] not in KINDS or t_["missing"]:
            continue
        if t_["kind"] == "claims":
            c, n = build_claims(t_["df"], t_["mapping"])
            notes["rows_read"] += n["rows_read"]
            notes["rows_skipped"] += n["rows_skipped"]
            notes["brands_merged"].update(n["brands_merged"])
            claim_parts.append(c)
        elif t_["kind"] == "payments":
            pay_parts.append(build_payments(t_["df"], t_["mapping"]))
        else:
            s = build_stock(t_["df"], t_["mapping"])
            if s is None:
                notes["stock_skipped"] = True
            stock_parts.append(s)

    # several claims sheets: if some have a 'received' column and some don't, use payments for all
    if claim_parts and not all("amount_paid" in c.columns for c in claim_parts):
        claim_parts = [c.drop(columns=["amount_paid", "date_paid"], errors="ignore") for c in claim_parts]
    claims = _concat(claim_parts)
    if claims is not None and len(claim_parts) > 1:
        # the same claim in two files should be counted once
        real_id = ~claims["claim_id"].astype(str).str.startswith("ROW-")
        dup = real_id & claims.duplicated(subset=["claim_id"], keep="first")
        notes["duplicates"] = int(dup.sum())
        claims = claims[~dup].reset_index(drop=True)
        claims["brand"], merged = merge_similar_brands(claims["brand"])
        notes["brands_merged"].update(merged)
    payments = _concat(pay_parts)
    stock = _concat(stock_parts)

    cdf, method = None, "none"
    if claims is not None:
        matched, method = match_payments(claims, payments)
        cdf = analyse(matched, today)
        rep = brand_summary(cdf, stock)
    elif stock is not None:
        rep = stock_only_summary(stock)
    else:
        return None
    return {"cdf": cdf, "rep": rep, "stock": stock, "method": method, "notes": notes,
            "has_claims": cdf is not None, "has_stock": stock is not None}


def stock_only_summary(stock):
    g = stock.groupby("brand").agg(unsold=("unsold_value", "sum"), unsold_cases=("unsold_cases", "sum"))
    if "sell_through" in stock and stock["sell_through"].notna().any():
        g["sell_through"] = stock.groupby("brand")["sell_through"].mean()
    else:
        g["sell_through"] = None
    for col in ["pending", "short", "claimed", "old_amt", "n_old", "n_paid", "n_short", "n_claims"]:
        g[col] = 0
    g["avg_days"] = None
    g["total_stuck"] = g["unsold"]

    def light(st):
        if st is None or pd.isna(st):
            return "yellow"
        return "red" if st < 50 else "yellow" if st < 75 else "green"
    g["light"] = g["sell_through"].apply(light)
    return g.sort_values("total_stuck", ascending=False).reset_index()
