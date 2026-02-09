import streamlit as st
import numpy as np
from scipy.stats import norm
import pandas as pd

# --- Black-Scholes 計算函數 ---
def black_scholes(S, K, T, r, sigma, option_type="call"):
    """
    S: 當前股價, K: 履約價, T: 到期時間(年), r: 無風險利率, sigma: 波動率
    """
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    if option_type == "call":
        price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    else:
        price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    return price

# --- UI 介面設計 ---
st.set_page_config(page_title="美股選擇權定價模型", layout="wide")
st.title("📊 美股選擇權 Black-Scholes 定價計算機")

with st.sidebar:
    st.header("輸入參數")
    S = st.number_input("當前股價 (S)", value=150.0)
    K = st.number_input("履約價 (K)", value=155.0)
    T_days = st.slider("距離到期日 (天數)", min_value=1, max_value=365, value=30)
    r = st.number_input("無風險利率 (r, 例如 0.04 表示 4%)", value=0.04)
    sigma = st.number_input("預期波動率 (σ, 例如 0.25 表示 25%)", value=0.25)
    
    market_price = st.number_input("當前市場報價 (選填，用於比較)", value=0.0)

# 轉換時間單位為年
T = T_days / 365

# --- 計算結果 ---
call_price = black_scholes(S, K, T, r, sigma, "call")
put_price = black_scholes(S, K, T, r, sigma, "put")

col1, col2 = st.columns(2)

with col1:
    st.metric("認購期權 (Call) 理論價", f"${call_price:.2f}")
    if market_price > 0:
        diff = market_price - call_price
        status = "高估 (Overvalued)" if diff > 0 else "低估 (Undervalued)"
        st.write(f"市場建議：目前價格相對於理論價 **{status}**")

with col2:
    st.metric("認售期權 (Put) 理論價", f"${put_price:.2f}")

# --- 敏感度分析 (Greeks 表格) ---
st.subheader("📈 價格分析表 (不同波動率下的建議價格)")
vol_range = np.linspace(sigma * 0.5, sigma * 1.5, 5)
analysis_data = {
    "波動率 (Volatility)": [f"{v*100:.1f}%" for v in vol_range],
    "Call 建議價": [f"${black_scholes(S, K, T, r, v, 'call'):.2f}" for v in vol_range],
    "Put 建議價": [f"${black_scholes(S, K, T, r, v, 'put'):.2f}" for v in vol_range]
}
st.table(pd.DataFrame(analysis_data))

st.info("💡 提示：Black-Scholes 模型主要適用於歐式選擇權。美股個股選擇權多為美式，但在不考慮提前行權與配息的情況下，此價格具有極高參考價值。")
