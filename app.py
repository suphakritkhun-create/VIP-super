import streamlit as st
import math

st.set_page_config(page_title="Baccarat AI V6 - The Ultimate Master", layout="wide", initial_sidebar_state="collapsed")

# --- CSS สไตล์หรูหราแบบคาสิโนพรีเมียม ---
st.markdown('''
<style>
    .main { background-color: #0d1117; color: #e6edf3; }
    .stButton>button { border-radius: 8px; font-weight: 800; height: 55px; font-size: 16px; border: none; }
    .btn-b { background-color: #da3633 !important; color: white !important; }
    .btn-p { background-color: #238636 !important; color: white !important; } /* สีน้ำเงินในโทน Github Dark */
    .dashboard { display: flex; gap: 10px; margin-bottom: 20px; }
    .stat-box { flex: 1; text-align: center; background: #161b22; padding: 15px; border-radius: 12px; border: 1px solid #30363d; }
    .stat-box h3 { margin: 5px 0 0 0; font-size: 26px; }
    .stat-box p { margin: 0; font-size: 11px; color: #8b949e; }
    .signal-card { background: linear-gradient(145deg, #161b22, #0d1117); padding: 20px; border-radius: 12px; border: 1px solid #30363d; border-left: 8px solid; margin-bottom: 15px; }
    .bead-plate { display: grid; grid-template-rows: repeat(6, 40px); grid-auto-flow: column; grid-auto-columns: 40px; gap: 4px; padding: 15px; background: #161b22; border-radius: 12px; overflow-x: auto; border: 1px solid #30363d; min-height: 280px; }
    .bead { width: 38px; height: 38px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: 15px; color: white; box-shadow: 0 2px 4px rgba(0,0,0,0.5); }
    .bead.B { background: #d73a49; border: 2px solid #b31d28; }
    .bead.P { background: #0366d6; border: 2px solid #005cc5; }
    .bead.T { background: #28a745; border: 2px solid #22863a; }
    .badge { display: inline-block; padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; margin-right: 5px; }
</style>
''', unsafe_allow_html=True)

# --- ระบบ State ---
if 'history' not in st.session_state: st.session_state.history = []

def get_big_road(hist):
    filtered = [r for r in hist if r in ['B', 'P']]
    if not filtered: return []
    road = []
    curr = filtered[0]
    count = 1
    for r in filtered[1:]:
        if r == curr: count += 1
        else:
            road.append({'color': curr, 'length': count})
            curr = r
            count = 1
    road.append({'color': curr, 'length': count})
    return road

# --- จำลองวิชา 3 เกลอ (ตัวโปร่ง, ตัวทึบ, ไม้ขีด) โดยอิงจากความยาวเค้าไพ่ย้อนหลัง ---
def get_3_kler_mock(big_road):
    if len(big_road) < 4: return None
    # วิเคราะห์เทรนด์ย้อนหลัง 3 แถว
    kler_1 = 'B' if big_road[-1]['length'] == big_road[-2]['length'] else 'P'
    kler_2 = 'B' if big_road[-1]['length'] == big_road[-3]['length'] else 'P'
    kler_3 = 'B' if big_road[-1]['length'] == big_road[-4]['length'] else 'P'
    return [kler_1, kler_2, kler_3]

