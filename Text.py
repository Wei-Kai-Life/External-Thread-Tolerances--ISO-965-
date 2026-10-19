import streamlit as st
import math

# 設定網頁標題與佈局
st.set_page_config(page_title="ISO 965 外螺紋與 M 值智慧計算系統", page_icon="⚙️", layout="centered")

st.title("⚙️ ISO 965 (6g) 外螺紋與 M 值智慧計算系統")
st.markdown("專為品保與機械加工設計的公差與 M 值檢驗工具。")
st.markdown("---")

# 內建精準標準粗牙數據庫
coarse_data = {
    "M1": (1.000, 0.933, 0.838, 0.785, 0.25), "M1.1": (1.100, 1.033, 0.938, 0.885, 0.25),
    "M1.2": (1.200, 1.133, 1.038, 0.985, 0.25), "M1.4": (1.400, 1.325, 1.205, 1.149, 0.3),
    "M1.6": (1.581, 1.496, 1.354, 1.291, 0.35), "M1.8": (1.781, 1.696, 1.554, 1.491, 0.35),
    "M2": (1.981, 1.886, 1.721, 1.654, 0.4), "M2.2": (2.180, 2.080, 1.888, 1.817, 0.45),
    "M2.5": (2.480, 2.380, 2.118, 2.117, 0.45), "M3": (2.980, 2.874, 2.655, 2.580, 0.5),
    "M3.5": (3.479, 3.354, 3.089, 3.004, 0.6), "M4": (3.978, 3.838, 3.523, 3.433, 0.7),
    "M5": (4.976, 4.826, 4.456, 4.361, 0.8), "M6": (5.974, 5.794, 5.324, 5.212, 1.0),
    "M7": (6.974, 6.794, 6.324, 6.212, 1.0), "M8": (7.972, 7.760, 7.160, 7.042, 1.25),
    "M10": (9.968, 9.732, 8.994, 8.862, 1.5), "M12": (11.966, 11.701, 10.829, 10.679, 1.75),
    "M14": (13.962, 13.682, 12.663, 12.503, 2.0), "M16": (15.962, 15.682, 14.663, 14.503, 2.0),
    "M18": (17.958, 17.623, 16.334, 16.164, 2.5), "M20": (19.958, 19.623, 18.334, 18.164, 2.5),
    "M22": (21.958, 21.623, 20.334, 20.164, 2.5), "M24": (23.952, 23.577, 22.003, 21.803, 3.0),
    "M27": (26.952, 26.577, 25.003, 24.803, 3.0), "M30": (29.947, 29.522, 27.674, 27.462, 3.5),
    "M33": (32.947, 32.522, 30.674, 30.462, 3.5), "M36": (35.940, 35.465, 33.342, 33.118, 4.0),
    "M39": (38.940, 38.465, 36.342, 36.118, 4.0)
}

# 細牙標準公差表資料庫
fine_data = {
    "M8X1": (7.974, 7.794, 7.324, 7.212, 1.0), "M10X1.25": (9.972, 9.760, 9.160, 9.042, 1.25),
    "M12X1.25": (11.972, 11.760, 11.160, 11.028, 1.25), "M14X1.5": (13.968, 13.732, 12.994, 12.854, 1.5),
    "M16X1.5": (15.968, 15.732, 14.994, 14.854, 1.5), "M18X1.5": (17.968, 17.732, 16.994, 16.854, 1.5),
    "M20X1.5": (19.968, 19.732, 18.994, 18.854, 1.5), "M22X1.5": (21.968, 21.732, 20.994, 20.854, 1.5),
    "M24X2": (23.962, 23.682, 22.663, 22.493, 2.0), "M27X2": (26.962, 26.682, 25.663, 25.493, 2.0),
    "M30X2": (29.962, 29.682, 28.663, 28.493, 2.0), "M33X2": (32.962, 32.682, 31.663, 31.493, 2.0),
    "M36X3": (35.952, 35.577, 34.003, 33.803, 3.0), "M39X3": (38.952, 38.577, 37.003, 36.803, 3.0)
}

# 1. 輸入介面
d_input_raw = st.text_input("請輸入公稱直徑 (例如輸入 10，或輸入特殊尺寸如 9, 21)：", value="10")
choice = st.radio("請選擇牙別類型：", ["粗牙 (Standard Coarse)", "細牙 (Fine)"], horizontal=True)

p_input = ""
if "細牙" in choice:
    p_input = st.text_input("請輸入此細牙的螺距 P (mm)：", value="1.25")

