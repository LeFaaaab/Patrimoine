#!/usr/bin/env python3
"""Récupère les derniers cours et écrit prices.json (bibliothèque standard uniquement).

Source : API « chart » de Yahoo Finance (non officielle, gratuite, sans clé).
Usage  : python scripts/fetch_prices.py --out site/prices.json

Pour changer d'ETF : modifie TICKERS ci-dessous, puis la même clé dans PRICE_KEYS de index.html.
Codes à utiliser = symboles Yahoo Finance (Euronext Paris => suffixe « .PA »).
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

# clé utilisée par l'app  ->  symbole Yahoo Finance
TICKERS = {
    "WPEA": "WPEA.PA",     # ETF PEA MSCI World
    "PAEEM": "PAEEM.PA",   # ETF PEA MSCI Emerging Markets
}
# Facultatif (secours pour le BTC si CoinGecko est injoignable depuis l'app)
OPTIONAL_TICKERS = {
    "BTC": "BTC-EUR",
}
REQUIRED_CURRENCY = "EUR"
RETRY_DELAY = 2  # secondes (multiplié par le n° de tentative)
HOSTS = ["query1.finance.yahoo.com", "query2.finance.yahoo.com"]
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/124.0 Safari/537.36",
    "Accept": "application/json,text/plain,*/*",
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
}


def http_get_json(url, timeout=20):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_chart(payload, symbol):
    """Extrait (prix, devise, horodatage ISO UTC) d'une réponse Yahoo « chart ». Lève ValueError si invalide."""
    chart = payload.get("chart") or {}
    if chart.get("error"):
        raise ValueError(f"erreur Yahoo : {chart['error']}")
    result = (chart.get("result") or [None])[0]
    if not result:
        raise ValueError("réponse sans résultat")
    meta = result.get("meta") or {}
    price = meta.get("regularMarketPrice")
    ts = meta.get("regularMarketTime")
    currency = meta.get("currency")
    if not isinstance(price, (int, float)) or isinstance(price, bool) or price <= 0:
        raise ValueError(f"prix invalide : {price!r}")
    if not isinstance(ts, (int, float)) or ts <= 0:
        raise ValueError(f"horodatage invalide : {ts!r}")
    if currency != REQUIRED_CURRENCY:
        raise ValueError(f"devise inattendue : {currency!r} (attendu {REQUIRED_CURRENCY})")
    if ts > time.time() + 3600:
        raise ValueError("horodatage dans le futur")
    as_of = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return round(float(price), 4), currency, as_of


def fetch_symbol(symbol, bases, attempts=3):
    last = None
    for attempt in range(attempts):
        for base in bases:
            url = f"{base}/v8/finance/chart/{symbol}?range=5d&interval=1d"
            try:
                return parse_chart(http_get_json(url), symbol)
            except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError, OSError) as exc:
                last = exc
        time.sleep(RETRY_DELAY * (attempt + 1))
    raise RuntimeError(f"{symbol} : échec après {attempts} tentatives ({last})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="prices.json")
    ap.add_argument("--base-url", action="append",
                    help="URL de base de l'API (tests). Par défaut : hôtes Yahoo Finance.")
    args = ap.parse_args()
    bases = args.base_url or [f"https://{h}" for h in HOSTS]

    prices, errors = {}, []
    for key, symbol in {**TICKERS, **OPTIONAL_TICKERS}.items():
        try:
            price, cur, as_of = fetch_symbol(symbol, bases)
            prices[key] = {"price": price, "currency": cur, "asOf": as_of, "symbol": symbol}
            print(f"OK   {key:6} {price} {cur} ({as_of})")
        except RuntimeError as exc:
            print(f"FAIL {exc}", file=sys.stderr)
            if key in TICKERS:
                errors.append(key)

    if not any(k in prices for k in TICKERS):
        print("Aucun cours d'ETF récupéré : prices.json non écrit.", file=sys.stderr)
        return 1

    payload = {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "Yahoo Finance",
        "prices": prices,
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    if errors:
        print(f"Attention : cours manquants pour {', '.join(errors)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