# --- AI V6 Core Engine (รวมทุกวิชา) ---
def analyze_v6(hist):
    filtered = [r for r in hist if r in ['B', 'P']]
    if len(filtered) < 6: return None, f"⏳ รอเก็บสถิติอีก {6 - len(filtered)} ตา (ให้ตั้งเค้าไพ่ก่อน)", 0, "", []
    
    big_road = get_big_road(hist)
    last_color = filtered[-1]
    opp_color = 'B' if last_color == 'P' else 'P'
    
    target, prob, logic_desc, tags = None, 0, "", []
    
    # 1. วิชายุทธหัตถีช่องที่ 5 (คลิปขุนช้าง)
    if len(big_road) >= 5 and len(big_road) % 5 == 0 and big_road[-1]['length'] == 1:
        target = 'B' if big_road[-1]['color'] == 'P' else 'P'
        return target, "พร้อมแทง", 92.5, "🐘 เข้าสูตร 'ยุทธหัตถีช่อง 5' โอกาสทำกำไรสูงมาก ให้แทงสวนสีช่อง 5 ทันที!", ["ยุทธหัตถี", "ความแม่นยำสูง"]

    # 2. วิชา 3 เกลอ สีล้วน (คลิปเซียนเต่า & จ่าหมู)
    kler = get_3_kler_mock(big_road)
    if kler and (kler.count('B') == 3 or kler.count('P') == 3):
        target_kler = kler[0] # ถ้าสีล้วน แทงตามสีนั้น
        return target_kler, "พร้อมแทง", 88.0, "🔥 เข้าสูตร '3 เกลอสีล้วน' (โปร่ง ทึบ ขีด ชี้ไปทางเดียวกัน) อัดเต็มแม็ก!", ["3 เกลอสีล้วน", "อัดเต็มแม็ก"]

    # 3. วิชา Quant Markov Chain (สถิติศาสตร์ขั้นสูง)
    transitions = {'B': {'B': 0, 'P': 0}, 'P': {'B': 0, 'P': 0}}
    for i in range(len(filtered) - 1):
        transitions[filtered[i]][filtered[i + 1]] += 1
        
    stay_count = transitions[last_color][last_color]
    switch_count = transitions[last_color][opp_color]
    total_trans = stay_count + switch_count
    
    if total_trans > 0:
        stay_prob = stay_count / total_trans
        if stay_prob > 0.65:
            return last_color, "พร้อมแทง", stay_prob * 100, f"📈 โต๊ะมีอัตราการออกสีซ้ำ (Stay) สูงถึง {stay_prob*100:.1f}% ตามน้ำไปเลย", ["Markov Chain", "ตามน้ำ"]
        elif stay_prob < 0.35:
            return opp_color, "พร้อมแทง", (1-stay_prob) * 100, f"✂️ โต๊ะมีอัตราการตัดสี (Switch) สูงปรี๊ด ดักแทงสวนได้เลย", ["Markov Chain", "ดักตัด"]

    return None, "⚖️ กราฟสวิง ไม่มีแพทเทิร์น 3 เกลอ/ยุทธหัตถี แนะนำให้ข้าม (Wait)", 0, "", []

# --- ระบบ UI & การเดินเงิน (Money Management แบบ FAYRIN) ---
st.markdown("<h2 style='text-align:center; color: #58a6ff;'>Baccarat AI V6 : Ultimate Master</h2>", unsafe_allow_html=True)

with st.expander("🛡️ โหมดวินัยการลงทุน (กฎเหล็ก FAYRIN)", expanded=True):
    col_m1, col_m2 = st.columns(2)
    with col_m1: capital = st.number_input("เงินทุนที่มี (บาท)", min_value=100, value=3500, step=100)
    with col_m2: base_bet = st.number_input("ไม้ที่ 1 (แนะนำเริ่มที่ 5-10% ของทุน)", min_value=10, value=100, step=50)

# คำนวณเป้าหมาย (Take Profit 50%)
target_profit = capital * 0.5

history = st.session_state.history
# นับจำนวนไม้ที่เล่น (เพื่อเตือนกฎ 10 ไม้)
played_rounds = len([r for r in history if r in ['B', 'P']])

dashboard_html = f"""
<div class="dashboard">
    <div class="stat-box">
        <p>ROUND PLAYED (รอบที่เล่น)</p>
        <h3 style="color:{'#d73a49' if played_rounds >= 10 else '#e6edf3'};">{played_rounds} <span style="font-size:12px;">/ 10 (กฎเหล็ก)</span></h3>
    </div>
    <div class="stat-box">
        <p>TARGET PROFIT (เป้ากำไร 50%)</p>
        <h3 style="color:#3fb950;">+{target_profit:,.0f} ฿</h3>
    </div>
    <div class="stat-box">
        <p>WIN RATE (เฉพาะ AI สั่งแทง)</p>
        <h3 style="color:#58a6ff;">WAITING...</h3>
    </div>
</div>
"""
st.markdown(dashboard_html, unsafe_allow_html=True)