# 點擊按鈕後進行計算並將結果存入 session_state
if st.button("🚀 開始計算公差與 M 值"):
    try:
        d_input = d_input_raw.strip().upper()
        if not d_input.startswith('M'):
            base_name = f"M{d_input}"
            d_val = float(d_input)
        else:
            base_name = d_input
            d_val = float(d_input[1:])
            
        d_max, d_min, d2_max, d2_min, p = None, None, None, None, None
        thread_name = ""
        is_from_table = True
        
        if "粗牙" in choice:
            thread_name = base_name
            if thread_name in coarse_data:
                d_max, d_min, d2_max, d2_min, p = coarse_data[thread_name]
            else:
                is_from_table = False
                default_coarse_p = {12: 1.75, 14: 2.0, 16: 2.0, 18: 2.5, 20: 2.5, 21: 2.5, 22: 2.5, 24: 3.0}
                p = default_coarse_p.get(int(d_val), 1.5)
                es = -(0.015 + 0.011 * p)
                d_max = d_val + es
                td = 0.125 * (p ** 0.5) * (d_val ** (1/3))
                d_min = d_max - td
                d2_basic = d_val - 0.649519 * p
                d2_max = d2_basic + es
                td2 = 0.1 * p
                d2_min = d2_max - td2
        else: # 細牙
            p = float(p_input)
            thread_name = f"{base_name}X{p_input}".upper()
            if thread_name in fine_data:
                d_max, d_min, d2_max, d2_min, _ = fine_data[thread_name]
            else:
                is_from_table = False
                es = -(0.015 + 0.011 * p)
                d_max = d_val + es
                td = 0.125 * (p ** 0.5) * (d_val ** (1/3))
                d_min = d_max - td
                d2_basic = d_val - 0.649519 * p
                d2_max = d2_basic + es
                td2 = 0.1 * p
                d2_min = d2_max - td2

        # 將計算結果保存到 session_state 中，避免調整鋼針時被清空
        st.session_state['calculated'] = True
        st.session_state['thread_name'] = thread_name
        st.session_state['is_from_table'] = is_from_table
        st.session_state['d_max'] = d_max
        st.session_state['d_min'] = d_min
        st.session_state['d2_max'] = d2_max
        st.session_state['d2_min'] = d2_min
        st.session_state['p'] = p

    except Exception as e:
        st.error(f"❌ 發生錯誤：{e}")

# 如果已經計算過，直接從 session_state 渲染畫面（調整鋼針時不會整個頁面重置）
if st.session_state.get('calculated', False):
    thread_name = st.session_state['thread_name']
    is_from_table = st.session_state['is_from_table']
    d_max = st.session_state['d_max']
    d_min = st.session_state['d_min']
    d2_max = st.session_state['d2_max']
    d2_min = st.session_state['d2_min']
    p = st.session_state['p']

    st.markdown("---")
    source_tag = "✅ 官方標準表資料" if is_from_table else "⚙️ ISO 965 公式計算值"
    st.success(f"查詢目標：【{thread_name}】 ({source_tag})")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 📏 外徑 (大直徑) 極限尺寸")
        st.metric(label="大直徑上限 (d_max)", value=f"{d_max:.3f} mm")
        st.metric(label="大直徑下限 (d_min)", value=f"{d_min:.3f} mm")
        
    with col2:
        st.markdown("### 📐 節徑極限尺寸")
        st.metric(label="節徑上限 (d2_max)", value=f"{d2_max:.3f} mm")
        st.metric(label="節徑下限 (d2_min)", value=f"{d2_min:.3f} mm")
    
    st.markdown("---")
    dw_best = 0.57735 * p
    dw_min_safe = 0.55 * p
    dw_max_safe = 0.67 * p
    
    st.markdown(f"### 📌 三線規鋼針建議 (螺距 P = {p} mm)")
    st.info(f"💡 最佳理想鋼針直徑：**{dw_best:.3f} mm**\n\n🛡️ 安全容許鋼針區間：**{dw_min_safe:.3f} mm ~ {dw_max_safe:.3f} mm**")
    
    # 調整鋼針數值時，只會即時更新下方的 M 值，畫面流暢不跳動
    dw_user = st.number_input("請輸入你手邊準備使用的鋼針直徑 (mm)：", value=round(dw_best, 3), step=0.001, format="%.3f")
    
    if dw_user < dw_min_safe or dw_user > dw_max_safe:
        st.warning(f"⚠️ 警告：你輸入的 {dw_user} mm 鋼針不在安全區間內！")
    else:
        st.success(f"✅ 檢查通過：{dw_user} mm 鋼針符合安全使用範圍。")
        
    m_max = d2_max + (3 * dw_user) - (0.866025 * p)
    m_min = d2_min + (3 * dw_user) - (0.866025 * p)
    
    st.markdown("---")
    st.markdown(f"### 🎯 M 值檢驗合格範圍 (使用 {dw_user} mm 鋼針)")
    col3, col4 = st.columns(2)
    with col3:
        st.metric(label="M 值上限 (M_max)", value=f"{m_max:.3f} mm")
    with col4:
        st.metric(label="M 值下限 (M_min)", value=f"{m_min:.3f} mm")
        
    st.markdown("---")
    st.success(f"🎯 **結論**：用分厘卡配合 **{dw_user} mm** 鋼針量測，讀數必須落在 **【{m_min:.3f} ~ {m_max:.3f} mm】** 之間才算合格！")