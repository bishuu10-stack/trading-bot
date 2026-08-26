"""
Aplikasi Auto Trading Analyser — RSI + MACD
Fitur lengkap:
- RSI(14) OB/OS 50/50 + MACD(12,26,9)
- Stop Loss, Take Profit, Trailing Stop
- Position Sizing, Multi-Timeframe, Volume, Harmonic
- Cache loading data (performa)
- Notifikasi Telegram + Email
- Kerangka Binance / Bybit

⚠️ DISCLAIMER: Simulasi saja. Trading real money berisiko tinggi.
"""

import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import requests
import io
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import warnings
warnings.filterwarnings("ignore")

st.set_page_config(
    page_title="Auto Trading RSI + MACD",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="auto",  # auto: collapsed di layar sempit (HP)
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "Auto Trading Analyser — jalan di PC & HP via browser"
    }
)

# CSS responsif penuh: desktop + tablet + handphone
st.markdown("""
<style>
/* ========== BASE (semua perangkat) ========== */
html, body, [class*="css"] {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  -webkit-text-size-adjust: 100%;
  touch-action: manipulation;
}
.block-container {
  padding-top: 1rem !important;
  padding-bottom: 3rem !important;
  padding-left: 1.5rem !important;
  padding-right: 1.5rem !important;
  max-width: 100% !important;
}
/* Metric cards */
div[data-testid="stMetricValue"] { font-size: 1.15rem !important; font-weight: 600; }
div[data-testid="stMetricLabel"] { font-size: 0.85rem !important; }
div[data-testid="stMetricDelta"] { font-size: 0.8rem !important; }
/* Chart & tabel scroll aman di mobile */
.js-plotly-plot, .plotly, .plot-container {
  max-width: 100% !important;
  width: 100% !important;
}
[data-testid="stDataFrame"],
[data-testid="stDataFrameResizable"] {
  overflow-x: auto !important;
  -webkit-overflow-scrolling: touch;
}
/* Tombol */
.stButton > button {
  border-radius: 8px !important;
  min-height: 2.6rem;
}
/* Expander & tabs */
.streamlit-expanderHeader { font-size: 1rem !important; }
.stTabs [data-baseweb="tab-list"] {
  gap: 0.25rem;
  flex-wrap: wrap;
}
.stTabs [data-baseweb="tab"] {
  border-radius: 8px 8px 0 0;
  padding: 0.5rem 0.85rem;
}

/* ========== TABLET (≤ 992px) ========== */
@media (max-width: 992px) {
  .block-container {
    padding-left: 1rem !important;
    padding-right: 1rem !important;
  }
  div[data-testid="stMetricValue"] { font-size: 1.05rem !important; }
  h1 { font-size: 1.5rem !important; }
  h2 { font-size: 1.25rem !important; }
  h3 { font-size: 1.1rem !important; }
}

/* ========== HANDPHONE (≤ 768px) ========== */
@media (max-width: 768px) {
  .block-container {
    padding-top: 0.5rem !important;
    padding-left: 0.55rem !important;
    padding-right: 0.55rem !important;
  }
  /* Header lebih ringkas */
  h1 { font-size: 1.25rem !important; line-height: 1.3 !important; }
  h2, h3 { font-size: 1.05rem !important; }
  .stCaption, small { font-size: 0.75rem !important; }

  /* Metric: lebih kecil, tetap terbaca */
  div[data-testid="stMetricValue"] { font-size: 0.92rem !important; }
  div[data-testid="stMetricLabel"] { font-size: 0.7rem !important; }
  div[data-testid="column"] { padding: 0 0.2rem !important; }

  /* Sidebar toggle selalu terlihat */
  [data-testid="collapsedControl"] {
    z-index: 1000 !important;
    background: rgba(30,30,30,0.9) !important;
    border-radius: 0 8px 8px 0 !important;
  }

  /* Tombol full-width di HP */
  .stButton > button,
  button[kind="primary"],
  button[kind="secondary"],
  div[data-testid="stDownloadButton"] button {
    width: 100% !important;
    min-height: 2.8rem !important;
    font-size: 0.95rem !important;
  }

  /* Tabs scroll horizontal jika banyak */
  .stTabs [data-baseweb="tab-list"] {
    overflow-x: auto !important;
    flex-wrap: nowrap !important;
    -webkit-overflow-scrolling: touch;
  }
  .stTabs [data-baseweb="tab"] {
    font-size: 0.78rem !important;
    padding: 0.45rem 0.6rem !important;
    white-space: nowrap;
  }

  /* Input & select nyaman disentuh */
  .stTextInput input, .stNumberInput input, .stSelectbox div,
  .stSlider, .stCheckbox {
    font-size: 16px !important; /* cegah zoom iOS saat focus */
  }

  /* Plotly: tinggi tidak berlebihan di HP (override via container) */
  .js-plotly-plot .plotly .main-svg { width: 100% !important; }

  /* Dataframe font lebih kecil */
  [data-testid="stDataFrame"] table { font-size: 0.75rem !important; }

  /* Kurangi padding sidebar di mobile */
  section[data-testid="stSidebar"] .block-container {
    padding: 0.75rem 0.6rem !important;
  }
  section[data-testid="stSidebar"] h1,
  section[data-testid="stSidebar"] h2,
  section[data-testid="stSidebar"] h3 {
    font-size: 1rem !important;
  }
}

/* ========== HP KECIL (≤ 480px) ========== */
@media (max-width: 480px) {
  .block-container {
    padding-left: 0.4rem !important;
    padding-right: 0.4rem !important;
  }
  h1 { font-size: 1.1rem !important; }
  div[data-testid="stMetricValue"] { font-size: 0.8rem !important; }
  div[data-testid="stMetricLabel"] { font-size: 0.65rem !important; }
  .stTabs [data-baseweb="tab"] {
    font-size: 0.7rem !important;
    padding: 0.35rem 0.45rem !important;
  }
  /* Sembunyikan delta panjang di metric kecil */
  div[data-testid="stMetricDelta"] { font-size: 0.65rem !important; }
}

/* ========== LANDSCAPE HP ========== */
@media (max-width: 900px) and (orientation: landscape) {
  .block-container { padding-top: 0.35rem !important; }
  h1 { font-size: 1.15rem !important; }
}

/* ========== DARK: kontras sidebar & kartu ========== */
[data-testid="stSidebar"] {
  border-right: 1px solid rgba(255,255,255,0.08);
}
div[data-testid="stVerticalBlockBorderWrapper"] {
  border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# ==================== DATA LOADING (CACHE) ====================
@st.cache_data(ttl=300, show_spinner=False)
def load_ohlcv(symbol: str, period: str, interval: str) -> pd.DataFrame:
    """
    Ambil OHLCV dengan cache 5 menit (TTL=300s).
    Mengurangi request berulang ke Yahoo Finance → loading lebih cepat.
    """
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, interval=interval, auto_adjust=True)
    if df is None or df.empty:
        return pd.DataFrame()
    cols = [c for c in ["Open", "High", "Low", "Close", "Volume"] if c in df.columns]
    df = df[cols].dropna()
    # Pastikan Volume ada
    if "Volume" not in df.columns:
        df["Volume"] = 0.0
    return df


@st.cache_data(ttl=300, show_spinner=False)
def load_ohlcv_htf(symbol: str, period: str, interval: str) -> pd.DataFrame:
    """Cache terpisah untuk higher timeframe (multi-TF)."""
    return load_ohlcv(symbol, period, interval)


def clear_data_cache():
    load_ohlcv.clear()
    load_ohlcv_htf.clear()


# ==================== INDIKATOR ====================
def hitung_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def hitung_macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


# ==================== HARMONIC PATTERNS ====================
# Rasio Fibonacci ideal untuk pola XABCD klasik (toleransi diterapkan saat matching)
HARMONIC_RULES = {
    # name: (AB/XA, BC/AB, CD/BC or AD/XA depending on pattern)
    # Format: AB_XA range, BC_AB range, CD_XA or AD_XA range, direction bullish potential at D
    "Gartley": {
        "ab_xa": (0.618, 0.618),
        "bc_ab": (0.382, 0.886),
        "ad_xa": (0.786, 0.786),
        "cd_bc": (1.27, 1.618),
    },
    "Bat": {
        "ab_xa": (0.382, 0.50),
        "bc_ab": (0.382, 0.886),
        "ad_xa": (0.886, 0.886),
        "cd_bc": (1.618, 2.618),
    },
    "Butterfly": {
        "ab_xa": (0.786, 0.786),
        "bc_ab": (0.382, 0.886),
        "ad_xa": (1.27, 1.618),
        "cd_bc": (1.618, 2.618),
    },
    "Crab": {
        "ab_xa": (0.382, 0.618),
        "bc_ab": (0.382, 0.886),
        "ad_xa": (1.618, 1.618),
        "cd_bc": (2.24, 3.618),
    },
}


def find_swing_points(high: pd.Series, low: pd.Series, order: int = 5):
    """Deteksi swing high/low sederhana dengan window order*2+1."""
    swings = []  # list of (idx, price, type) type: 'H' or 'L'
    h = high.values
    l = low.values
    idx = high.index
    n = len(h)
    for i in range(order, n - order):
        window_h = h[i - order: i + order + 1]
        window_l = l[i - order: i + order + 1]
        if h[i] == np.max(window_h) and h[i] > h[i - 1] and h[i] > h[i + 1]:
            swings.append((idx[i], float(h[i]), "H"))
        if l[i] == np.min(window_l) and l[i] < l[i - 1] and l[i] < l[i + 1]:
            swings.append((idx[i], float(l[i]), "L"))
    # sort by time
    swings.sort(key=lambda x: x[0])
    # remove consecutive same type (keep extreme)
    cleaned = []
    for s in swings:
        if not cleaned:
            cleaned.append(s)
            continue
        if cleaned[-1][2] == s[2]:
            if s[2] == "H" and s[1] >= cleaned[-1][1]:
                cleaned[-1] = s
            elif s[2] == "L" and s[1] <= cleaned[-1][1]:
                cleaned[-1] = s
        else:
            cleaned.append(s)
    return cleaned


def _ratio_ok(val: float, lo: float, hi: float, tol: float = 0.08) -> bool:
    """Cek rasio dalam range dengan toleransi relatif."""
    return (lo * (1 - tol) - 1e-9) <= val <= (hi * (1 + tol) + 1e-9)


def detect_harmonic_patterns(df: pd.DataFrame, order: int = 5, tol: float = 0.10):
    """
    Deteksi pola harmonic XABCD (Gartley, Bat, Butterfly, Crab).
    Bullish pattern: X(low) A(high) B(low) C(high) D(low) → potensi BUY di D
    Bearish pattern: X(high) A(low) B(high) C(low) D(high) → potensi SELL di D
    """
    swings = find_swing_points(df["High"], df["Low"], order=order)
    patterns = []
    if len(swings) < 5:
        return patterns

    for i in range(len(swings) - 4):
        pts = swings[i: i + 5]
        types = [p[2] for p in pts]
        # Bullish: L H L H L
        if types == ["L", "H", "L", "H", "L"]:
            direction = "bullish"
        # Bearish: H L H L H
        elif types == ["H", "L", "H", "L", "H"]:
            direction = "bearish"
        else:
            continue

        X, A, B, C, D = pts
        XA = abs(A[1] - X[1])
        AB = abs(B[1] - A[1])
        BC = abs(C[1] - B[1])
        CD = abs(D[1] - C[1])
        AD = abs(D[1] - A[1])
        if XA < 1e-12 or AB < 1e-12 or BC < 1e-12:
            continue

        ab_xa = AB / XA
        bc_ab = BC / AB
        ad_xa = AD / XA
        cd_bc = CD / BC if BC > 1e-12 else 0.0

        for name, rule in HARMONIC_RULES.items():
            if not _ratio_ok(ab_xa, rule["ab_xa"][0], rule["ab_xa"][1], tol):
                continue
            if not _ratio_ok(bc_ab, rule["bc_ab"][0], rule["bc_ab"][1], tol):
                continue
            if not _ratio_ok(ad_xa, rule["ad_xa"][0], rule["ad_xa"][1], tol):
                continue
            # CD/BC lebih longgar
            if not _ratio_ok(cd_bc, rule["cd_bc"][0], rule["cd_bc"][1], tol + 0.05):
                continue

            # skor seberapa dekat ke ideal (tengah range)
            def mid(r):
                return (r[0] + r[1]) / 2
            err = (
                abs(ab_xa - mid(rule["ab_xa"])) +
                abs(bc_ab - mid(rule["bc_ab"])) +
                abs(ad_xa - mid(rule["ad_xa"]))
            )
            score = max(0.0, 1.0 - err)

            patterns.append({
                "name": name,
                "direction": direction,
                "X": X, "A": A, "B": B, "C": C, "D": D,
                "ab_xa": round(ab_xa, 3),
                "bc_ab": round(bc_ab, 3),
                "ad_xa": round(ad_xa, 3),
                "cd_bc": round(cd_bc, 3),
                "score": round(score, 3),
                "signal": "BUY" if direction == "bullish" else "SELL",
                "price_at_D": D[1],
                "time_D": D[0],
            })

    # unique by D time + name (keep best score)
    best = {}
    for p in patterns:
        key = (str(p["time_D"]), p["name"], p["direction"])
        if key not in best or p["score"] > best[key]["score"]:
            best[key] = p
    return sorted(best.values(), key=lambda x: x["time_D"])


def generate_signals(df: pd.DataFrame, rsi_ob: float = 50, rsi_os: float = 50,
                     mtf_bull: bool = True, use_mtf: bool = False,
                     use_volume: bool = False, vol_ma_period: int = 20,
                     vol_mult: float = 1.0, vol_mode: str = "both",
                     require_harmonic: bool = False,
                     harmonic_buy_mask=None, harmonic_sell_mask=None):
    """
    Sinyal RSI+MACD + filter kualitas opsional:
    - volume, multi-timeframe, harmonic di zona D
    """
    df = df.copy()
    df['rsi_bull'] = df['RSI'] > rsi_ob
    df['rsi_bear'] = df['RSI'] < rsi_os
    df['macd_bull'] = df['MACD'] > df['Signal']
    df['macd_bear'] = df['MACD'] < df['Signal']
    df['rsi_cross_up'] = (df['RSI'] > rsi_ob) & (df['RSI'].shift(1) <= rsi_ob)
    df['rsi_cross_down'] = (df['RSI'] < rsi_os) & (df['RSI'].shift(1) >= rsi_os)
    df['macd_cross_up'] = (df['MACD'] > df['Signal']) & (df['MACD'].shift(1) <= df['Signal'].shift(1))
    df['macd_cross_down'] = (df['MACD'] < df['Signal']) & (df['MACD'].shift(1) >= df['Signal'].shift(1))

    if 'Volume' in df.columns:
        df['Vol_MA'] = df['Volume'].rolling(vol_ma_period, min_periods=max(3, vol_ma_period // 2)).mean()
        df['Vol_Ratio'] = df['Volume'] / df['Vol_MA'].replace(0, np.nan)
        df['vol_ok'] = df['Volume'] >= (df['Vol_MA'] * vol_mult)
    else:
        df['Vol_MA'] = np.nan
        df['Vol_Ratio'] = np.nan
        df['vol_ok'] = True

    df['Signal_Type'] = 'HOLD'
    df['Signal_Raw'] = 'HOLD'
    df['Quality_Score'] = 0  # 0-3: RSI/MACD base + vol + mtf/harm extras tracked loosely

    buy_cond = (
        df['rsi_bull'] & df['macd_bull'] &
        (df['rsi_cross_up'] | df['macd_cross_up'] |
         (df['rsi_cross_up'].rolling(3).sum() > 0) |
         (df['macd_cross_up'].rolling(3).sum() > 0))
    )
    sell_cond = (
        df['rsi_bear'] & df['macd_bear'] &
        (df['rsi_cross_down'] | df['macd_cross_down'] |
         (df['rsi_cross_down'].rolling(3).sum() > 0) |
         (df['macd_cross_down'].rolling(3).sum() > 0))
    )
    if use_mtf:
        buy_cond = buy_cond & mtf_bull

    # Harmonic filter: only allow near pattern D
    if require_harmonic:
        if harmonic_buy_mask is not None and len(harmonic_buy_mask) == len(df):
            buy_cond = buy_cond & harmonic_buy_mask.reindex(df.index, fill_value=False)
        else:
            buy_cond = buy_cond & False
        if harmonic_sell_mask is not None and len(harmonic_sell_mask) == len(df):
            sell_cond = sell_cond & harmonic_sell_mask.reindex(df.index, fill_value=False)
        else:
            sell_cond = sell_cond & False

    df.loc[buy_cond, 'Signal_Raw'] = 'BUY'
    df.loc[sell_cond, 'Signal_Raw'] = 'SELL'

    if use_volume:
        buy_final = buy_cond & df['vol_ok'] if vol_mode in ('both', 'buy', 'spike') else buy_cond
        sell_final = sell_cond & df['vol_ok'] if vol_mode in ('both', 'sell', 'spike') else sell_cond
        df.loc[buy_final, 'Signal_Type'] = 'BUY'
        df.loc[sell_final, 'Signal_Type'] = 'SELL'
        df['Vol_Rejected'] = (
            ((df['Signal_Raw'] == 'BUY') & (df['Signal_Type'] != 'BUY')) |
            ((df['Signal_Raw'] == 'SELL') & (df['Signal_Type'] != 'SELL'))
        )
    else:
        df.loc[buy_cond, 'Signal_Type'] = 'BUY'
        df.loc[sell_cond, 'Signal_Type'] = 'SELL'
        df['Vol_Rejected'] = False

    # Quality score: base signal + volume + (mtf applied on buy) + harmonic req
    df.loc[df['Signal_Type'].isin(['BUY', 'SELL']), 'Quality_Score'] = 1
    if use_volume:
        df.loc[df['Signal_Type'].isin(['BUY', 'SELL']) & df['vol_ok'], 'Quality_Score'] += 1
    if use_mtf:
        df.loc[df['Signal_Type'] == 'BUY', 'Quality_Score'] += 1
    if require_harmonic:
        df.loc[df['Signal_Type'].isin(['BUY', 'SELL']), 'Quality_Score'] += 1

    return df


def build_harmonic_masks(df: pd.DataFrame, patterns: list, window: int = 3):
    """Mask True di sekitar titik D harmonic (window bar) untuk BUY/SELL."""
    buy_mask = pd.Series(False, index=df.index)
    sell_mask = pd.Series(False, index=df.index)
    idx_list = list(df.index)
    for p in patterns:
        t = p.get("time_D")
        if t is None or t not in df.index:
            # nearest index
            try:
                pos = df.index.get_indexer([t], method="nearest")[0]
                if pos < 0:
                    continue
                t = df.index[pos]
            except Exception:
                continue
        try:
            i = idx_list.index(t)
        except ValueError:
            continue
        lo = max(0, i - window)
        hi = min(len(idx_list), i + window + 1)
        if p.get("signal") == "BUY":
            buy_mask.iloc[lo:hi] = True
        elif p.get("signal") == "SELL":
            sell_mask.iloc[lo:hi] = True
    return buy_mask, sell_mask


def backtest(df: pd.DataFrame, initial_capital: float = 10_000_000,
             fee: float = 0.001,
             stop_loss_pct: float = 0.0,
             take_profit_pct: float = 0.0,
             trailing_stop_pct: float = 0.0,
             position_size_pct: float = 1.0,
             sizing_mode: str = "percent"):
    """
    Backtest long-only dengan:
    - Stop Loss, Take Profit, Trailing Stop
    - Position sizing: 'percent' = % modal per trade, 'full' = 100%
    """
    capital = float(initial_capital)
    position = 0.0
    entry_price = 0.0
    entry_time = None
    highest_since_entry = 0.0  # untuk trailing stop
    raw_events = []
    trade_pairs = []
    equity = []

    for i, row in df.iterrows():
        price = float(row['Close'])
        signal = row['Signal_Type']
        exit_reason = None

        # Update trailing high
        if position > 0:
            highest_since_entry = max(highest_since_entry, price)

            # Stop Loss
            if stop_loss_pct > 0:
                if (entry_price - price) / entry_price >= stop_loss_pct:
                    exit_reason = 'STOP LOSS'

            # Take Profit
            if exit_reason is None and take_profit_pct > 0:
                if (price - entry_price) / entry_price >= take_profit_pct:
                    exit_reason = 'TAKE PROFIT'

            # Trailing Stop (dari highest since entry)
            if exit_reason is None and trailing_stop_pct > 0 and highest_since_entry > 0:
                if (highest_since_entry - price) / highest_since_entry >= trailing_stop_pct:
                    exit_reason = 'TRAILING STOP'

        # BUY
        if signal == 'BUY' and position == 0:
            # Position sizing
            if sizing_mode == "percent":
                trade_capital = capital * position_size_pct
            else:
                trade_capital = capital  # full
            trade_capital = min(trade_capital, capital)
            if trade_capital <= 0:
                current_equity = capital
                equity.append({'waktu': i, 'equity': current_equity})
                continue

            position = (trade_capital * (1 - fee)) / price
            entry_price = price
            entry_time = i
            highest_since_entry = price
            capital -= trade_capital  # sisa modal idle
            # modal yang dipakai setelah fee sudah di position*price ≈ trade_capital*(1-fee)
            raw_events.append({
                'waktu': i, 'tipe': 'BUY', 'harga': price,
                'unit': position, 'modal': position * price
            })

        # EXIT (signal SELL atau SL/TP/Trailing)
        elif position > 0 and (signal == 'SELL' or exit_reason is not None):
            if exit_reason is None:
                exit_reason = 'SELL'
            exit_value = position * price * (1 - fee)
            cost_basis = position * entry_price  # sebelum fee entry (approx)
            # net pnl: exit_value - yang diinvestasikan
            invested = position * entry_price / (1 - fee) if fee < 1 else position * entry_price
            # lebih akurat: invested ≈ trade_capital
            invested = position * entry_price + (position * entry_price * fee / max(1 - fee, 1e-9))
            # sederhanakan:
            entry_cost = position * entry_price / (1 - fee) if (1 - fee) > 0 else position * entry_price
            pnl = exit_value - entry_cost
            gross_pnl = (price - entry_price) * position
            fee_cost = entry_cost - (position * entry_price) + (position * price * fee)
            pnl_pct = (price / entry_price - 1) * 100
            try:
                duration = (i - entry_time).total_seconds() / 86400
            except Exception:
                duration = np.nan

            trade_pairs.append({
                'entry_time': entry_time,
                'exit_time': i,
                'entry_price': entry_price,
                'exit_price': price,
                'unit': position,
                'duration_days': round(duration, 2) if not np.isnan(duration) else None,
                'gross_pnl': gross_pnl,
                'fee_cost': fee_cost,
                'net_pnl': pnl,
                'pnl_pct': pnl_pct,
                'result': 'WIN' if pnl > 0 else ('LOSS' if pnl < 0 else 'BREAKEVEN'),
                'exit_type': exit_reason,
                'highest_price': highest_since_entry,
            })
            capital += exit_value
            raw_events.append({
                'waktu': i, 'tipe': exit_reason, 'harga': price,
                'unit': position, 'modal': exit_value, 'pnl': pnl, 'pnl_pct': pnl_pct
            })
            position = 0.0
            entry_price = 0.0
            entry_time = None
            highest_since_entry = 0.0

        current_equity = capital + (position * price if position > 0 else 0)
        equity.append({'waktu': i, 'equity': current_equity})

    # Force close
    if position > 0:
        last_price = float(df['Close'].iloc[-1])
        exit_value = position * last_price * (1 - fee)
        entry_cost = position * entry_price / (1 - fee) if (1 - fee) > 0 else position * entry_price
        pnl = exit_value - entry_cost
        gross_pnl = (last_price - entry_price) * position
        fee_cost = entry_cost - (position * entry_price) + (position * last_price * fee)
        pnl_pct = (last_price / entry_price - 1) * 100
        try:
            duration = (df.index[-1] - entry_time).total_seconds() / 86400
        except Exception:
            duration = np.nan
        trade_pairs.append({
            'entry_time': entry_time, 'exit_time': df.index[-1],
            'entry_price': entry_price, 'exit_price': last_price,
            'unit': position,
            'duration_days': round(duration, 2) if not np.isnan(duration) else None,
            'gross_pnl': gross_pnl, 'fee_cost': fee_cost, 'net_pnl': pnl,
            'pnl_pct': pnl_pct,
            'result': 'WIN' if pnl > 0 else ('LOSS' if pnl < 0 else 'BREAKEVEN'),
            'exit_type': 'FORCE CLOSE',
            'highest_price': highest_since_entry,
        })
        capital += exit_value
        raw_events.append({
            'waktu': df.index[-1], 'tipe': 'FORCE CLOSE',
            'harga': last_price, 'unit': position, 'modal': exit_value,
            'pnl': pnl, 'pnl_pct': pnl_pct
        })

    equity_df = pd.DataFrame(equity).set_index('waktu')
    final_equity = float(equity_df['equity'].iloc[-1]) if len(equity_df) > 0 else initial_capital
    n_trades = len(trade_pairs)

    # Monthly returns
    monthly = pd.DataFrame()
    if len(equity_df) > 0:
        eq_m = equity_df['equity'].resample('ME').last()
        # isi awal bulan dengan capital awal jika perlu
        monthly_ret = eq_m.pct_change().dropna() * 100
        # hitung return bulan pertama dari initial
        if len(eq_m) >= 1:
            first_ret = (eq_m.iloc[0] / initial_capital - 1) * 100
            monthly_ret = pd.concat([
                pd.Series([first_ret], index=[eq_m.index[0]]),
                monthly_ret
            ])
            monthly_ret = monthly_ret[~monthly_ret.index.duplicated(keep='last')]
        monthly = pd.DataFrame({
            'Month': monthly_ret.index.strftime('%Y-%m'),
            'Return %': monthly_ret.values.round(2),
            'Equity End': eq_m.reindex(monthly_ret.index).values.round(0)
        })

    # --- Drawdown detail & risk metrics (selalu hitung dari equity) ---
    eq = equity_df['equity'] if len(equity_df) > 0 else pd.Series([initial_capital])
    peak = eq.cummax()
    dd_pct = (eq - peak) / peak * 100
    dd_abs = eq - peak
    max_dd_pct = float(dd_pct.min()) if len(dd_pct) > 0 else 0.0
    max_dd_abs = float(dd_abs.min()) if len(dd_abs) > 0 else 0.0

    # Durasi max drawdown (dari peak sampai trough, dan recovery)
    dd_start = dd_end = dd_recovery = None
    max_dd_duration_bars = 0
    recovery_bars = None
    if len(dd_pct) > 1:
        trough_idx = dd_pct.idxmin()
        # peak sebelum trough
        before = peak.loc[:trough_idx]
        # cari titik peak terakhir sebelum trough di mana equity == peak
        peak_mask = (eq.loc[:trough_idx] >= before.max() * 0.9999) | (eq.loc[:trough_idx] == before)
        try:
            peak_idx = eq.loc[:trough_idx][eq.loc[:trough_idx] == peak.loc[:trough_idx]].index[-1]
        except Exception:
            peak_idx = eq.index[0]
        dd_start = peak_idx
        dd_end = trough_idx
        try:
            max_dd_duration_bars = list(eq.index).index(trough_idx) - list(eq.index).index(peak_idx)
        except Exception:
            max_dd_duration_bars = 0
        # recovery: kapan equity kembali ke peak value setelah trough
        peak_val = float(peak.loc[trough_idx])
        after = eq.loc[trough_idx:]
        recovered = after[after >= peak_val]
        if len(recovered) > 0:
            dd_recovery = recovered.index[0]
            try:
                recovery_bars = list(eq.index).index(dd_recovery) - list(eq.index).index(trough_idx)
            except Exception:
                recovery_bars = None
        else:
            recovery_bars = None  # belum recover

    # Avg / median drawdown
    underwater = dd_pct[dd_pct < 0]
    avg_dd_pct = float(underwater.mean()) if len(underwater) > 0 else 0.0
    time_underwater_pct = (len(underwater) / len(dd_pct) * 100) if len(dd_pct) > 0 else 0.0

    # Sharpe, Sortino, Calmar
    eq_ret = eq.pct_change().dropna()
    if len(eq_ret) > 1 and eq_ret.std() > 0:
        sharpe = float((eq_ret.mean() / eq_ret.std()) * np.sqrt(252))
        downside = eq_ret[eq_ret < 0]
        downside_std = float(downside.std()) if len(downside) > 1 else 0.0
        sortino = float((eq_ret.mean() / downside_std) * np.sqrt(252)) if downside_std > 0 else 0.0
    else:
        sharpe = 0.0
        sortino = 0.0
    total_ret_frac = (final_equity / initial_capital) - 1
    # Calmar = annualized return / |max DD|
    # rough annualize from total return over period length
    n_bars = max(len(eq), 1)
    # assume daily-ish; if user uses 1h etc. still rough
    years = max(n_bars / 252.0, 1e-6)
    ann_return = (1 + total_ret_frac) ** (1 / years) - 1 if total_ret_frac > -1 else -1.0
    calmar = float(ann_return / abs(max_dd_pct / 100)) if max_dd_pct != 0 else 0.0

    if n_trades == 0:
        metrics = {
            'num_trades': 0, 'n_win': 0, 'n_loss': 0, 'win_rate': 0.0,
            'profit_factor': 0.0, 'avg_win': 0.0, 'avg_loss': 0.0,
            'avg_pnl_pct': 0.0, 'best_trade_pct': 0.0, 'worst_trade_pct': 0.0,
            'avg_duration': 0.0, 'max_drawdown_pct': max_dd_pct, 'max_drawdown_abs': max_dd_abs,
            'avg_drawdown_pct': avg_dd_pct, 'time_underwater_pct': time_underwater_pct,
            'max_dd_duration_bars': max_dd_duration_bars, 'recovery_bars': recovery_bars,
            'dd_start': str(dd_start) if dd_start is not None else None,
            'dd_end': str(dd_end) if dd_end is not None else None,
            'dd_recovery': str(dd_recovery) if dd_recovery is not None else None,
            'total_gross_pnl': 0.0, 'total_fee': 0.0, 'total_net_pnl': 0.0,
            'expectancy': 0.0, 'sharpe': sharpe, 'sortino': sortino, 'calmar': calmar,
            'ann_return': ann_return * 100, 'max_win_streak': 0,
            'max_loss_streak': 0, 'buy_hold_return': 0.0,
            'sl_exits': 0, 'tp_exits': 0, 'trail_exits': 0
        }
    else:
        wins = [t for t in trade_pairs if t['net_pnl'] > 0]
        losses = [t for t in trade_pairs if t['net_pnl'] < 0]
        n_win, n_loss = len(wins), len(losses)
        win_rate = (n_win / n_trades) * 100
        gross_profit = sum(t['net_pnl'] for t in wins) if wins else 0.0
        gross_loss = abs(sum(t['net_pnl'] for t in losses)) if losses else 0.0
        profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else (999.0 if gross_profit > 0 else 0.0)
        avg_win = float(np.mean([t['net_pnl'] for t in wins])) if wins else 0.0
        avg_loss = float(np.mean([t['net_pnl'] for t in losses])) if losses else 0.0
        avg_pnl_pct = float(np.mean([t['pnl_pct'] for t in trade_pairs]))
        best_trade_pct = max(t['pnl_pct'] for t in trade_pairs)
        worst_trade_pct = min(t['pnl_pct'] for t in trade_pairs)
        durations = [t['duration_days'] for t in trade_pairs if t['duration_days'] is not None]
        avg_duration = float(np.mean(durations)) if durations else 0.0
        total_gross = sum(t['gross_pnl'] for t in trade_pairs)
        total_fee = sum(t['fee_cost'] for t in trade_pairs)
        total_net = sum(t['net_pnl'] for t in trade_pairs)
        expectancy = total_net / n_trades
        results = [1 if t['net_pnl'] > 0 else (-1 if t['net_pnl'] < 0 else 0) for t in trade_pairs]
        max_win_streak = max_loss_streak = cur_w = cur_l = 0
        for r in results:
            if r == 1:
                cur_w += 1; cur_l = 0
                max_win_streak = max(max_win_streak, cur_w)
            elif r == -1:
                cur_l += 1; cur_w = 0
                max_loss_streak = max(max_loss_streak, cur_l)
            else:
                cur_w = cur_l = 0
        buy_hold = (float(df['Close'].iloc[-1]) / float(df['Close'].iloc[0]) - 1) * 100
        metrics = {
            'num_trades': n_trades, 'n_win': n_win, 'n_loss': n_loss,
            'win_rate': win_rate, 'profit_factor': profit_factor,
            'avg_win': avg_win, 'avg_loss': avg_loss, 'avg_pnl_pct': avg_pnl_pct,
            'best_trade_pct': best_trade_pct, 'worst_trade_pct': worst_trade_pct,
            'avg_duration': avg_duration,
            'max_drawdown_pct': max_dd_pct, 'max_drawdown_abs': max_dd_abs,
            'avg_drawdown_pct': avg_dd_pct, 'time_underwater_pct': time_underwater_pct,
            'max_dd_duration_bars': max_dd_duration_bars, 'recovery_bars': recovery_bars,
            'dd_start': str(dd_start) if dd_start is not None else None,
            'dd_end': str(dd_end) if dd_end is not None else None,
            'dd_recovery': str(dd_recovery) if dd_recovery is not None else None,
            'total_gross_pnl': total_gross, 'total_fee': total_fee, 'total_net_pnl': total_net,
            'expectancy': expectancy, 'sharpe': sharpe, 'sortino': sortino, 'calmar': calmar,
            'ann_return': ann_return * 100,
            'max_win_streak': max_win_streak, 'max_loss_streak': max_loss_streak,
            'buy_hold_return': buy_hold,
            'sl_exits': sum(1 for t in trade_pairs if t['exit_type'] == 'STOP LOSS'),
            'tp_exits': sum(1 for t in trade_pairs if t['exit_type'] == 'TAKE PROFIT'),
            'trail_exits': sum(1 for t in trade_pairs if t['exit_type'] == 'TRAILING STOP'),
        }

    return {
        'trades': raw_events, 'trade_pairs': trade_pairs, 'equity': equity_df,
        'final_capital': final_equity,
        'return_pct': (final_equity / initial_capital - 1) * 100,
        'num_trades': n_trades, 'metrics': metrics,
        'monthly': monthly,
        'drawdown_series': dd_pct if len(equity_df) > 0 else pd.Series(dtype=float),
    }


def kirim_telegram(token: str, chat_id: str, pesan: str) -> bool:
    if not token or not chat_id:
        return False
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": pesan, "parse_mode": "HTML"},
            timeout=10,
        )
        return r.status_code == 200
    except Exception:
        return False


def kirim_email(
    smtp_host: str,
    smtp_port: int,
    email_from: str,
    email_password: str,
    email_to: str,
    subject: str,
    body: str,
    use_tls: bool = True,
) -> tuple:
    """
    Kirim notifikasi sinyal via email (SMTP).
    Gmail: smtp.gmail.com:587 + App Password (bukan password biasa).
    Return (success: bool, message: str)
    """
    if not all([smtp_host, email_from, email_password, email_to]):
        return False, "Lengkapi host, email pengirim, password, dan penerima."
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = email_from
        msg["To"] = email_to
        # Plain + simple HTML
        plain = body.replace("<b>", "").replace("</b>", "").replace("<br>", "\n")
        msg.attach(MIMEText(plain, "plain", "utf-8"))
        msg.attach(MIMEText(f"<pre style='font-family:sans-serif'>{body}</pre>", "html", "utf-8"))

        if use_tls:
            context = ssl.create_default_context()
            with smtplib.SMTP(smtp_host, int(smtp_port), timeout=20) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                server.login(email_from, email_password)
                server.sendmail(email_from, [email_to], msg.as_string())
        else:
            with smtplib.SMTP_SSL(smtp_host, int(smtp_port), timeout=20) as server:
                server.login(email_from, email_password)
                server.sendmail(email_from, [email_to], msg.as_string())
        return True, "Email terkirim."
    except smtplib.SMTPAuthenticationError:
        return False, "Autentikasi gagal. Untuk Gmail pakai App Password, bukan password akun."
    except Exception as e:
        return False, str(e)


def kirim_discord(webhook_url: str, content: str, username: str = "Trading Bot") -> tuple:
    """Kirim pesan ke Discord via Incoming Webhook. Return (ok, message)."""
    if not webhook_url or "discord.com/api/webhooks/" not in webhook_url:
        return False, "Webhook URL tidak valid (harus https://discord.com/api/webhooks/...)."
    try:
        text = content[:1900] if len(content) > 1900 else content
        r = requests.post(
            webhook_url,
            json={
                "content": text,
                "username": username[:80],
                "allowed_mentions": {"parse": []},
            },
            timeout=15,
        )
        if r.status_code in (200, 204):
            return True, "Discord webhook terkirim."
        return False, f"Discord HTTP {r.status_code}: {r.text[:180]}"
    except Exception as e:
        return False, str(e)


# Preset SMTP: (host, port, starttls)
SMTP_PRESETS = {
    "Gmail": ("smtp.gmail.com", 587, True),
    "Outlook / Hotmail": ("smtp.office365.com", 587, True),
    "Yahoo": ("smtp.mail.yahoo.com", 587, True),
    "Zoho": ("smtp.zoho.com", 587, True),
    "Custom": ("", 587, True),
}


def df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")


def optimize_hyperparams(df_raw: pd.DataFrame, initial_capital: float, fee: float,
                         position_size_pct: float, sizing_mode: str,
                         rsi_ob: float, rsi_os: float,
                         macd_fast: int, macd_slow: int, macd_signal: int,
                         objective: str = "sharpe",
                         max_combos: int = 48,
                         optimize_rsi_levels: bool = True,
                         fixed_sl: float = None, fixed_tp: float = None,
                         fixed_trail: float = None):
    """
    Grid search parameter strategi + RSI.
    objective: 'sharpe' | 'return' | 'calmar' | 'profit_factor' | 'min_dd'
    """
    rsi_periods = [7, 10, 14, 21, 28]
    # Level RSI: (OB, OS) — termasuk 50/50 sesuai request user
    if optimize_rsi_levels:
        rsi_levels = [(50, 50), (60, 40), (70, 30), (55, 45), (65, 35)]
    else:
        rsi_levels = [(rsi_ob, rsi_os)]

    if fixed_sl is not None:
        sl_list = [fixed_sl]
    else:
        sl_list = [0.0, 0.02, 0.03, 0.05]
    if fixed_tp is not None:
        tp_list = [fixed_tp]
    else:
        tp_list = [0.0, 0.04, 0.06, 0.10]
    if fixed_trail is not None:
        trail_list = [fixed_trail]
    else:
        trail_list = [0.0, 0.02]

    combos = []
    for rp in rsi_periods:
        for ob, os_ in rsi_levels:
            for sl in sl_list:
                for tp in tp_list:
                    for tr in trail_list:
                        if tp > 0 and sl > 0 and tp < sl:
                            continue
                        combos.append((rp, ob, os_, sl, tp, tr))

    if len(combos) > max_combos:
        step = max(1, len(combos) // max_combos)
        combos = combos[::step][:max_combos]

    results = []
    for rp, ob, os_, sl, tp, tr in combos:
        d = df_raw.copy()
        d['RSI'] = hitung_rsi(d['Close'], rp)
        d['MACD'], d['Signal'], d['Histogram'] = hitung_macd(
            d['Close'], macd_fast, macd_slow, macd_signal
        )
        d = generate_signals(d, ob, os_, mtf_bull=True, use_mtf=False)
        bt = backtest(
            d, initial_capital, fee,
            stop_loss_pct=sl, take_profit_pct=tp, trailing_stop_pct=tr,
            position_size_pct=position_size_pct, sizing_mode=sizing_mode,
        )
        m = bt['metrics']
        score_map = {
            'sharpe': m.get('sharpe', 0),
            'return': bt['return_pct'],
            'calmar': m.get('calmar', 0),
            'profit_factor': m.get('profit_factor', 0),
            # min_dd: skor lebih tinggi = drawdown lebih kecil (kurang negatif)
            'min_dd': -abs(m.get('max_drawdown_pct', 0)),
        }
        score = score_map.get(objective, m.get('sharpe', 0))

        results.append({
            'RSI Period': rp,
            'RSI OB': ob,
            'RSI OS': os_,
            'SL %': round(sl * 100, 1),
            'TP %': round(tp * 100, 1),
            'Trail %': round(tr * 100, 1),
            'Return %': round(bt['return_pct'], 2),
            'Sharpe': round(m.get('sharpe', 0), 3),
            'Sortino': round(m.get('sortino', 0), 3),
            'Calmar': round(m.get('calmar', 0), 3),
            'Max DD %': round(m.get('max_drawdown_pct', 0), 2),
            'Avg DD %': round(m.get('avg_drawdown_pct', 0), 2),
            'Win Rate %': round(m.get('win_rate', 0), 1),
            'Trades': m.get('num_trades', 0),
            'PF': round(m.get('profit_factor', 0), 2),
            'Score': round(float(score), 4),
        })

    res_df = pd.DataFrame(results)
    if len(res_df) == 0:
        return res_df
    res_df = res_df.sort_values('Score', ascending=False).reset_index(drop=True)
    return res_df


def optimize_rsi_only(df_raw: pd.DataFrame, initial_capital: float, fee: float,
                      position_size_pct: float, sizing_mode: str,
                      macd_fast: int, macd_slow: int, macd_signal: int,
                      stop_loss_pct: float, take_profit_pct: float,
                      trailing_stop_pct: float,
                      objective: str = "sharpe"):
    """Optimasi khusus parameter RSI (period + OB/OS), SL/TP tetap."""
    return optimize_hyperparams(
        df_raw, initial_capital, fee, position_size_pct, sizing_mode,
        rsi_ob=50, rsi_os=50,
        macd_fast=macd_fast, macd_slow=macd_slow, macd_signal=macd_signal,
        objective=objective, max_combos=80,
        optimize_rsi_levels=True,
        fixed_sl=stop_loss_pct, fixed_tp=take_profit_pct, fixed_trail=trailing_stop_pct,
    )


def walk_forward_optimize(df_raw: pd.DataFrame, initial_capital: float, fee: float,
                          position_size_pct: float, sizing_mode: str,
                          rsi_ob: float, rsi_os: float,
                          macd_fast: int, macd_slow: int, macd_signal: int,
                          n_folds: int = 4, train_ratio: float = 0.7,
                          objective: str = "sharpe", max_combos: int = 24):
    """
    Walk-Forward Optimization:
    - Bagi data menjadi n_folds window berurutan
    - Tiap fold: optimasi di train (awal), validasi di test (akhir)
    - Kembalikan ringkasan OOS performance per fold + best params
    """
    n = len(df_raw)
    if n < 80:
        return pd.DataFrame(), pd.DataFrame()

    fold_size = n // n_folds
    if fold_size < 40:
        n_folds = max(2, n // 40)
        fold_size = n // n_folds

    fold_rows = []
    oos_equity_parts = []

    for f in range(n_folds):
        start = f * fold_size
        end = (f + 1) * fold_size if f < n_folds - 1 else n
        chunk = df_raw.iloc[start:end]
        if len(chunk) < 40:
            continue
        split = int(len(chunk) * train_ratio)
        if split < 25 or len(chunk) - split < 10:
            continue
        train = chunk.iloc[:split].copy()
        test = chunk.iloc[split:].copy()

        opt = optimize_hyperparams(
            train, initial_capital, fee, position_size_pct, sizing_mode,
            rsi_ob, rsi_os, macd_fast, macd_slow, macd_signal,
            objective=objective, max_combos=max_combos,
        )
        if len(opt) == 0 or opt.iloc[0]['Trades'] == 0:
            fold_rows.append({
                'Fold': f + 1,
                'Train bars': len(train),
                'Test bars': len(test),
                'Best RSI': None, 'Best SL %': None, 'Best TP %': None, 'Best Trail %': None,
                'IS Return %': None, 'IS Sharpe': None,
                'OOS Return %': None, 'OOS Sharpe': None, 'OOS Max DD %': None, 'OOS Trades': 0,
            })
            continue

        best = opt.iloc[0]
        rp = int(best['RSI Period'])
        sl = float(best['SL %']) / 100
        tp = float(best['TP %']) / 100
        tr = float(best['Trail %']) / 100

        # OOS backtest dengan param terbaik IS
        te = test.copy()
        te['RSI'] = hitung_rsi(te['Close'], rp)
        te['MACD'], te['Signal'], te['Histogram'] = hitung_macd(
            te['Close'], macd_fast, macd_slow, macd_signal
        )
        te = generate_signals(te, rsi_ob, rsi_os, mtf_bull=True, use_mtf=False)
        bt_oos = backtest(
            te, initial_capital, fee,
            stop_loss_pct=sl, take_profit_pct=tp, trailing_stop_pct=tr,
            position_size_pct=position_size_pct, sizing_mode=sizing_mode,
        )
        m = bt_oos['metrics']
        fold_rows.append({
            'Fold': f + 1,
            'Train bars': len(train),
            'Test bars': len(test),
            'Best RSI': rp,
            'Best SL %': best['SL %'],
            'Best TP %': best['TP %'],
            'Best Trail %': best['Trail %'],
            'IS Return %': best['Return %'],
            'IS Sharpe': best['Sharpe'],
            'OOS Return %': round(bt_oos['return_pct'], 2),
            'OOS Sharpe': round(m.get('sharpe', 0), 3),
            'OOS Max DD %': round(m.get('max_drawdown_pct', 0), 2),
            'OOS Trades': m.get('num_trades', 0),
        })
        if len(bt_oos['equity']) > 0:
            oos_equity_parts.append(bt_oos['equity'].copy())

    folds_df = pd.DataFrame(fold_rows)
    summary = pd.DataFrame()
    if len(folds_df) > 0 and folds_df['OOS Return %'].notna().any():
        oos_rets = folds_df['OOS Return %'].dropna()
        oos_sharpe = folds_df['OOS Sharpe'].dropna()
        summary = pd.DataFrame([{
            'Folds': len(folds_df),
            'Avg OOS Return %': round(float(oos_rets.mean()), 2) if len(oos_rets) else None,
            'Avg OOS Sharpe': round(float(oos_sharpe.mean()), 3) if len(oos_sharpe) else None,
            'OOS Win Folds': int((oos_rets > 0).sum()) if len(oos_rets) else 0,
            'OOS Positive Rate %': round(float((oos_rets > 0).mean() * 100), 1) if len(oos_rets) else 0,
            'Avg IS Return %': round(float(folds_df['IS Return %'].dropna().mean()), 2),
            'Avg IS Sharpe': round(float(folds_df['IS Sharpe'].dropna().mean()), 3),
        }])
    return folds_df, summary


# ==================== SIDEBAR ====================
st.sidebar.title("⚙️ Pengaturan")

st.sidebar.markdown("### 📊 Pair / Symbol")
symbol = st.sidebar.text_input("Symbol (Yahoo Finance)", value="BTC-USD")

st.sidebar.markdown("### ⏱️ Timeframe & Periode")
interval = st.sidebar.selectbox("Interval Utama", ["1d", "1h", "4h", "15m", "5m"], index=0)
period = st.sidebar.selectbox("Periode Data", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=2)

st.sidebar.markdown("### 🔀 Multi-Timeframe")
use_mtf = st.sidebar.checkbox("Aktifkan Multi-Timeframe Filter", value=False)
mtf_interval = st.sidebar.selectbox(
    "Higher Timeframe", ["1d", "4h", "1h", "1wk"], index=0, disabled=not use_mtf
)

st.sidebar.markdown("### 🔷 Harmonic Patterns")
use_harmonic = st.sidebar.checkbox("Deteksi Harmonic Pattern", value=True)
harmonic_order = st.sidebar.slider(
    "Swing sensitivity (order)", 3, 12, 5,
    help="Lebih besar = swing lebih signifikan, lebih sedikit pola",
    disabled=not use_harmonic
)
harmonic_tol = st.sidebar.slider(
    "Toleransi Fibonacci", 0.05, 0.20, 0.10, 0.01,
    help="Toleransi rasio Fibonacci (0.10 = ±10%)",
    disabled=not use_harmonic
)

st.sidebar.markdown("### 📊 Validasi Volume")
use_volume = st.sidebar.checkbox(
    "Konfirmasi volume pada sinyal",
    value=True,
    help="Sinyal BUY/SELL hanya valid jika volume ≥ kelipatan rata-rata"
)
vol_ma_period = st.sidebar.number_input(
    "Volume MA Period", value=20, min_value=5, max_value=100,
    disabled=not use_volume
)
vol_mult = st.sidebar.number_input(
    "Volume multiplier (× MA)", value=1.0, min_value=0.5, max_value=5.0, step=0.1,
    help="1.0 = volume ≥ rata-rata; 1.5 = volume ≥ 1.5× rata-rata (spike)",
    disabled=not use_volume
)
vol_mode = st.sidebar.selectbox(
    "Terapkan volume ke",
    options=["both", "buy", "sell"],
    format_func=lambda x: {
        "both": "BUY & SELL",
        "buy": "Hanya BUY",
        "sell": "Hanya SELL",
    }[x],
    disabled=not use_volume
)

st.sidebar.markdown("### 🎯 Filter Kualitas Sinyal")
st.sidebar.caption("Opsi 2: selektif = lebih sedikit trade, bukan jaminan profit")
quality_preset = st.sidebar.selectbox(
    "Preset kualitas",
    options=["custom", "balanced", "strict"],
    format_func=lambda x: {
        "custom": "Custom (atur di atas)",
        "balanced": "Balanced (Volume + MTF)",
        "strict": "Strict (Volume + MTF + Harmonic)",
    }[x],
    key="quality_preset",
)
require_harmonic_filter = st.sidebar.checkbox(
    "Wajib zona Harmonic (titik D)",
    value=(quality_preset == "strict"),
    help="BUY/SELL hanya jika dekat pola harmonic bullish/bearish",
    disabled=not use_harmonic,
)
if quality_preset == "balanced":
    use_volume = True
    use_mtf = True
    require_harmonic_filter = False
elif quality_preset == "strict":
    use_volume = True
    use_mtf = True
    require_harmonic_filter = bool(use_harmonic)
harmonic_window = st.sidebar.slider(
    "Jendela bar sekitar D (harmonic)", 1, 8, 3,
    disabled=not require_harmonic_filter,
)

st.sidebar.markdown("### 📈 Parameter Indikator")
c1, c2 = st.sidebar.columns(2)
with c1:
    rsi_period = st.number_input("RSI Period", value=14, min_value=2, max_value=50)
    rsi_ob = st.number_input("RSI Jenuh Beli", value=50.0, min_value=1.0, max_value=99.0)
with c2:
    rsi_os = st.number_input("RSI Jenuh Jual", value=50.0, min_value=1.0, max_value=99.0)
macd_fast = st.sidebar.number_input("MACD Fast", value=12, min_value=2)
macd_slow = st.sidebar.number_input("MACD Slow", value=26, min_value=5)
macd_signal = st.sidebar.number_input("MACD Signal", value=9, min_value=2)

st.sidebar.markdown("### 🛑 Risk Management")
use_sl = st.sidebar.checkbox("Stop Loss", value=True)
stop_loss_pct = st.sidebar.number_input(
    "Stop Loss (%)", value=3.0, min_value=0.1, max_value=50.0, step=0.5, disabled=not use_sl
) / 100.0
if not use_sl:
    stop_loss_pct = 0.0

use_tp = st.sidebar.checkbox("Take Profit", value=True)
take_profit_pct = st.sidebar.number_input(
    "Take Profit (%)", value=6.0, min_value=0.1, max_value=100.0, step=0.5, disabled=not use_tp
) / 100.0
if not use_tp:
    take_profit_pct = 0.0

use_trail = st.sidebar.checkbox("Trailing Stop", value=False)
trailing_stop_pct = st.sidebar.number_input(
    "Trailing Stop (%)", value=2.0, min_value=0.1, max_value=30.0, step=0.5, disabled=not use_trail,
    help="Keluar jika harga turun X% dari highest price sejak entry"
) / 100.0
if not use_trail:
    trailing_stop_pct = 0.0

st.sidebar.markdown("### 📐 Position Sizing")
sizing_mode = st.sidebar.selectbox(
    "Mode Sizing",
    options=["percent", "full"],
    format_func=lambda x: "% Modal per Trade" if x == "percent" else "Full Capital (100%)",
    index=0
)
position_size_pct = st.sidebar.slider(
    "% Modal per Trade", min_value=5, max_value=100, value=100, step=5,
    disabled=(sizing_mode == "full")
) / 100.0
if sizing_mode == "full":
    position_size_pct = 1.0

st.sidebar.markdown("### 💰 Backtest")
initial_capital = st.sidebar.number_input(
    "Modal Awal (Rp)", value=10_000_000, step=1_000_000, format="%d"
)
fee_pct = st.sidebar.number_input(
    "Fee per trade (%)", value=0.1, min_value=0.0, max_value=1.0, step=0.01
) / 100

st.sidebar.markdown("### 📱 Telegram")
with st.sidebar.expander("Setup Telegram"):
    tg_token = st.text_input("Bot Token", type="password", key="tg_token")
    tg_chat = st.text_input("Chat ID", key="tg_chat")
    kirim_tg = st.checkbox("Kirim notifikasi sinyal (Telegram)", value=False)

st.sidebar.markdown("### ✉️ Email (SMTP)")
with st.sidebar.expander("Setup Email + App Password"):
    smtp_preset = st.selectbox("Provider", list(SMTP_PRESETS.keys()), key="smtp_preset")
    ph, pp, ptls = SMTP_PRESETS[smtp_preset]
    email_host = st.text_input(
        "SMTP Host",
        value=ph if ph else "smtp.gmail.com",
        key="email_host",
    )
    email_port = st.number_input(
        "SMTP Port",
        value=int(pp),
        min_value=1,
        max_value=65535,
        key="email_port",
    )
    email_tls = st.checkbox("STARTTLS (port 587)", value=ptls, key="email_tls")
    email_from = st.text_input("Email pengirim", key="email_from")
    email_pass = st.text_input("App Password (bukan password login)", type="password", key="email_pass")
    email_to = st.text_input("Email penerima", key="email_to")
    kirim_email_flag = st.checkbox("Kirim notifikasi sinyal (Email)", value=False)
    st.caption("Lihat tab Notifikasi → panduan App Password & SMTP")

st.sidebar.markdown("### 💬 Discord")
with st.sidebar.expander("Setup Discord Webhook"):
    st.caption("Server → Channel → Edit → Integrations → Webhooks")
    discord_webhook = st.text_input(
        "Webhook URL",
        type="password",
        key="discord_webhook",
        help="https://discord.com/api/webhooks/...",
    )
    discord_name = st.text_input("Nama bot di Discord", value="Trading Bot", key="discord_name")
    kirim_discord_flag = st.checkbox("Kirim notifikasi sinyal (Discord)", value=False)

st.sidebar.markdown("### ⚡ Performa")
if st.sidebar.button("🗑️ Clear Data Cache", use_container_width=True):
    clear_data_cache()
    st.sidebar.success("Cache dibersihkan. Data akan di-fetch ulang.")

run_btn = st.sidebar.button("🚀 Jalankan Analisa & Backtest", type="primary", use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.warning("Simulasi saja. Trading real money berisiko tinggi.")

# ==================== MAIN ====================
st.title("📈 Auto Trading Analyser — RSI + MACD")
st.caption(
    f"RSI({rsi_period}) {rsi_ob}/{rsi_os} | MACD({macd_fast},{macd_slow},{macd_signal}) | "
    f"SL={'%.1f%%' % (stop_loss_pct*100) if use_sl else 'OFF'} | "
    f"TP={'%.1f%%' % (take_profit_pct*100) if use_tp else 'OFF'} | "
    f"Trail={'%.1f%%' % (trailing_stop_pct*100) if use_trail else 'OFF'} | "
    f"Size={int(position_size_pct*100)}% | MTF={'ON' if use_mtf else 'OFF'} | "
    f"Vol={'ON' if use_volume else 'OFF'}"
)

with st.expander("📱 Cara buka di HP, PC & Cloud", expanded=False):
    st.markdown("""
**PC (lokal)**  
`streamlit run auto_trading_rsi_macd.py` → http://localhost:8501

**Handphone (WiFi sama dengan PC)**  
```bash
streamlit run auto_trading_rsi_macd.py --server.address 0.0.0.0 --server.port 8501
```
Di browser HP: `http://IP-PC:8501` — ketuk **›** kiri atas untuk sidebar.

**Cloud gratis (buka dari mana saja — HP/PC)**  
1. Push project ke GitHub (`auto_trading_rsi_macd.py` + `requirements.txt` + `.streamlit/`)  
2. Login https://share.streamlit.io → **New app** → pilih repo → Main file: `auto_trading_rsi_macd.py`  
3. Deploy → dapat URL `https://….streamlit.app`  
4. Buka URL itu di HP/PC (bisa pakai data seluler)

Detail lengkap: lihat file **DEPLOY_CLOUD.md** di folder project.

**Tips HP**  
Landscape untuk chart · scroll horizontal pada tabel · Add to Home Screen untuk shortcut
    """)

tab1, tab2, tab3 = st.tabs(["📊 Analisa & Backtest", "📱 Telegram", "🏦 Live Trading"])

with tab1:
    if not run_btn:
        st.info("👈 **PC:** atur di sidebar kiri | **HP:** ketuk ikon › kiri atas untuk buka menu, lalu **Jalankan Analisa & Backtest**")
        st.markdown("""
        ### Fitur Risk Management & Analisa
        | Fitur | Fungsi |
        |-------|--------|
        | **Stop Loss / Take Profit / Trailing** | Keluar otomatis berdasarkan % |
        | **Position Sizing** | % modal per trade |
        | **Validasi Volume** | Sinyal hanya valid jika volume ≥ × MA |
        | **Filter kualitas** | Volume + MTF + Harmonic (balanced/strict) |
        | **Akurasi historis** | Win rate & trade stats dari backtest + disclaimer |
        | **Harmonic Patterns** | Gartley, Bat, Butterfly, Crab (Fibonacci XABCD) |
        | **Monthly Returns** | Return bulanan + equity akhir bulan |
        | **Drawdown Analysis** | Max DD, durasi, recovery, underwater chart |
        | **Sharpe / Sortino / Calmar** | Risk-adjusted performance |
        | **Hyperparameter Opt** | Grid search RSI / SL / TP / Trailing |
        | **Walk-Forward (OOS)** | Akurasi out-of-sample per fold |
        | **Export CSV** | Trade, monthly, optimasi |
        """)
        st.stop()

    with st.spinner(f"Mengambil data {symbol} (cache 5 menit)..."):
        try:
            df = load_ohlcv(symbol, period, interval)
            if df.empty:
                st.error(f"Data kosong untuk {symbol}. Coba symbol/periode lain atau Clear Cache.")
                st.stop()
            if len(df) < 50:
                st.warning("Data terlalu sedikit. Perpanjang periode historis.")
        except Exception as e:
            st.error(f"Gagal mengambil data: {e}")
            st.stop()

    mtf_bull = True
    mtf_info = ""
    if use_mtf:
        try:
            df_htf = load_ohlcv_htf(symbol, period, mtf_interval)
            if not df_htf.empty and len(df_htf) >= 30:
                df_htf['RSI'] = hitung_rsi(df_htf['Close'], rsi_period)
                df_htf['MACD'], df_htf['Signal'], _ = hitung_macd(
                    df_htf['Close'], macd_fast, macd_slow, macd_signal
                )
                last_rsi_htf = df_htf['RSI'].iloc[-1]
                last_macd_htf = df_htf['MACD'].iloc[-1]
                last_sig_htf = df_htf['Signal'].iloc[-1]
                mtf_bull = (last_rsi_htf > rsi_ob) and (last_macd_htf > last_sig_htf)
                mtf_info = (
                    f"HTF ({mtf_interval}): RSI={last_rsi_htf:.1f} | "
                    f"MACD={'Bull' if last_macd_htf > last_sig_htf else 'Bear'} → "
                    f"{'✅ Allow BUY' if mtf_bull else '🚫 Block BUY'}"
                )
            else:
                use_mtf = False
        except Exception:
            use_mtf = False

    df['RSI'] = hitung_rsi(df['Close'], rsi_period)
    df['MACD'], df['Signal'], df['Histogram'] = hitung_macd(
        df['Close'], macd_fast, macd_slow, macd_signal
    )

    # Harmonic untuk filter kualitas (opsi 2) — deteksi dulu sebelum sinyal
    harmonics_for_filter = []
    harm_buy_mask = harm_sell_mask = None
    if use_harmonic or require_harmonic_filter:
        harmonics_for_filter = detect_harmonic_patterns(
            df, order=harmonic_order, tol=harmonic_tol
        )
        harm_buy_mask, harm_sell_mask = build_harmonic_masks(
            df, harmonics_for_filter, window=int(harmonic_window)
        )

    df = generate_signals(
        df, rsi_ob, rsi_os, mtf_bull=mtf_bull, use_mtf=use_mtf,
        use_volume=use_volume, vol_ma_period=int(vol_ma_period),
        vol_mult=float(vol_mult), vol_mode=vol_mode,
        require_harmonic=require_harmonic_filter,
        harmonic_buy_mask=harm_buy_mask,
        harmonic_sell_mask=harm_sell_mask,
    )

    bt = backtest(
        df, initial_capital, fee_pct,
        stop_loss_pct=stop_loss_pct,
        take_profit_pct=take_profit_pct,
        trailing_stop_pct=trailing_stop_pct,
        position_size_pct=position_size_pct,
        sizing_mode=sizing_mode,
    )
    m = bt['metrics']

    # Ringkas
    c1, c2, c3, c4, c5, c6, c7 = st.columns(7)
    c1.metric("Modal Awal", f"Rp {initial_capital:,.0f}")
    c2.metric("Modal Akhir", f"Rp {bt['final_capital']:,.0f}", f"{bt['return_pct']:+.2f}%")
    c3.metric("Trades", bt['num_trades'])
    c4.metric("Win Rate", f"{m.get('win_rate', 0):.1f}%")
    c5.metric("Max DD", f"{m.get('max_drawdown_pct', 0):.2f}%")
    c6.metric("Sharpe", f"{m.get('sharpe', 0):.2f}")
    c7.metric("SL/TP/Trail", f"{m.get('sl_exits',0)}/{m.get('tp_exits',0)}/{m.get('trail_exits',0)}")

    # ===== Opsi 1: Panel Akurasi Sinyal (Historis) =====
    st.markdown("### 🎯 Akurasi Sinyal (Historis — dari backtest)")
    n_tr = int(m.get('num_trades', 0) or 0)
    n_win = int(m.get('n_win', 0) or 0)
    n_loss = int(m.get('n_loss', 0) or 0)
    wr = float(m.get('win_rate', 0) or 0)
    try:
        data_start = str(df.index[0])[:19]
        data_end = str(df.index[-1])[:19]
    except Exception:
        data_start = data_end = "-"

    a1, a2, a3, a4, a5 = st.columns(5)
    a1.metric("Win Rate (akurasi trade)", f"{wr:.1f}%")
    a2.metric("Trade menang / kalah", f"{n_win} / {n_loss}")
    a3.metric("Total trade tertutup", n_tr)
    a4.metric("Profit Factor", f"{m.get('profit_factor', 0):.2f}")
    a5.metric("Expectancy / trade", f"Rp {m.get('expectancy', 0):,.0f}")

    filters_on = []
    if use_volume:
        filters_on.append(f"Volume×{vol_mult}")
    if use_mtf:
        filters_on.append(f"MTF({mtf_interval})")
    if require_harmonic_filter:
        filters_on.append("Harmonic D")
    filter_txt = ", ".join(filters_on) if filters_on else "Tidak ada (hanya RSI+MACD)"

    st.caption(
        f"Periode data: **{data_start} → {data_end}** | Symbol: **{symbol}** | "
        f"Interval: **{interval}** | Filter kualitas: **{filter_txt}**"
    )
    st.warning(
        "**Disclaimer:** Win rate di atas adalah hasil **backtest pada data historis yang dipilih**, "
        "bukan prediksi masa depan dan **bukan jaminan** profit. Hasil bisa berubah jika periode, "
        "pair, fee, atau parameter diubah. Trading berisiko kehilangan modal."
    )
    if n_tr < 10:
        st.info("Jumlah trade masih sedikit (<10). Akurasi historis kurang representatif — perpanjang periode data.")

    if mtf_info:
        st.info(f"**Multi-Timeframe:** {mtf_info}")

    # Volume filter stats
    n_raw_buy = int((df['Signal_Raw'] == 'BUY').sum()) if 'Signal_Raw' in df.columns else 0
    n_raw_sell = int((df['Signal_Raw'] == 'SELL').sum()) if 'Signal_Raw' in df.columns else 0
    n_buy = int((df['Signal_Type'] == 'BUY').sum())
    n_sell = int((df['Signal_Type'] == 'SELL').sum())
    n_vol_rej = int(df['Vol_Rejected'].sum()) if 'Vol_Rejected' in df.columns else 0
    if use_volume:
        st.info(
            f"**Validasi Volume ON** (MA={vol_ma_period}, ×{vol_mult}, mode={vol_mode}) — "
            f"Raw sinyal: {n_raw_buy} BUY / {n_raw_sell} SELL → "
            f"Valid: **{n_buy} BUY / {n_sell} SELL** | Ditolak volume: **{n_vol_rej}**"
        )

    # Chart (4 rows: price, RSI, MACD, Volume)
    st.subheader("📊 Chart Harga + Sinyal + Volume")
    fig = make_subplots(
        rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.03,
        row_heights=[0.42, 0.18, 0.18, 0.22],
        subplot_titles=("Harga + Sinyal + Exit", "RSI", "MACD", "Volume")
    )
    fig.add_trace(go.Candlestick(
        x=df.index, open=df['Open'], high=df['High'],
        low=df['Low'], close=df['Close'], name="Price"
    ), row=1, col=1)

    buy_signals = df[df['Signal_Type'] == 'BUY']
    sell_signals = df[df['Signal_Type'] == 'SELL']
    fig.add_trace(go.Scatter(
        x=buy_signals.index, y=buy_signals['Low'] * 0.98,
        mode='markers', marker=dict(symbol='triangle-up', size=11, color='lime'), name='BUY (valid)'
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=sell_signals.index, y=sell_signals['High'] * 1.02,
        mode='markers', marker=dict(symbol='triangle-down', size=11, color='red'), name='SELL (valid)'
    ), row=1, col=1)

    # Sinyal ditolak volume (abu-abu)
    if use_volume and 'Vol_Rejected' in df.columns:
        rej = df[df['Vol_Rejected']]
        if len(rej) > 0:
            fig.add_trace(go.Scatter(
                x=rej.index, y=rej['Close'],
                mode='markers',
                marker=dict(symbol='circle-open', size=10, color='gray', line=dict(width=1.5)),
                name='Ditolak volume'
            ), row=1, col=1)

    for exit_type, color, symbol_shape in [
        ('STOP LOSS', 'orange', 'x'),
        ('TAKE PROFIT', 'cyan', 'star'),
        ('TRAILING STOP', 'magenta', 'diamond'),
    ]:
        exits = [t for t in bt['trade_pairs'] if t['exit_type'] == exit_type]
        if exits:
            fig.add_trace(go.Scatter(
                x=[t['exit_time'] for t in exits],
                y=[t['exit_price'] for t in exits],
                mode='markers',
                marker=dict(symbol=symbol_shape, size=12, color=color, line=dict(width=1)),
                name=exit_type
            ), row=1, col=1)

    fig.add_trace(go.Scatter(
        x=df.index, y=df['RSI'], name='RSI', line=dict(color='purple', width=1.5)
    ), row=2, col=1)
    fig.add_hline(y=rsi_ob, line_dash="dash", line_color="red", row=2, col=1)
    fig.add_hline(y=rsi_os, line_dash="dash", line_color="green", row=2, col=1)

    fig.add_trace(go.Scatter(
        x=df.index, y=df['MACD'], name='MACD', line=dict(color='blue', width=1.5)
    ), row=3, col=1)
    fig.add_trace(go.Scatter(
        x=df.index, y=df['Signal'], name='Signal', line=dict(color='orange', width=1.5)
    ), row=3, col=1)
    colors = ['green' if v >= 0 else 'red' for v in df['Histogram']]
    fig.add_trace(go.Bar(
        x=df.index, y=df['Histogram'], name='Histogram', marker_color=colors, opacity=0.5
    ), row=3, col=1)

    # Volume bars + MA
    if 'Volume' in df.columns:
        vol_colors = []
        for i in range(len(df)):
            if use_volume and 'vol_ok' in df.columns and bool(df['vol_ok'].iloc[i]):
                vol_colors.append('#00d4aa')
            else:
                vol_colors.append('#555555')
        fig.add_trace(go.Bar(
            x=df.index, y=df['Volume'], name='Volume',
            marker_color=vol_colors, opacity=0.7
        ), row=4, col=1)
        if 'Vol_MA' in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index, y=df['Vol_MA'] * vol_mult if use_volume else df['Vol_MA'],
                name=f'Vol MA×{vol_mult}' if use_volume else 'Vol MA',
                line=dict(color='orange', width=1.5, dash='dot')
            ), row=4, col=1)

    fig.update_layout(height=920, xaxis_rangeslider_visible=False, template="plotly_dark",
                      showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=1.02))
    fig.update_yaxes(title_text="Harga", row=1, col=1)
    fig.update_yaxes(title_text="RSI", range=[0, 100], row=2, col=1)
    fig.update_yaxes(title_text="MACD", row=3, col=1)
    fig.update_yaxes(title_text="Volume", row=4, col=1)
    st.plotly_chart(fig, use_container_width=True)

    # === Harmonic Patterns ===
    if use_harmonic:
        st.subheader("🔷 Harmonic Patterns (Fibonacci XABCD)")
        st.caption(
            "Pola Gartley / Bat / Butterfly / Crab: memanfaatkan rasio Fibonacci pada struktur "
            "X→A→B→C→D untuk zona pembalikan (reversal) berprobabilitas tinggi. "
            "Bullish di D (L-H-L-H-L) → potensi BUY; Bearish di D (H-L-H-L-H) → potensi SELL."
        )
        with st.spinner("Mendeteksi harmonic patterns..."):
            harmonics = detect_harmonic_patterns(df, order=harmonic_order, tol=harmonic_tol)

        if not harmonics:
            st.info(
                "Tidak ada pola harmonic yang cocok dengan toleransi saat ini. "
                "Coba turunkan swing order atau naikkan toleransi Fibonacci."
            )
        else:
            # Chart pola terakhir (hingga 5)
            recent = harmonics[-8:]
            fig_h = go.Figure()
            fig_h.add_trace(go.Candlestick(
                x=df.index, open=df['Open'], high=df['High'],
                low=df['Low'], close=df['Close'], name="Price"
            ))
            colors_pat = {
                "Gartley": "#00d4aa", "Bat": "#4ea8ff",
                "Butterfly": "#ff9f43", "Crab": "#ee5a6f"
            }
            for p in recent:
                xs = [p["X"][0], p["A"][0], p["B"][0], p["C"][0], p["D"][0]]
                ys = [p["X"][1], p["A"][1], p["B"][1], p["C"][1], p["D"][1]]
                col = colors_pat.get(p["name"], "#aaa")
                fig_h.add_trace(go.Scatter(
                    x=xs, y=ys, mode="lines+markers",
                    line=dict(color=col, width=2),
                    marker=dict(size=8),
                    name=f"{p['name']} {p['direction']} ({p['signal']})",
                    text=["X", "A", "B", "C", "D"],
                    hovertemplate="%{text}: %{y:.4f}<extra></extra>"
                ))
                # label D
                fig_h.add_annotation(
                    x=p["D"][0], y=p["D"][1],
                    text=f"{p['name'][:3]} {p['signal']}",
                    showarrow=True, arrowhead=2,
                    font=dict(size=10, color=col)
                )
            fig_h.update_layout(
                height=450, template="plotly_dark",
                xaxis_rangeslider_visible=False,
                title="Harmonic Patterns pada Chart",
                legend=dict(orientation="h", yanchor="bottom", y=1.02)
            )
            st.plotly_chart(fig_h, use_container_width=True)

            # Tabel
            rows = []
            for p in reversed(harmonics[-20:]):
                rows.append({
                    "Pattern": p["name"],
                    "Direction": p["direction"],
                    "Signal di D": p["signal"],
                    "Time D": str(p["time_D"]),
                    "Price D": round(p["price_at_D"], 4),
                    "AB/XA": p["ab_xa"],
                    "BC/AB": p["bc_ab"],
                    "AD/XA": p["ad_xa"],
                    "CD/BC": p["cd_bc"],
                    "Score": p["score"],
                })
            harm_df = pd.DataFrame(rows)
            st.dataframe(harm_df, use_container_width=True, hide_index=True)

            last_p = harmonics[-1]
            if last_p["signal"] == "BUY":
                st.success(
                    f"**Harmonic terbaru: {last_p['name']} BULLISH** → potensi **BUY** di D "
                    f"@ {last_p['price_at_D']:.4f} (score {last_p['score']})"
                )
            else:
                st.error(
                    f"**Harmonic terbaru: {last_p['name']} BEARISH** → potensi **SELL** di D "
                    f"@ {last_p['price_at_D']:.4f} (score {last_p['score']})"
                )

            st.markdown("""
            **Rasio Fibonacci ideal (referensi):**
            | Pattern | AB/XA | AD/XA (PRZ) |
            |---------|-------|-------------|
            | Gartley | 0.618 | 0.786 |
            | Bat | 0.382–0.50 | 0.886 |
            | Butterfly | 0.786 | 1.27–1.618 |
            | Crab | 0.382–0.618 | 1.618 |
            """)
            csv_h = df_to_csv_bytes(harm_df)
            st.download_button(
                "⬇️ Download Harmonic Patterns (CSV)",
                data=csv_h,
                file_name=f"harmonic_{symbol.replace('/', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
            )

    # Equity + DD
    st.subheader("💰 Equity Curve & Drawdown")
    eq = bt['equity']['equity']
    peak = eq.cummax()
    drawdown = (eq - peak) / peak * 100
    fig2 = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.05,
                         row_heights=[0.7, 0.3], subplot_titles=("Equity Curve", "Drawdown (%)"))
    fig2.add_trace(go.Scatter(x=eq.index, y=eq, fill='tozeroy', name='Equity',
                              line=dict(color='#00d4aa', width=2)), row=1, col=1)
    fig2.add_hline(y=initial_capital, line_dash="dash", line_color="gray", row=1, col=1)
    bh = initial_capital * (df['Close'] / df['Close'].iloc[0])
    fig2.add_trace(go.Scatter(x=bh.index, y=bh, name='Buy & Hold',
                              line=dict(color='orange', width=1.5, dash='dot')), row=1, col=1)
    fig2.add_trace(go.Scatter(x=drawdown.index, y=drawdown, fill='tozeroy', name='Drawdown',
                              line=dict(color='#ff4d4d', width=1.5)), row=2, col=1)
    fig2.update_layout(height=480, template="plotly_dark", showlegend=True,
                       legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig2, use_container_width=True)

    # Metrik
    st.markdown("### 📊 Metrik Performa")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("**Return & Risiko**")
        st.write(f"• Total Return: **{bt['return_pct']:+.2f}%**")
        st.write(f"• Ann. Return (est.): **{m.get('ann_return', 0):+.2f}%**")
        st.write(f"• Buy & Hold: **{m.get('buy_hold_return', 0):+.2f}%**")
        st.write(f"• Max Drawdown: **{m.get('max_drawdown_pct', 0):.2f}%**")
        st.write(f"• Avg Drawdown: **{m.get('avg_drawdown_pct', 0):.2f}%**")
    with col2:
        st.markdown("**Risk-Adjusted**")
        st.write(f"• **Sharpe (ann.): {m.get('sharpe', 0):.3f}**")
        st.write(f"• Sortino (ann.): **{m.get('sortino', 0):.3f}**")
        st.write(f"• Calmar: **{m.get('calmar', 0):.3f}**")
        st.write(f"• Time Underwater: **{m.get('time_underwater_pct', 0):.1f}%**")
        st.write(f"• Profit Factor: **{m.get('profit_factor', 0):.2f}**")
    with col3:
        st.markdown("**Win / Loss**")
        st.write(f"• Total Trade: **{m.get('num_trades', 0)}**")
        st.write(f"• Win: **{m.get('n_win', 0)}** | Loss: **{m.get('n_loss', 0)}**")
        st.write(f"• Win Rate: **{m.get('win_rate', 0):.1f}%**")
        st.write(f"• SL / TP / Trail: **{m.get('sl_exits',0)} / {m.get('tp_exits',0)} / {m.get('trail_exits',0)}**")
        st.write(f"• Expectancy: **Rp {m.get('expectancy', 0):,.0f}**")
    with col4:
        st.markdown("**Trade Stats**")
        st.write(f"• Avg Win: **Rp {m.get('avg_win', 0):,.0f}**")
        st.write(f"• Avg Loss: **Rp {m.get('avg_loss', 0):,.0f}**")
        st.write(f"• Best / Worst: **{m.get('best_trade_pct', 0):+.1f}% / {m.get('worst_trade_pct', 0):+.1f}%**")
        st.write(f"• Max Win/Loss Streak: **{m.get('max_win_streak', 0)} / {m.get('max_loss_streak', 0)}**")
        st.write(f"• Position Size: **{int(position_size_pct*100)}%**")

    # === Analisis Drawdown Maksimum ===
    st.markdown("### 📉 Analisis Drawdown Maksimum")
    dd1, dd2, dd3, dd4 = st.columns(4)
    dd1.metric("Max DD %", f"{m.get('max_drawdown_pct', 0):.2f}%")
    dd2.metric("Max DD (Rp)", f"{m.get('max_drawdown_abs', 0):,.0f}")
    dd3.metric("Durasi ke Trough (bar)", m.get('max_dd_duration_bars', 0))
    rec = m.get('recovery_bars')
    dd4.metric("Recovery (bar)", rec if rec is not None else "Belum recover")

    st.caption(
        f"Peak → Trough: **{m.get('dd_start', '-')}** → **{m.get('dd_end', '-')}** | "
        f"Recovery: **{m.get('dd_recovery') or 'Belum kembali ke peak'}** | "
        f"Avg DD (saat underwater): **{m.get('avg_drawdown_pct', 0):.2f}%** | "
        f"% waktu underwater: **{m.get('time_underwater_pct', 0):.1f}%**"
    )

    # Underwater chart (lebih detail)
    if 'drawdown_series' in bt and len(bt['drawdown_series']) > 0:
        dd_s = bt['drawdown_series']
        fig_dd = go.Figure()
        fig_dd.add_trace(go.Scatter(
            x=dd_s.index, y=dd_s, fill='tozeroy',
            name='Drawdown %', line=dict(color='#ff4d4d', width=1.5)
        ))
        # tandai max DD
        if m.get('dd_end'):
            try:
                trough_val = float(dd_s.min())
                fig_dd.add_hline(y=trough_val, line_dash="dot", line_color="orange",
                                annotation_text=f"Max DD {trough_val:.2f}%")
            except Exception:
                pass
        fig_dd.update_layout(
            height=280, template="plotly_dark",
            yaxis_title="Drawdown %", title="Underwater Equity (Drawdown %)",
            showlegend=False
        )
        st.plotly_chart(fig_dd, use_container_width=True)

    st.info(
        "**Interpretasi singkat:** Sharpe > 1 cukup baik, > 2 sangat baik. "
        "Sortino fokus downside risk. Calmar = return tahunan / |max DD|. "
        "Max DD besar + recovery lama = strategi berisiko tinggi."
    )

    # === Optimasi Hyperparameter + RSI ===
    st.markdown("### 🔍 Optimasi Parameter (RSI + Risk)")
    with st.expander("Jalankan optimasi RSI & parameter", expanded=False):
        st.caption(
            "Grid search: **RSI period** (7–28), **RSI OB/OS** (50/50, 60/40, 70/30, …), "
            "SL / TP / Trailing. Risiko overfitting — validasi dengan Walk-Forward."
        )
        opt_mode = st.radio(
            "Mode optimasi",
            ["full", "rsi_only"],
            format_func=lambda x: {
                "full": "Full: RSI + SL/TP/Trail",
                "rsi_only": "Hanya RSI (period + OB/OS), SL/TP tetap dari sidebar",
            }[x],
            key="opt_mode",
            horizontal=True,
        )
        opt_obj = st.selectbox(
            "Objektif optimasi",
            options=["sharpe", "return", "calmar", "profit_factor", "min_dd"],
            format_func=lambda x: {
                "sharpe": "Sharpe Ratio",
                "return": "Total Return %",
                "calmar": "Calmar Ratio",
                "profit_factor": "Profit Factor",
                "min_dd": "Min Max-Drawdown (DD terkecil)",
            }[x],
            key="opt_obj"
        )
        max_combos = st.slider("Max kombinasi diuji", 12, 100, 48, 4, key="max_combos")
        run_opt = st.button("🚀 Jalankan Optimasi", key="run_opt")

        if run_opt:
            with st.spinner("Grid search berjalan..."):
                df_raw = df[['Open', 'High', 'Low', 'Close', 'Volume']].copy()
                if opt_mode == "rsi_only":
                    opt_df = optimize_rsi_only(
                        df_raw, initial_capital, fee_pct,
                        position_size_pct, sizing_mode,
                        macd_fast, macd_slow, macd_signal,
                        stop_loss_pct, take_profit_pct, trailing_stop_pct,
                        objective=opt_obj,
                    )
                else:
                    opt_df = optimize_hyperparams(
                        df_raw, initial_capital, fee_pct,
                        position_size_pct, sizing_mode,
                        rsi_ob, rsi_os, macd_fast, macd_slow, macd_signal,
                        objective=opt_obj, max_combos=max_combos,
                        optimize_rsi_levels=True,
                    )
            if len(opt_df) == 0:
                st.warning("Tidak ada hasil optimasi.")
            else:
                st.success(f"Selesai — {len(opt_df)} kombinasi. Ranking by **{opt_obj}**:")
                st.dataframe(opt_df.head(20), use_container_width=True, hide_index=True)

                best = opt_df.iloc[0]
                st.markdown(
                    f"**Best RSI:** period=**{int(best['RSI Period'])}** | "
                    f"OB/OS=**{best['RSI OB']}/{best['RSI OS']}** | "
                    f"SL={best['SL %']}% | TP={best['TP %']}% | Trail={best['Trail %']}% → "
                    f"Return {best['Return %']}% | Sharpe {best['Sharpe']} | "
                    f"**Max DD {best['Max DD %']}%** | WR {best['Win Rate %']}% | "
                    f"Trades {int(best['Trades'])}"
                )
                st.info(
                    "Salin parameter terbaik ke sidebar (RSI Period, Jenuh Beli/Jual, SL/TP), "
                    "lalu jalankan backtest ulang. Cek juga kolom **Max DD %**."
                )

                # scatter Return vs Max DD
                fig_opt = go.Figure()
                fig_opt.add_trace(go.Scatter(
                    x=opt_df['Max DD %'], y=opt_df['Return %'],
                    mode='markers',
                    marker=dict(
                        size=10,
                        color=opt_df['Sharpe'],
                        colorscale='Viridis',
                        showscale=True,
                        colorbar=dict(title="Sharpe")
                    ),
                    text=[
                        f"RSI{r} OB{ob}/{os_} SL{s} TP{t}"
                        for r, ob, os_, s, t in zip(
                            opt_df['RSI Period'], opt_df['RSI OB'], opt_df['RSI OS'],
                            opt_df['SL %'], opt_df['TP %']
                        )
                    ],
                    hovertemplate="%{text}<br>MaxDD=%{x:.1f}% Return=%{y:.1f}%<extra></extra>",
                    name="Combos"
                ))
                fig_opt.update_layout(
                    height=400, template="plotly_dark",
                    xaxis_title="Max Drawdown % (kiri = DD lebih kecil)",
                    yaxis_title="Return %",
                    title="Return vs Max Drawdown (warna = Sharpe)"
                )
                st.plotly_chart(fig_opt, use_container_width=True)

                csv_opt = df_to_csv_bytes(opt_df)
                st.download_button(
                    "⬇️ Download Hasil Optimasi (CSV)",
                    data=csv_opt,
                    file_name=f"optimize_{symbol.replace('/', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                )

    # === Walk-Forward Optimization ===
    st.markdown("### 🔄 Walk-Forward Optimization")
    with st.expander("Jalankan Walk-Forward (IS optimize → OOS validate)", expanded=False):
        st.caption(
            "Data dibagi menjadi beberapa fold berurutan. Tiap fold: optimasi parameter di "
            "**in-sample (train)**, lalu diuji di **out-of-sample (test)** tanpa re-optimasi. "
            "Ini mengurangi overfitting dibanding optimasi full-sample."
        )
        wf_folds = st.slider("Jumlah fold", 2, 6, 4, key="wf_folds")
        wf_train = st.slider("Rasio train per fold", 0.5, 0.85, 0.70, 0.05, key="wf_train")
        wf_obj = st.selectbox(
            "Objektif (in-sample)",
            ["sharpe", "return", "calmar", "profit_factor"],
            format_func=lambda x: {
                "sharpe": "Sharpe Ratio", "return": "Total Return %",
                "calmar": "Calmar", "profit_factor": "Profit Factor"
            }[x],
            key="wf_obj"
        )
        wf_combos = st.slider("Max kombinasi per fold", 8, 40, 20, 4, key="wf_combos")
        run_wf = st.button("🚀 Jalankan Walk-Forward", key="run_wf")

        if run_wf:
            with st.spinner("Walk-forward berjalan (bisa beberapa menit)..."):
                df_raw = df[['Open', 'High', 'Low', 'Close', 'Volume']].copy()
                folds_df, summary = walk_forward_optimize(
                    df_raw, initial_capital, fee_pct,
                    position_size_pct, sizing_mode,
                    rsi_ob, rsi_os, macd_fast, macd_slow, macd_signal,
                    n_folds=wf_folds, train_ratio=wf_train,
                    objective=wf_obj, max_combos=wf_combos,
                )
            if len(folds_df) == 0:
                st.warning("Data terlalu pendek untuk walk-forward. Perpanjang periode historis.")
            else:
                st.markdown("**Opsi 3 — Akurasi Out-of-Sample (Walk-Forward)**")
                if len(summary) > 0:
                    s = summary.iloc[0]
                    w1, w2, w3, w4 = st.columns(4)
                    w1.metric("Avg OOS Return", f"{s.get('Avg OOS Return %', 0)}%")
                    w2.metric("Avg OOS Sharpe", f"{s.get('Avg OOS Sharpe', 0)}")
                    w3.metric("Fold OOS positif", f"{s.get('OOS Win Folds', 0)}/{s.get('Folds', 0)}")
                    w4.metric("% fold untung (OOS)", f"{s.get('OOS Positive Rate %', 0)}%")
                    st.dataframe(summary, use_container_width=True, hide_index=True)
                st.markdown("**Detail per Fold (IS = train, OOS = test belum dioptimasi ulang)**")
                st.dataframe(folds_df, use_container_width=True, hide_index=True)
                st.warning(
                    "Metrik OOS = uji pada data yang **tidak** dipakai optimasi parameter di fold itu. "
                    "Ini lebih jujur daripada Win Rate full-sample, tetapi tetap bukan jaminan live trading."
                )

                # Chart OOS return per fold
                if folds_df['OOS Return %'].notna().any():
                    fig_wf = go.Figure()
                    colors_wf = [
                        '#00d4aa' if (v is not None and v >= 0) else '#ff4d4d'
                        for v in folds_df['OOS Return %']
                    ]
                    fig_wf.add_trace(go.Bar(
                        x=[f"Fold {i}" for i in folds_df['Fold']],
                        y=folds_df['OOS Return %'],
                        marker_color=colors_wf,
                        name="OOS Return %"
                    ))
                    fig_wf.add_trace(go.Scatter(
                        x=[f"Fold {i}" for i in folds_df['Fold']],
                        y=folds_df['IS Return %'],
                        mode="lines+markers",
                        name="IS Return %",
                        line=dict(color="orange", dash="dot")
                    ))
                    fig_wf.update_layout(
                        height=350, template="plotly_dark",
                        title="In-Sample vs Out-of-Sample Return per Fold",
                        yaxis_title="Return %"
                    )
                    st.plotly_chart(fig_wf, use_container_width=True)

                st.info(
                    "Jika **OOS** jauh lebih buruk dari **IS**, parameter overfit ke data training. "
                    "Pilih parameter yang stabil di beberapa fold, bukan hanya fold terbaik."
                )
                csv_wf = df_to_csv_bytes(folds_df)
                st.download_button(
                    "⬇️ Download Walk-Forward Results (CSV)",
                    data=csv_wf,
                    file_name=f"walkforward_{symbol.replace('/', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                )

    # Monthly returns
    st.markdown("### 📅 Monthly Returns")
    if bt['monthly'] is not None and len(bt['monthly']) > 0:
        monthly_df = bt['monthly'].copy()
        st.dataframe(monthly_df, use_container_width=True, hide_index=True)

        # Bar chart monthly
        fig_m = go.Figure()
        colors_m = ['#00d4aa' if v >= 0 else '#ff4d4d' for v in monthly_df['Return %']]
        fig_m.add_trace(go.Bar(
            x=monthly_df['Month'], y=monthly_df['Return %'],
            marker_color=colors_m, name='Return %'
        ))
        fig_m.update_layout(
            height=300, template="plotly_dark",
            yaxis_title="Return %", xaxis_title="Bulan",
            title="Return Bulanan (%)"
        )
        st.plotly_chart(fig_m, use_container_width=True)
    else:
        st.info("Belum ada data monthly (periode terlalu pendek).")

    # Trade table
    st.markdown("### 📋 Riwayat Trade")
    if bt['trade_pairs']:
        pairs_df = pd.DataFrame(bt['trade_pairs'])
        pairs_df['entry_time'] = pairs_df['entry_time'].astype(str)
        pairs_df['exit_time'] = pairs_df['exit_time'].astype(str)
        for col in ['entry_price', 'exit_price', 'unit', 'highest_price']:
            if col in pairs_df.columns:
                pairs_df[col] = pairs_df[col].round(4)
        for col in ['gross_pnl', 'fee_cost', 'net_pnl']:
            pairs_df[col] = pairs_df[col].round(0)
        pairs_df['pnl_pct'] = pairs_df['pnl_pct'].round(2)
        display_df = pairs_df.rename(columns={
            'entry_time': 'Entry Time', 'exit_time': 'Exit Time',
            'entry_price': 'Entry', 'exit_price': 'Exit',
            'unit': 'Unit', 'duration_days': 'Durasi (hari)',
            'gross_pnl': 'Gross PnL', 'fee_cost': 'Fee',
            'net_pnl': 'Net PnL', 'pnl_pct': 'PnL %',
            'result': 'Hasil', 'exit_type': 'Exit Type',
            'highest_price': 'Highest'
        })

        def color_result(val):
            if val == 'WIN':
                return 'background-color: #0a4d2c; color: #7CFC00'
            if val == 'LOSS':
                return 'background-color: #4d0a0a; color: #ff6b6b'
            return ''

        try:
            styled = display_df.style.map(color_result, subset=['Hasil'])
            st.dataframe(styled, use_container_width=True, hide_index=True)
        except Exception:
            st.dataframe(display_df, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada trade.")
        display_df = pd.DataFrame()

    # Export CSV
    st.markdown("### 💾 Export CSV")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        if bt['trade_pairs']:
            csv_trades = df_to_csv_bytes(display_df)
            st.download_button(
                "⬇️ Download Trade History",
                data=csv_trades,
                file_name=f"trades_{symbol.replace('/', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    with col_b:
        if bt['monthly'] is not None and len(bt['monthly']) > 0:
            csv_m = df_to_csv_bytes(bt['monthly'])
            st.download_button(
                "⬇️ Download Monthly Returns",
                data=csv_m,
                file_name=f"monthly_{symbol.replace('/', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    with col_c:
        eq_export = bt['equity'].reset_index()
        eq_export.columns = ['waktu', 'equity']
        eq_export['waktu'] = eq_export['waktu'].astype(str)
        csv_eq = df_to_csv_bytes(eq_export)
        st.download_button(
            "⬇️ Download Equity Curve",
            data=csv_eq,
            file_name=f"equity_{symbol.replace('/', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )

    # Sinyal terbaru
    st.subheader("🔔 Sinyal Terbaru")
    cols_show = ['Close', 'RSI', 'MACD', 'Signal', 'Signal_Type']
    extra = []
    if 'Vol_Ratio' in df.columns:
        cols_show.append('Vol_Ratio')
        extra.append('Vol Ratio')
    if 'Signal_Raw' in df.columns:
        cols_show.append('Signal_Raw')
        extra.append('Raw')
    last_rows = df[cols_show].tail(10).copy()
    last_rows['RSI'] = last_rows['RSI'].round(2)
    last_rows['MACD'] = last_rows['MACD'].round(4)
    last_rows['Signal'] = last_rows['Signal'].round(4)
    if 'Vol_Ratio' in last_rows.columns:
        last_rows['Vol_Ratio'] = last_rows['Vol_Ratio'].round(2)
    last_rows = last_rows.reset_index()
    last_rows.columns = ['Waktu', 'Close', 'RSI', 'MACD', 'Signal Line', 'Sinyal'] + extra
    st.dataframe(last_rows, use_container_width=True, hide_index=True)

    last_signal = df['Signal_Type'].iloc[-1]
    last_rsi = df['RSI'].iloc[-1]
    last_macd = df['MACD'].iloc[-1]
    last_sig = df['Signal'].iloc[-1]
    last_price = float(df['Close'].iloc[-1])

    if last_signal == 'BUY':
        st.success(f"**BUY** 🟢 | RSI={last_rsi:.1f} | MACD={last_macd:.4f} > Signal={last_sig:.4f}")
    elif last_signal == 'SELL':
        st.error(f"**SELL** 🔴 | RSI={last_rsi:.1f} | MACD={last_macd:.4f} < Signal={last_sig:.4f}")
    else:
        st.warning(f"**HOLD** ⚪ | RSI={last_rsi:.1f} | MACD={last_macd:.4f}")

    st.session_state['last_signal'] = last_signal
    st.session_state['last_price'] = last_price
    st.session_state['last_rsi'] = last_rsi
    st.session_state['symbol'] = symbol

with tab2:
    st.subheader("📱 Telegram · ✉️ Email · 💬 Discord")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("### Telegram")
        st.caption("@BotFather → Token · getUpdates → Chat ID")
        if st.button("🔔 Test Telegram"):
            if not tg_token or not tg_chat:
                st.error("Isi Token & Chat ID di sidebar.")
            else:
                ok = kirim_telegram(
                    tg_token, tg_chat,
                    f"✅ Test OK — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                )
                st.success("Telegram OK") if ok else st.error("Gagal Telegram")
    with c2:
        st.markdown("### Email")
        st.caption("SMTP + App Password")
        if st.button("✉️ Test Email"):
            ok, msg = kirim_email(
                email_host, int(email_port), email_from, email_pass, email_to,
                subject="[Test] Auto Trading Bot",
                body=f"Test email berhasil.\nWaktu: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                use_tls=email_tls,
            )
            st.success(msg) if ok else st.error(msg)
    with c3:
        st.markdown("### Discord")
        st.caption("Incoming Webhook URL")
        if st.button("💬 Test Discord"):
            ok, msg = kirim_discord(
                discord_webhook,
                f"✅ Test Discord OK — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                username=discord_name or "Trading Bot",
            )
            st.success(msg) if ok else st.error(msg)

    st.markdown("---")
    st.markdown("### Kirim sinyal terakhir (setelah analisa)")
    if 'last_signal' not in st.session_state:
        st.info("Jalankan analisa dulu di tab Analisa & Backtest.")
    else:
        sig = st.session_state['last_signal']
        pesan = (
            f"{'🟢 BUY' if sig == 'BUY' else ('🔴 SELL' if sig == 'SELL' else '⚪ HOLD')}\n"
            f"{st.session_state.get('symbol', symbol)} @ {st.session_state.get('last_price', 0):,.2f}\n"
            f"RSI: {st.session_state.get('last_rsi', 0):.1f}\n"
            f"SL {stop_loss_pct*100:.1f}% | TP {take_profit_pct*100:.1f}% | "
            f"Trail {trailing_stop_pct*100:.1f}%\n"
            f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        st.code(pesan)

        if kirim_tg and tg_token and tg_chat and sig in ('BUY', 'SELL'):
            if kirim_telegram(tg_token, tg_chat, pesan):
                st.success(f"Telegram: {sig} terkirim.")
            else:
                st.warning("Telegram: gagal kirim.")

        if kirim_email_flag and sig in ('BUY', 'SELL'):
            ok, msg = kirim_email(
                email_host, int(email_port), email_from, email_pass, email_to,
                subject=f"[Signal {sig}] {st.session_state.get('symbol', symbol)}",
                body=pesan,
                use_tls=email_tls,
            )
            st.success(f"Email: {msg}") if ok else st.warning(f"Email: {msg}")

        if kirim_discord_flag and sig in ('BUY', 'SELL'):
            ok, msg = kirim_discord(
                discord_webhook, pesan, username=discord_name or "Trading Bot"
            )
            st.success(f"Discord: {msg}") if ok else st.warning(f"Discord: {msg}")

        if sig == 'HOLD':
            st.caption("Sinyal HOLD — notifikasi otomatis hanya untuk BUY/SELL.")

    st.markdown("---")
    st.markdown("### 🔐 Instruksi App Password (Gmail)")
    st.markdown("""
1. Buka [Google Account → Security](https://myaccount.google.com/security)
2. Aktifkan **2-Step Verification** (wajib)
3. Cari **App passwords** (atau buka langsung: https://myaccount.google.com/apppasswords)
4. Pilih app **Mail**, device **Other** (isi nama: TradingBot) → **Generate**
5. Salin **16 karakter** (contoh: `abcd efgh ijkl mnop`) — spasi boleh dihapus
6. Paste ke sidebar **App Password** (bukan password login Gmail)
7. SMTP: host `smtp.gmail.com`, port **587**, centang **STARTTLS**

**Outlook:** account.microsoft.com → Security → Advanced → App passwords (jika tersedia).  
**Yahoo:** Account Security → Generate app password.
    """)

    st.markdown("### 📬 Konfigurasi SMTP (dipelajari singkat)")
    st.markdown("""
| Istilah | Arti |
|---------|------|
| **SMTP** | Protokol kirim email dari aplikasi ke server mail |
| **Host** | Alamat server (mis. `smtp.gmail.com`) |
| **Port 587 + STARTTLS** | Koneksi biasa lalu di-upgrade ke TLS (paling umum) |
| **Port 465 + SSL** | Langsung terenkripsi (di app ini: matikan STARTTLS, set port 465) |
| **Auth** | Login dengan email + password / App Password |
| **From / To** | Pengirim harus cocok dengan akun yang login |

**Preset di sidebar**

| Provider | Host | Port | TLS |
|----------|------|------|-----|
| Gmail | smtp.gmail.com | 587 | STARTTLS |
| Outlook | smtp.office365.com | 587 | STARTTLS |
| Yahoo | smtp.mail.yahoo.com | 587 | STARTTLS |
| Zoho | smtp.zoho.com | 587 | STARTTLS |

**Alur di app:** pilih provider → isi App Password → Test Email → centang kirim sinyal.

**Error umum**
- `Authentication failed` → masih pakai password biasa; ganti ke App Password
- `Connection refused` → port/host salah atau firewall memblokir 587
- Email masuk spam → cek folder spam; From harus sama dengan akun login
    """)

    st.markdown("### 💬 Setup Discord Webhook")
    st.markdown("""
1. Buka **Discord** → Server Anda → Channel teks (mis. `#signals`)
2. **Edit Channel** → **Integrations** → **Webhooks** → **New Webhook**
3. Nama webhook (opsional), salin **Webhook URL**
4. Paste di sidebar → **Test Discord**
5. Centang **Kirim notifikasi sinyal (Discord)**

URL berbentuk: `https://discord.com/api/webhooks/ID/TOKEN`  
Jangan bagikan URL ini — siapa pun yang punya bisa kirim pesan ke channel.
    """)

with tab3:
    st.subheader("🏦 Live Trading — Binance / Bybit")
    st.error("⚠️ Uang nyata = risiko tinggi. Gunakan Testnet dulu. API Key hanya izin Trade.")
    try:
        import ccxt
        st.success(f"ccxt {ccxt.__version__} tersedia.")
        has_ccxt = True
    except ImportError:
        st.warning("Install: `pip install ccxt`. Atau pakai `live_trader.py`.")
        has_ccxt = False

    exchange_name = st.selectbox("Exchange", ["binance", "bybit", "binanceusdm"])
    use_testnet = st.checkbox("Testnet", value=True)
    api_key = st.text_input("API Key", type="password")
    api_secret = st.text_input("API Secret", type="password")
    trade_symbol = st.text_input("Symbol", value="BTC/USDT")

    if st.button("🔌 Test Koneksi"):
        if not has_ccxt:
            st.error("Install ccxt dulu.")
        elif not api_key or not api_secret:
            st.error("Isi API Key & Secret.")
        else:
            try:
                klass = getattr(ccxt, exchange_name)
                ex = klass({'apiKey': api_key, 'secret': api_secret, 'enableRateLimit': True})
                if use_testnet:
                    ex.set_sandbox_mode(True)
                bal = ex.fetch_balance()
                st.success(f"OK — {exchange_name} {'TESTNET' if use_testnet else 'LIVE'}")
                non_zero = {k: v for k, v in bal.get('total', {}).items() if v and float(v) > 0}
                st.json(non_zero or {"info": "kosong"})
            except Exception as e:
                st.error(str(e))

    st.info("Untuk bot 24/7: edit & jalankan `live_trader.py` (sudah ada TP/SL/trailing di versi Streamlit; sesuaikan script live jika perlu).")

st.markdown("---\n⚠️ Backtest ≠ jaminan profit. Gunakan risk management.")