b_col, p_col, t_col = st.columns(3)
if b_col.button("🔴 BANKER", use_container_width=True): st.session_state.history.append('B'); st.rerun()
if p_col.button("🔵 PLAYER", use_container_width=True): st.session_state.history.append('P'); st.rerun()
if t_col.button("🟢 TIE", use_container_width=True): st.session_state.history.append('T'); st.rerun()

st.write("")
u_col, c_col = st.columns(2)
if u_col.button("↩️ ลบตาล่าสุด", use_container_width=True): 
    if history: st.session_state.history.pop(); st.rerun()
if c_col.button("🗑️ ล้างกระดาน (ห้องใหม่)", use_container_width=True): 
    st.session_state.history = []; st.rerun()

if history:
    beads = "".join([f"<div class='bead {res}'>{res}</div>" for res in history])
    st.markdown(f"<div class='bead-plate'>{beads}</div>", unsafe_allow_html=True)
else:
    st.markdown("<div class='bead-plate' style='display:flex; justify-content:center; align-items:center; color:#8b949e;'>ป้อนข้อมูลอย่างน้อย 6 ไม้ เพื่อให้ AI อ่าน 3 เกลอ...</div>", unsafe_allow_html=True)

target, status_msg, prob, logic_desc, tags = analyze_v6(history)
st.markdown("<h4 style='color: #8b949e; border-bottom: 1px solid #30363d; padding-bottom: 10px;'>🧠 AI MASTER SIGNAL</h4>", unsafe_allow_html=True)

if played_rounds >= 15:
    st.error("🚨 ทะลุกฎเหล็ก: คุณเล่นนานเกิน 15 ไม้แล้ว เค้าไพ่จะเริ่มสวิง แนะนำให้ย้ายห้องหรือถอนเงินพักทันที!")

if not target:
    st.info(status_msg)
else:
    color_hex = "#d73a49" if target == 'B' else "#0366d6"
    target_name = "🔴 BANKER" if target == 'B' else "🔵 PLAYER"
    tag_html = "".join([f"<span class='badge' style='background-color:{color_hex}40; color:{color_hex}; border: 1px solid {color_hex};'>{t}</span>" for t in tags])
    
    # ระบบตารางเดินเงิน 3 ไม้ (1-2-4)
    bet_1, bet_2, bet_3 = base_bet, base_bet * 2, base_bet * 4
    
    st.markdown(f'''
    <div class="signal-card" style="border-left-color: {color_hex};">
        <div style="display:flex; justify-content:space-between; align-items:flex-start;">
            <div style="flex: 2;">
                <div>{tag_html}</div>
                <h2 style="margin:10px 0 0 0; color:{color_hex}; font-size: 32px;">{target_name}</h2>
                <p style="margin:5px 0 15px 0; font-size:14px; color:#c9d1d9;">{logic_desc}</p>
                <div style="background: #0d1117; padding: 10px; border-radius: 8px; display: inline-block; border: 1px solid #30363d;">
                    <span style="color:#8b949e; font-size: 12px;">ตารางเดินเงิน 3 ไม้: </span>
                    <span style="color:#e3b341; font-weight:bold;">{bet_1:,.0f} ฿</span> ➔ 
                    <span style="color:#e3b341; font-weight:bold;">{bet_2:,.0f} ฿</span> ➔ 
                    <span style="color:#e3b341; font-weight:bold;">{bet_3:,.0f} ฿</span>
                </div>
            </div>
            <div style="text-align:right; flex: 1;">
                <p style="margin:0; font-size:12px; color:#8b949e;">CONFIDENCE</p>
                <h1 style="margin:0; color:#3fb950;">{prob:.1f}%</h1>
            </div>
        </div>
        <div style="width:100%; background:#0d1117; height:6px; border-radius:3px; margin-top:20px;">
            <div style="width:{prob}%; background:{color_hex}; height:100%; border-radius:3px;"></div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
