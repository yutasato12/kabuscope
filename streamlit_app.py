"""Streamlit front-end for the KabuScope web experience."""
from __future__ import annotations

import io
from typing import Iterable, List

import pandas as pd
import streamlit as st

from stock_analysis import INDICATOR_DEFINITIONS, SymbolAnalysis, analyse, to_dataframe

APP_NAME = "KabuScope"

st.set_page_config(
    page_title=f"{APP_NAME} Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
:root {
    --primary:#1a237e;
    --accent:#3949ab;
    --bg-dark:#0f172a;
    --bg-card:#172554;
    --border:#1d4ed8;
    --text-main:#e2e8f0;
    --text-sub:#94a3b8;
}

.stApp {
    background: radial-gradient(circle at top left, rgba(30, 64, 175, 0.35), transparent),
                radial-gradient(circle at bottom right, rgba(56, 189, 248, 0.35), transparent),
                linear-gradient(150deg, #020617 0%, #0b1120 60%, #111827 100%);
    color: var(--text-main);
}

.hero-card {
    background: rgba(15, 23, 42, 0.75);
    border-radius: 18px;
    padding: 28px 32px;
    border: 1px solid rgba(148, 163, 184, 0.25);
    box-shadow: 0 28px 60px rgba(15, 23, 42, 0.4);
    backdrop-filter: blur(12px);
}

.hero-title {
    font-size: 2.25rem;
    font-weight: 600;
    color: #f8fafc;
    margin-bottom: 0.4rem;
    font-family: 'Poppins', 'Montserrat', 'Segoe UI', sans-serif;
    letter-spacing: 0.08em;
}

.hero-subtitle {
    font-size: 1.1rem;
    color: rgba(191, 219, 254, 0.95);
    max-width: 900px;
}

.section-label {
    font-size: 0.75rem;
    letter-spacing: 0.32em;
    text-transform: uppercase;
    color: var(--text-sub);
    margin-bottom: 0.45rem;
    font-weight: 600;
}

.section-title {
    font-size: 1.35rem;
    font-weight: 600;
    color: #bfdbfe;
    margin-bottom: 0.4rem;
}

.frame-card {
    background: rgba(15, 23, 42, 0.65);
    border-radius: 16px;
    padding: 18px 22px;
    border: 1px solid rgba(148, 163, 184, 0.22);
    box-shadow: inset 0 1px 0 rgba(148, 163, 184, 0.08);
}

.metric-card {
    background: rgba(17, 24, 39, 0.85);
    border-radius: 16px;
    padding: 18px 22px;
    border: 1px solid rgba(59, 130, 246, 0.35);
    box-shadow: 0 24px 40px rgba(29, 78, 216, 0.25);
}

.metric-card h3 {
    margin: 0 0 0.35rem 0;
    color: #dbeafe;
    font-size: 1.05rem;
    font-weight: 600;
}

.metric-name {
    margin: 0 0 0.35rem 0;
    color: rgba(226, 232, 240, 0.9);
    font-size: 0.95rem;
}

.metric-score {
    margin: 0;
    font-size: 1.75rem;
    font-weight: 700;
    color: #60a5fa;
}

.metric-detail {
    margin: 0.35rem 0 0 0;
    color: rgba(191, 219, 254, 0.9);
    font-size: 0.85rem;
}

[data-testid="stTable"] table {
    color: var(--text-main);
}

.stDataFrame {
    background: rgba(15, 23, 42, 0.65) !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    border-radius: 14px !important;
}

.stDownloadButton button,
button[kind="primary"] {
    background: linear-gradient(120deg, #2563eb, #4338ca);
    color: #f8fafc;
    border: 0;
    border-radius: 999px;
    font-weight: 600;
    box-shadow: 0 12px 24px rgba(59, 130, 246, 0.35);
}

.stDownloadButton button:hover,
button[kind="primary"]:hover {
    background: linear-gradient(120deg, #1d4ed8, #3730a3);
    box-shadow: 0 18px 32px rgba(59, 130, 246, 0.45);
}

.st-emotion-cache-1v0mbdj textarea {
    background: rgba(15, 23, 42, 0.35);
    border-radius: 12px;
}

.st-emotion-cache-18ni7ap input {
    background: rgba(15, 23, 42, 0.35);
    border-radius: 12px;
}

.st-emotion-cache-16idsys div[data-baseweb="select"] {
    background: rgba(15, 23, 42, 0.35);
    border-radius: 12px;
}

@media (max-width: 1024px) {
    .hero-card {
        padding: 24px 26px;
    }
    .hero-title {
        font-size: 1.9rem;
    }
    .hero-subtitle {
        font-size: 1.0rem;
    }
}

@media (max-width: 768px) {
    .block-container {
        padding: 1.2rem 1.1rem 2.5rem;
    }
    .hero-card {
        padding: 18px 20px;
        border-radius: 14px;
    }
    .hero-title {
        font-size: 1.6rem;
        letter-spacing: 0.04em;
    }
    .hero-subtitle {
        font-size: 0.95rem;
        line-height: 1.6;
    }
    .section-label {
        font-size: 0.68rem;
        letter-spacing: 0.22em;
    }
    .section-title {
        font-size: 1.15rem;
    }
    .frame-card {
        padding: 16px 18px;
    }
    .metric-card {
        padding: 16px 18px;
        margin-bottom: 0.75rem;
    }
    .metric-card h3 {
        font-size: 1.0rem;
    }
    .metric-score {
        font-size: 1.45rem;
    }
    .metric-detail {
        font-size: 0.8rem;
    }
    textarea,
    select,
    input {
        font-size: 0.95rem !important;
    }
    .stButton button,
    .stDownloadButton button {
        width: 100%;
    }
    div[data-testid="column"] {
        padding-left: 0 !important;
        padding-right: 0 !important;
    }
}

@media (max-width: 480px) {
    .hero-title {
        font-size: 1.45rem;
    }
    .hero-subtitle {
        font-size: 0.9rem;
    }
    .metric-card {
        padding: 14px 16px;
    }
}

</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

if "symbols" not in st.session_state:
    st.session_state["symbols"] = []
if "analysis_df" not in st.session_state:
    st.session_state["analysis_df"] = None
if "analysis_indicators" not in st.session_state:
    st.session_state["analysis_indicators"] = []
if "analysis_results" not in st.session_state:
    st.session_state["analysis_results"] = []

st.markdown(
    f"""
    <div class=\"hero-card\">
        <div class=\"section-label\">{APP_NAME}</div>
        <div class=\"hero-title\">KabuScope</div>
        <div class=\"hero-subtitle\">PER／PBR／ROE／成長率といった指標を正規化し、国内外の銘柄を瞬時にランキング化します。</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("\n")


def _clean_symbols(raw_text: str) -> List[str]:
    tokens = []
    for chunk in raw_text.replace("\n", ",").replace("\t", ",").replace(" ", ",").split(","):
        cleaned = chunk.strip().upper()
        if cleaned:
            tokens.append(cleaned)
    return tokens


def _format_indicator(indicator: str, value: float | None) -> str:
    if value is None or pd.isna(value):
        return "-"
    if indicator in {"売上高成長率", "営業利益率", "ROE", "配当利回り"}:
        return f"{value * 100:.2f}%"
    if indicator in {"PER", "PBR"}:
        return f"{value:.2f}"
    return f"{value:.4f}"


def _prepare_display_frame(df: pd.DataFrame, selected: Iterable[str]) -> tuple[pd.DataFrame, dict]:
    display_df = df.copy()
    column_cfg = {
        "銘柄コード": st.column_config.Column("銘柄コード", width="medium", help="入力したティッカー/証券コード"),
        "銘柄名": st.column_config.Column("銘柄名", width="large", help="yfinanceから取得した銘柄名"),
        "スコア": st.column_config.ProgressColumn(
            "スコア",
            format="%.3f",
            min_value=0.0,
            max_value=1.0,
            help="選択した指標を等重みで正規化した総合スコア",
        ),
    }

    percent_indicators = [
        "ROE",
        "配当利回り",
        "営業利益率",
        "売上高成長率",
    ]

    for indicator in selected:
        if indicator in percent_indicators and indicator in display_df.columns:
            display_df[indicator] = display_df[indicator].apply(
                lambda v: v * 100 if pd.notna(v) else v
            )
            column_cfg[indicator] = st.column_config.NumberColumn(
                indicator,
                format="%.2f",
                help=f"{indicator}をパーセント表記 (前提は小数→パーセント変換)",
            )
        elif indicator in {"PER", "PBR"} and indicator in display_df.columns:
            column_cfg[indicator] = st.column_config.NumberColumn(
                indicator,
                format="%.2f",
                help=f"{indicator} (低いほど優位)",
            )
        elif indicator in display_df.columns:
            column_cfg[indicator] = st.column_config.NumberColumn(indicator, format="%.3f")

    # tidy rounding (keep NaN as-is)
    for column in display_df.columns:
        if pd.api.types.is_numeric_dtype(display_df[column]):
            display_df[column] = display_df[column].round(4)

    return display_df, column_cfg


# --- Sidebar --------------------------------------------------------------
st.sidebar.title("分析オプション")
st.sidebar.caption("指標のウェイトは等分配です。外した指標はスコア計算から除外されます。")

indicator_order = list(INDICATOR_DEFINITIONS.keys())
selected_indicators = st.sidebar.multiselect(
    "スコア計算に利用する指標",
    options=indicator_order,
    default=indicator_order,
)

st.sidebar.divider()
st.sidebar.markdown("**Tips**")
st.sidebar.write("・東証銘柄は自動で `.T` を付与して取得します")
st.sidebar.write("・CSVはヘッダー無しで、1列に証券コードを列挙してください")
st.sidebar.write("・大量に分析する場合はAPI制限に注意してください")


# --- Step 1: Symbol management -------------------------------------------
st.markdown('<div class="section-label">STEP 1</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">対象銘柄を登録</div>', unsafe_allow_html=True)

with st.container():
    col_input, col_csv = st.columns((1.8, 1.2))
    with col_input:
        with st.form("add_symbols_form", clear_on_submit=True):
            manual_input = st.text_input(
                "銘柄コード (カンマ/改行区切り)",
                placeholder="例: 7203, 6758, AAPL",
            )
            submitted = st.form_submit_button("リストに追加", use_container_width=True)
        if submitted and manual_input:
            added = 0
            for sym in _clean_symbols(manual_input):
                if sym not in st.session_state["symbols"]:
                    st.session_state["symbols"].append(sym)
                    added += 1
            if added:
                st.toast(f"{added} 件の銘柄を追加しました", icon="✅")
            else:
                st.warning("新規に追加できる銘柄がありませんでした")

    with col_csv:
        st.write("CSV一括インポート")
        csv_files = st.file_uploader(
            "",
            type=["csv"],
            accept_multiple_files=True,
            label_visibility="collapsed",
        )
        if csv_files:
            total_added = 0
            for file in csv_files:
                try:
                    df = pd.read_csv(file, header=None, names=["symbol"])
                except Exception as exc:  # pragma: no cover - best effort
                    st.error(f"{file.name} の読み込みに失敗しました: {exc}")
                    continue
                import_list = (
                    df["symbol"].dropna().astype(str).str.strip().str.upper().tolist()
                )
                for sym in import_list:
                    if sym and sym not in st.session_state["symbols"]:
                        st.session_state["symbols"].append(sym)
                        total_added += 1
            if total_added:
                st.toast(f"CSVから {total_added} 件を追加しました", icon="📦")

if st.session_state["symbols"]:
    editable_df = st.data_editor(
        pd.DataFrame({"銘柄コード": st.session_state["symbols"]}),
        hide_index=True,
        use_container_width=True,
        num_rows="dynamic",
    )
    st.session_state["symbols"] = (
        editable_df["銘柄コード"].dropna().astype(str).str.strip().str.upper().tolist()
    )
else:
    st.info("サンプルとして `7203` などの銘柄コードを追加してみてください。")

col_clear, col_analyse = st.columns((1, 1))
with col_clear:
    if st.button("リストをクリア", use_container_width=True):
        st.session_state["symbols"] = []
        st.session_state["analysis_df"] = None
        st.session_state["analysis_results"] = []
        st.toast("銘柄リストをクリアしました", icon="🗑️")
with col_analyse:
    analyse_clicked = st.button("分析を実行", type="primary", use_container_width=True)


# --- Step 2: Run analysis -------------------------------------------------
if analyse_clicked:
    if not st.session_state["symbols"]:
        st.error("分析対象の銘柄が未登録です。コードを追加してください。")
    elif not selected_indicators:
        st.error("少なくとも1つの指標を選択してください。")
    else:
        with st.spinner("yfinanceからデータ取得中..."):
            results = analyse(st.session_state["symbols"], selected_indicators)
        if not results:
            st.warning("データ取得に失敗しました。コードが正しいか、API制限をご確認ください。")
        else:
            analysis_df = to_dataframe(results, selected_indicators)
            st.session_state["analysis_df"] = analysis_df
            st.session_state["analysis_results"] = results
            st.session_state["analysis_indicators"] = selected_indicators
            st.success(f"{len(analysis_df)} 件の銘柄を分析しました。")


# --- Results presentation -------------------------------------------------
analysis_df = st.session_state.get("analysis_df")
analysis_results: List[SymbolAnalysis] = st.session_state.get("analysis_results", [])
selected_for_results = st.session_state.get("analysis_indicators", selected_indicators)

if analysis_df is not None and not analysis_df.empty:
    st.markdown("\n")
    st.markdown('<div class="section-label">STEP 2</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">分析結果ダッシュボード</div>', unsafe_allow_html=True)

    top_k = min(3, len(analysis_results))
    if top_k:
        cards = st.columns(top_k)
        for idx in range(top_k):
            item = analysis_results[idx]
            highlights = []
            for indicator in selected_for_results[:2]:
                highlights.append(f"{indicator}: {_format_indicator(indicator, item.indicators.get(indicator))}")
            cards[idx].markdown(
                f"""
                <div class="metric-card">
                    <div class="section-label">RANK {idx + 1}</div>
                    <h3>{item.symbol}</h3>
                    <p class="metric-name">{item.name}</p>
                    <p class="metric-score">{item.score:.3f}</p>
                    <p class="metric-detail">{' / '.join(highlights)}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    display_df, column_cfg = _prepare_display_frame(analysis_df, selected_for_results)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config=column_cfg,
        height=420,
    )

    csv_buffer = io.StringIO()
    analysis_df.to_csv(csv_buffer, index=False, encoding="utf-8-sig")
    st.download_button(
        label="分析結果をCSVでダウンロード",
        data=csv_buffer.getvalue(),
        file_name="kabuscope_analysis.csv",
        mime="text/csv",
    )

    with st.expander("指標の定義と集計ロジック", expanded=False):
        st.markdown(
            """
            - 各指標は `stock_analysis.py` の `analyse` 関数で計算しています。
            - PER・PBRは低いほど高評価、それ以外は高いほど高評価として正規化しています。
            - 正規化後の値を等重みで平均し、0〜1のスコアとして表示しています。
            - 取得元は yfinance の `Ticker.info` / `financials` / `quarterly_financials` です。
            """
        )

else:
    st.info("分析結果が表示されると、ここにダッシュボードが展開されます。")

st.markdown("\n")
st.markdown("**データ取得に関する注意**: yfinanceはスクレイピングベースのAPIであり、短時間に大量アクセスすると制限が掛かる場合があります。適度な間隔でご利用ください。")
