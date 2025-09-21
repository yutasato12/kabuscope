"""Core analysis logic for the KabuScope web app.

This module extracts the finance data acquisition and scoring logic
from the original Tkinter desktop application so that it can be reused
in a web context (e.g. Streamlit).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

import numpy as np
import pandas as pd
import yfinance as yf

# Define the canonical indicator list and whether larger values are better.
INDICATOR_DEFINITIONS: Dict[str, bool] = {
    "PER": False,
    "PBR": False,
    "ROE": True,
    "配当利回り": True,
    "営業利益率": True,
    "売上高成長率": True,
}


@dataclass
class SymbolAnalysis:
    symbol: str
    name: str
    indicators: Dict[str, Optional[float]]
    score: float


def _with_suffix(symbol: str) -> str:
    """Apply market suffixes only when必要な場合 (東証コードなど)."""
    if "." in symbol:
        return symbol
    # 東証コードは4桁(稀に5桁)の数字のみで構成されるケースがほとんど
    if symbol.isdigit():
        return f"{symbol}.T"
    return symbol


def _safe_get(series: pd.Series, position: int = 0) -> Optional[float]:
    try:
        value = series.iloc[position]
    except (IndexError, AttributeError):
        return None
    if isinstance(value, (float, int)):
        return float(value)
    return None


def _company_name(info: Dict[str, object]) -> str:
    for key in ("shortName", "longName", "symbol"):
        name = info.get(key)
        if isinstance(name, str) and name:
            return name
    return "-"


def fetch_indicators(symbol: str, selected: Iterable[str]) -> Optional[Dict[str, Optional[float]]]:
    """Retrieve raw indicator values for a given symbol.

    Returns a dictionary of indicator -> value. Missing indicators are
    represented as None. If the symbol data cannot be fetched, returns None.
    """
    ticker = yf.Ticker(_with_suffix(symbol))

    try:
        info = ticker.info or {}
    except Exception:
        info = {}

    try:
        financials = ticker.financials
        if financials is None:
            financials = pd.DataFrame()
    except Exception:
        financials = pd.DataFrame()

    indicators: Dict[str, Optional[float]] = {}

    if "PER" in selected:
        indicators["PER"] = info.get("trailingPE")
    if "PBR" in selected:
        indicators["PBR"] = info.get("priceToBook")
    if "ROE" in selected:
        indicators["ROE"] = info.get("returnOnEquity")
    if "配当利回り" in selected:
        indicators["配当利回り"] = info.get("dividendYield")

    revenue = None
    operating_income = None
    if not financials.empty:
        if "Total Revenue" in financials.index:
            revenue = _safe_get(financials.loc["Total Revenue"])
        if "Operating Income" in financials.index:
            operating_income = _safe_get(financials.loc["Operating Income"])

    if "営業利益率" in selected:
        if revenue is not None and operating_income is not None and revenue != 0:
            indicators["営業利益率"] = operating_income / revenue
        else:
            indicators["営業利益率"] = None

    if "売上高成長率" in selected:
        growth = None
        if (
            revenue is not None
            and "Total Revenue" in financials.index
            and financials.shape[1] > 1
        ):
            previous_revenue = _safe_get(financials.loc["Total Revenue"], 1)
            if previous_revenue not in (None, 0):
                growth = (revenue - previous_revenue) / previous_revenue
        indicators["売上高成長率"] = growth



    indicators["__name__"] = _company_name(info)
    return indicators


def analyse(symbols: Iterable[str], selected_indicators: Optional[Iterable[str]] = None) -> List[SymbolAnalysis]:
    """Fetch data for the given symbols and calculate normalized scores."""
    selected = list(selected_indicators) if selected_indicators else list(INDICATOR_DEFINITIONS.keys())
    selected = [ind for ind in selected if ind in INDICATOR_DEFINITIONS]
    if not selected:
        raise ValueError("No valid indicators selected")

    results: List[SymbolAnalysis] = []
    raw_data: List[Dict[str, Optional[float]]] = []

    for symbol in dict.fromkeys(symbols):  # Preserve order, de-duplicate.
        indicators = fetch_indicators(symbol, selected)
        if not indicators:
            continue
        name = indicators.pop("__name__", "-")
        raw_data.append({"symbol": symbol, "name": name, **indicators})

    if not raw_data:
        return []

    weights = {indicator: 1 / len(selected) for indicator in selected}

    # Normalize values and compute scores.
    for indicator in selected:
        values = np.array(
            [entry.get(indicator) if entry.get(indicator) is not None else np.nan for entry in raw_data],
            dtype=np.float64,
        )
        higher_is_better = INDICATOR_DEFINITIONS[indicator]

        max_val = np.nanmax(values)
        min_val = np.nanmin(values)
        if np.isnan(max_val) or np.isnan(min_val) or max_val == min_val:
            normalized = np.zeros_like(values)
        else:
            if higher_is_better:
                normalized = (values - min_val) / (max_val - min_val)
            else:
                normalized = 1 - (values - min_val) / (max_val - min_val)

        for idx, value in enumerate(normalized):
            if np.isnan(value):
                value = 0.0
            raw_data[idx].setdefault("normalized", {})[indicator] = float(value)

    for entry in raw_data:
        normalized = entry.get("normalized", {})
        score = sum(normalized.get(indicator, 0.0) * weights[indicator] for indicator in selected)
        indicators = {indicator: entry.get(indicator) for indicator in selected}
        results.append(
            SymbolAnalysis(
                symbol=entry["symbol"],
                name=entry["name"],
                indicators=indicators,
                score=float(score),
            )
        )

    results.sort(key=lambda row: row.score, reverse=True)
    return results


def to_dataframe(
    results: Iterable[SymbolAnalysis],
    indicator_order: Optional[Iterable[str]] = None,
) -> pd.DataFrame:
    order = list(indicator_order) if indicator_order else []
    rows = []
    for item in results:
        row = {
            "銘柄コード": item.symbol,
            "銘柄名": item.name,
            "スコア": item.score,
        }
        if order:
            for indicator in order:
                row[indicator] = item.indicators.get(indicator)
        else:
            for indicator, value in item.indicators.items():
                row[indicator] = value
        rows.append(row)

    df = pd.DataFrame(rows)
    if order:
        columns = ["銘柄コード", "銘柄名", "スコア", *order]
        df = df.reindex(columns=columns)
    return df


__all__ = ["INDICATOR_DEFINITIONS", "SymbolAnalysis", "analyse", "to_dataframe"]
