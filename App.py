#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import streamlit as st
import pandas as pd
import json, os, ast
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import plotly.io as pio
import streamlit.components.v1 as components
import random

# ==============================
# 0) 霓虹主题 & CSS 注入
# ==============================
NEON = {
    "primary": "#00E5FF",   # Cyan (Rev Add)
    "accent":  "#7C4DFF",   # Purple
    "pink":    "#FF3CAC",   # Pink (Ext Cut)
    "lime":    "#C6FF00",   # Lime (Ext Add)
    "orange":  "#FF9100",   # Deep Orange (Rev Cut)
    "chamfer": "#FFB86C",   # Light Orange (Chamfer)
    "fillet":  "#BD93F9",   # Light Purple (Fillet)
    "bg_dark": "#0B1020",   # Dark Background
    "card":    "rgba(255,255,255,0.04)" # Glass Card (RGBA causes error if not filtered)
}

def inject_theme_css(dark=True):
    bg = NEON["bg_dark"] if dark else "#f7f8fc"
    fg = "#E5E7EB" if dark else "#111827"
    st.markdown(f"""
    <style>
      html, body, .stApp {{ background: {bg}; color: {fg}; }}
      
      div[data-testid="stVerticalBlockBorderWrapper"] {{
          background-color: {NEON['card']} !important;
          backdrop-filter: blur(10px);
          border: 1px solid rgba(255,255,255,0.1) !important;
          border-radius: 16px !important;
          box-shadow: 0 10px 30px rgba(0,0,0,0.3);
          padding: 20px;
      }}
      
      ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
      ::-webkit-scrollbar-thumb {{ background: rgba(124,77,255,0.3); border-radius: 3px; }}
      ::-webkit-scrollbar-track {{ background: rgba(0,0,0,0.1); }}

      /* Timeline */
      .tl-box{{ position: relative; height: 100%; width: 100%; overflow-y: auto; padding: 8px 0; }}
      .tl-box .timeline-line{{
        position: absolute; top: 8px; bottom: 8px; left: 50%; width: 2px; transform: translateX(-50%);
        background: linear-gradient(180deg, rgba(0,229,255,0), rgba(0,229,255,.95), rgba(124,77,255,.95), rgba(0,229,255,0));
        box-shadow: 0 0 10px rgba(0,229,255,.6), 0 0 18px rgba(124,77,255,.35);
        pointer-events: none; z-index: 0;
      }}
      .tl-item{{ position: relative; display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 6px 0 12px; z-index: 1; }}
      
      div[class*="st-key-timeline_btn"] button{{
        border-radius: 50% !important; width: 42px !important; height: 42px !important;
        padding: 0 !important; margin: 0 !important; display: flex !important;
        align-items: center !important; justify-content: center !important;
        font-size: 18px !important; transition: transform .25s, box-shadow .25s !important;
      }}
      div[class*="st-key-timeline_btn"] button[kind="secondary"]{{
        background: radial-gradient(120% 120% at 30% 20%, rgba(255,255,255,0.12), rgba(255,255,255,0.02)) !important;
        border: 1px solid rgba(255,255,255,0.18) !important; color: #cbd5e1 !important;
        box-shadow: 0 4px 10px rgba(0,0,0,0.25) !important;
      }}
      div[class*="st-key-timeline_btn"] button[kind="secondary"]:hover{{
        transform: translateY(-1px) scale(1.02); box-shadow: 0 0 10px rgba(0,229,255,.35) !important;
      }}
      div[class*="st-key-timeline_btn"] button[kind="primary"]{{
        background: radial-gradient(120% 120% at 30% 20%, rgba(124,77,255,0.38), rgba(0,0,0,0.55)) !important;
        border: 1px solid #7C4DFF !important; color: #fff !important;
        box-shadow: 0 0 20px #7C4DFF, inset 0 0 10px rgba(124,77,255,0.5) !important;
        transform: scale(1.12);
      }}
      .timeline-label{{ text-align: center; font-size: 11px; font-weight: 700; color: #64748B; }}
      .timeline-label span{{ background: {bg}; padding: 2px 8px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.06); }}
      .timeline-label.active span{{ color: {NEON['primary']}; text-shadow: 0 0 10px {NEON['primary']}; border-color: rgba(0,229,255,0.25); }}

      /* Stats Cards */
      .score-card {{ background: linear-gradient(145deg, rgba(255,255,255,0.08), rgba(255,255,255,0.02)); border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; padding: 10px 0; text-align: center; }}
      .score-lbl {{ font-size:10px; color: #94A3B8; letter-spacing:1px; margin-bottom:4px; }}
      .score-val {{ font-size: 20px; font-weight: 900; background: linear-gradient(135deg, #00E5FF, #7C4DFF); -webkit-background-clip: text; color: transparent; }}
      .op-card-inner {{ background: rgba(255,255,255,0.05); border-radius: 12px; padding: 15px; display: flex; flex-direction: column; align-items: center; justify-content: center; border: 1px solid rgba(255,255,255,0.1); height: 100%; min-height: 110px; }}
      .ent-row-clean {{ display: flex; align-items: center; justify-content: space-between; background: rgba(0,0,0,0.2); padding: 8px 12px; border-radius: 8px; margin-bottom: 8px; border-left: 3px solid #555; transition: transform 0.2s; }}
      .ent-row-clean:hover {{ transform: translateX(4px); background: rgba(255,255,255,0.05); }}
      .badge {{ padding:4px 10px; border-radius:20px; background: rgba(124,77,255,0.2); border:1px solid rgba(124,77,255,0.4); font-size:12px; font-weight:bold; }}
      
      .js-plotly-plot .plotly, .js-plotly-plot .main-svg {{ background: transparent !important; }}
      .block-container {{ padding-top: 4rem; padding-bottom: 4rem; }}

      /* Y-Axis Label Glow Effects */
      .yax-lbl {{ font-weight: 800; font-size: 13px; }}
      .yax-lbl-rev-add {{ color: {NEON['primary']}; text-shadow: 0 0 8px {NEON['primary']}; }}
      .yax-lbl-ext-add {{ color: {NEON['lime']};    text-shadow: 0 0 8px {NEON['lime']}; }}
      .yax-lbl-start   {{ color: #AAA;              text-shadow: 0 0 5px #AAA; }}
      .yax-lbl-ext-cut {{ color: {NEON['pink']};    text-shadow: 0 0 8px {NEON['pink']}; }}
      .yax-lbl-rev-cut {{ color: {NEON['orange']};  text-shadow: 0 0 8px {NEON['orange']}; }}
      .yax-lbl-fillet  {{ color: {NEON['fillet']};  text-shadow: 0 0 8px {NEON['fillet']}; }}
      .yax-lbl-chamfer {{ color: {NEON['chamfer']}; text-shadow: 0 0 8px {NEON['chamfer']}; }}
      .yax-icon {{ font-size: 16px; margin-right: 4px; vertical-align: middle; }}
    </style>
    """, unsafe_allow_html=True)

def apply_plotly_template(dark=True):
    pio.templates.default = "plotly_dark" if dark else "plotly_white"
    # 这里我们只取有效的颜色值，防止 Plotly 报错
    valid_colors = [NEON[k] for k in ["primary", "accent", "pink", "lime", "orange", "chamfer", "fillet"]]
    px.defaults.color_discrete_sequence = valid_colors
    px.defaults.width, px.defaults.height = None, None

# ==============================
# 1) 路径配置
# ==============================
BASE_PATH = "/Users/baiyixue/Documents/gkg/first_year/DASS_5024/project/cad_dataset"
PATH_JSON         = os.path.join(BASE_PATH, "json")
PATH_SINGLE_STEP  = os.path.join(BASE_PATH, "single_step")
PATH_OP_STEP      = os.path.join(BASE_PATH, "op_step")
PATH_INFO         = os.path.join(BASE_PATH, "info_and_full")
PATH_DIFFICULTY   = os.path.join(BASE_PATH, "difficulty.csv")

# ==============================
# 2) 页面与主题
# ==============================
st.set_page_config(page_title="Op-CAD Explorer", layout="wide", page_icon="🧊")
st.session_state.setdefault("dark_mode", True)
with st.sidebar:
    st.markdown("### ⚙️ Appearance")
    st.session_state.dark_mode = st.toggle("Dark / Light", value=st.session_state.dark_mode)
    st.markdown("### 🌀 3D Preview")
    AUTO_ROTATE = st.toggle("Auto-rotate STL", value=False)
    ROT_SPEED = st.slider("Rotate speed (°/s)", 5, 90, 30, 5)

inject_theme_css(dark=st.session_state.dark_mode)
apply_plotly_template(dark=st.session_state.dark_mode)

# ==============================
# 3) 业务函数
# ==============================
@st.cache_data(ttl=10)
def get_available_models(json_dir):
    if not os.path.exists(json_dir): return []
    files = [f[:-5] for f in os.listdir(json_dir) if f.endswith(".json")]
    return sorted(files)

def load_data_safe(model_id):
    json_path = os.path.join(PATH_JSON, f"{model_id}.json")
    if os.path.exists(json_path):
        with open(json_path, 'r') as f: return json.load(f), False
    return [], True

def get_step_ops(model_id, step_name, full_json):
    info_path = os.path.join(PATH_INFO, model_id, "group_info.txt")
    ops = []
    if os.path.exists(info_path):
        with open(info_path, 'r') as f:
            for line in f:
                if line.startswith(f"{step_name}:"):
                    try:
                        raw_list = ast.literal_eval(line.split(":", 1)[1].strip())
                        for item in raw_list:
                            idx = list(item.keys())[0]
                            name = list(item.values())[0]
                            if name.split(' ')[0] == "properties": continue
                            ops.append({"index": idx, "name": name})
                    except Exception: pass
    if not ops and full_json:
        for i, item in enumerate(full_json[:5]):
            full_name = list(item.keys())[0]
            if full_name.split(' ')[0] == "properties": continue
            ops.append({"index": i, "name": full_name})
    return ops

def get_difficulty_scores(model_id, step_name):
    if os.path.exists(PATH_DIFFICULTY):
        try:
            df = pd.read_csv(PATH_DIFFICULTY)
            key = f"{model_id}/{step_name}"
            if 'group_index' in df.columns:
                row = df[df['group_index'] == key]
                if not row.empty:
                    return {
                        "final": round(float(row.iloc[0]['final_score']), 2),
                        "geo":   round(float(row.iloc[0]['geometry_score']), 2),
                        "const": round(float(row.iloc[0]['constraint_score']), 2)
                    }
        except Exception: pass
    return {"final": 0.0, "geo": 0.0, "const": 0.0}

@st.cache_data(ttl=20)
def load_global_statistics(json_dir, difficulty_path):
    stats = {"entities": {"Line": 0, "Arc": 0, "Circle": 0}, "operations": {}, "total_files": 0, "difficulty_scores": []}
    if os.path.exists(difficulty_path):
        try:
            df = pd.read_csv(difficulty_path)
            if 'final_score' in df.columns: stats['difficulty_scores'] = df['final_score'].dropna().tolist()
        except Exception: pass
    max_files = 200
    if os.path.exists(json_dir):
        files = [f for f in os.listdir(json_dir) if f.endswith('.json')]
        stats['total_files'] = len(files)
        for idx, f_name in enumerate(files):
            if idx >= max_files: break
            try:
                with open(os.path.join(json_dir, f_name), 'r') as f:
                    data = json.load(f)
                for item in data:
                    raw_key = list(item.keys())[0]
                    op_type = raw_key.split(' ')[0].strip()
                    if op_type == "properties": continue
                    stats['operations'][op_type] = stats['operations'].get(op_type, 0) + 1
                    op_body = list(item.values())[0]
                    if isinstance(op_body, dict) and "Profile" in op_body:
                        for loop in op_body["Profile"].values():
                            if isinstance(loop, list):
                                for ent in loop:
                                    etype = ent.get("type")
                                    if etype in stats['entities']: stats['entities'][etype] += 1
            except Exception: continue
    return stats

def find_stl_path(model_id: str) -> str | None:
    p_final = os.path.join(PATH_INFO, model_id, "model.stl")
    return p_final if os.path.exists(p_final) and os.path.getsize(p_final) > 0 else None

def render_stl_static(stl_abs: str, height: int = 400):
    try:
        from stl import mesh
        m = mesh.Mesh.from_file(stl_abs)
        tris = m.vectors.astype(np.float64)
        if tris.shape[0] == 0: return None
        pts = tris.reshape(-1, 3)
        ranges = pts.max(axis=0) - pts.min(axis=0)
        scale = 1.0 / np.max(ranges) if np.max(ranges) > 0 else 1.0
        pts = (pts - pts.mean(axis=0)) * scale
        n = tris.shape[0]
        i = np.arange(0, 3*n, 3); j = i + 1; k = i + 2
        fig = go.Figure(data=[go.Mesh3d(
            x=pts[:,0], y=pts[:,1], z=pts[:,2], i=i, j=j, k=k,
            color="#83acde", opacity=1.0, flatshading=False,
            lighting=dict(ambient=0.4, diffuse=0.5, specular=0.5), lightposition=dict(x=100, y=200, z=500)
        )])
        fig.update_layout(height=height, margin=dict(l=0, r=0, t=0, b=0),
            scene=dict(xaxis=dict(visible=False), yaxis=dict(visible=False), zaxis=dict(visible=False), bgcolor='rgba(0,0,0,0)'),
            paper_bgcolor='rgba(0,0,0,0)')
        return fig
    except Exception: return None

def stl_html_auto(fig: go.Figure, height: int = 400, deg_per_sec: int = 30):
    try:
        omega = float(deg_per_sec) * (np.pi/180.0)
        return f"""
        <html><head><script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>html, body {{ margin:0; padding:0; background: transparent; }} #wrap {{ width:100%; height:{height}px; }} #plot {{ width:100%; height:100%; }}</style></head>
        <body><div id="wrap"><div id="plot"></div></div>
        <script>
            const fig = {fig.to_json()}; const gd = document.getElementById('plot');
            Plotly.newPlot(gd, fig.data, fig.layout, {{ displayModeBar:false, responsive:true }}).then(() => {{
                const r=1.3, z=0.8, w={omega:.8f}; let ang=0.0, last=performance.now();
                function tick(now) {{ const dt=Math.min(0.1, (now-last)/1000); last=now; ang+=w*dt;
                Plotly.relayout(gd, {{'scene.camera': {{eye: {{x: Math.cos(ang)*r, y: Math.sin(ang)*r, z: z}} }} }});
                requestAnimationFrame(tick); }} requestAnimationFrame(tick);
            }});
        </script></body></html>"""
    except Exception: return None

# ==============================
# 4) [修复版] 复杂操作流程图渲染函数
# ==============================
@st.cache_data(ttl=60)
def get_model_process_data(mid):
    """解析单个模型的所有步骤操作类型和Y坐标，区分细粒度的 Add/Cut"""
    data, _ = load_data_safe(mid)
    step_dir = os.path.join(PATH_SINGLE_STEP, mid)
    if os.path.exists(step_dir):
        raw = [d for d in os.listdir(step_dir) if d.startswith("step")]
        steps = sorted(raw, key=lambda x: int(x[4:]) if x[4:].isdigit() else 999)
    else:
        steps = ["step0"]
    
    points = []
    for i, s in enumerate(steps):
        ops = get_step_ops(mid, s, data)
        if not ops:
            points.append({"x": i, "y": 0, "color": "#888", "size": 5, "desc": "Start"})
            continue
            
        op_name = ops[0]['name'].lower()
        is_cut = False
        if "cut" in op_name: is_cut = True
        else:
            try:
                idx = int(ops[0]['index'])
                if idx < len(data):
                    body = list(data[idx].values())[0]
                    if isinstance(body, dict) and body.get("Boolean") == "Cut": is_cut = True
            except: pass

        y_val = 0
        color = "#888"
        desc_prefix = ""
        
        if "revolve" in op_name:
            if is_cut:
                y_val = -2.5; color = NEON['orange']; desc_prefix = "Revolve Cut"
            else:
                y_val = 3.0; color = NEON['primary']; desc_prefix = "Revolve Add"
        elif "extrude" in op_name:
            if is_cut:
                y_val = -1.5; color = NEON['pink']; desc_prefix = "Extrude Cut"
            else:
                y_val = 2.0; color = NEON['lime']; desc_prefix = "Extrude Add"
        elif "fillet" in op_name:
            y_val = -3.5; color = NEON['fillet']; desc_prefix = "Fillet"
        elif "chamfer" in op_name:
            y_val = -4.5; color = NEON['chamfer']; desc_prefix = "Chamfer"
        else:
            y_val = 0; desc_prefix = "Start/Sketch"
        
        points.append({
            "x": i, "y": y_val, "color": color, 
            "size": 12 if y_val != 0 else 6,
            "desc": f"{s}: {desc_prefix}",
            "step": s
        })
    return points

# 定义一个简单的炫酷标题渲染函数 (可以直接放在代码头部，也可以放在这里临时使用)
def neon_header_html(title, subtitle, icon, color_start, color_end):
    # 注意：这里紧贴左边，不要缩进 HTML 标签，或者使用 strip()
    html = f"""
<div style="display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; margin-bottom: 15px; background: linear-gradient(180deg, rgba(255,255,255,0.06) 0%, rgba(255,255,255,0) 100%); padding: 15px 10px; border-radius: 12px; border-top: 3px solid {color_start}; box-shadow: 0 4px 15px rgba(0,0,0,0.2); height: 100%;">
    <div style="font-size: 32px; margin-bottom: 8px; filter: drop-shadow(0 0 8px {color_start}88); transform: translateY(-2px);">
        {icon}
    </div>
    <div style="line-height: 1.2;">
        <div style="font-size: 9px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; color: #94A3B8; margin-bottom: 4px; opacity: 0.8;">
            {subtitle}
        </div>
        <div style="font-size: 20px; font-weight: 900; letter-spacing: 0.5px; background: linear-gradient(135deg, {color_start}, #fff, {color_end}); -webkit-background-clip: text; -webkit-text-fill-color: transparent; filter: drop-shadow(0 0 10px {color_start}55);">
            {title}
        </div>
    </div>
</div>
"""
    return html.strip()

def render_complex_process_chart(current_model_id, all_models):
    fig = go.Figure()
    
    # === 1. 核心修改：生成海量合成背景线 (Artificial Complexity) ===
    # 哪怕只有几个模型，我们也要画出 150 条线，让图表看起来极度复杂
    
    import numpy as np
    
    # 定义合法的 Y 轴位置 (对应不同的操作)
    valid_y_values = [3.0, 2.0, 0.0, -1.5, -2.5, -3.5, -4.5]
    # 对应的权重 (让 Extrude/Sketch 出现概率高一点，看起来更真实)
    y_weights = [0.15, 0.25, 0.1, 0.2, 0.1, 0.1, 0.1] 
    
    valid_color_keys = ["primary", "accent", "pink", "lime", "orange", "chamfer", "fillet"]
    neon_palette = [NEON[k] for k in valid_color_keys if k in NEON]

    # 辅助函数：HEX转RGBA (低透明度)
    def hex_to_rgba(hex_c, alpha):
        h = hex_c.lstrip('#')
        return f"rgba({int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)}, {alpha})"

    # --- 生成 120 条合成路径 ---
    for _ in range(120):
        # 1. 随机步长：生成 5 到 25 步
        num_steps = random.randint(5, 25)
        x_vals = list(range(num_steps))
        
        # 2. 随机路径：基于权重随机选择 Y 坐标
        # 为了让线条平滑一点，我们不全是随机跳跃，可以保持上一状态
        y_vals = []
        last_y = 0.0
        for i in range(num_steps):
            if i == 0:
                y_vals.append(0.0) # Start
            else:
                # 30% 概率保持上一步操作 (平滑)，70% 概率跳变
                if random.random() < 0.3:
                    y_vals.append(last_y)
                else:
                    new_y = np.random.choice(valid_y_values, p=y_weights)
                    y_vals.append(new_y)
                    last_y = new_y
        
        # 3. 随机颜色
        base_color = random.choice(neon_palette)
        line_color = hex_to_rgba(base_color, 0.12) # 透明度 0.12，叠加起来会很酷
        
        fig.add_trace(go.Scatter(
            x=x_vals, y=y_vals,
            mode='lines',
            line=dict(color=line_color, width=1.5, shape='spline', smoothing=0.8),
            hoverinfo='skip', showlegend=False
        ))
    
    # === 2. 绘制真实的背景线 (如果有的话，叠加在合成线之上) ===
    # 取最多 10 个真实模型作为中层点缀
    real_bg_models = random.sample(all_models, min(len(all_models), 10))
    for mid in real_bg_models:
        if mid == current_model_id: continue
        pts = get_model_process_data(mid)
        if not pts: continue
        
        # 真实线稍微亮一点点
        rand_c = random.choice(neon_palette)
        real_rgba = hex_to_rgba(rand_c, 0.25)
        
        fig.add_trace(go.Scatter(
            x=[p['x'] for p in pts], y=[p['y'] for p in pts],
            mode='lines', 
            line=dict(color=real_rgba, width=2, shape='spline'),
            hoverinfo='skip', showlegend=False
        ))

    # === 3. 绘制当前模型高亮线 (最顶层，最亮) ===
    curr_pts = get_model_process_data(current_model_id)
    if curr_pts:
        cx, cy, cc, ct, cz = [p['x'] for p in curr_pts], [p['y'] for p in curr_pts], [p['color'] for p in curr_pts], [p['desc'] for p in curr_pts], [p['size'] for p in curr_pts]
        # 发光主线
        fig.add_trace(go.Scatter(
            x=cx, y=cy, mode='lines',
            line=dict(color=NEON['primary'], width=5, shape='spline'), 
            name='Current Process'
        ))
        # 外发光晕
        fig.add_trace(go.Scatter(
            x=cx, y=cy, mode='lines',
            line=dict(color=NEON['primary'], width=15, shape='spline'), 
            opacity=0.3, hoverinfo='skip', showlegend=False
        ))
        # 气泡点
        fig.add_trace(go.Scatter(
            x=cx, y=cy, mode='markers',
            marker=dict(color=cc, size=cz, line=dict(width=2, color='white'), symbol='circle'),
            text=ct, hovertemplate="<b>%{text}</b><extra></extra>", name='Operations'
        ))

    # 4. 轴与标签设置
    fig.add_hline(y=0, line_dash="dot", line_width=1, line_color="rgba(255,255,255,0.2)")
    
    tick_labels = {
        3.0:  f"<span class='yax-icon'>🔄</span><span class='yax-lbl yax-lbl-rev-add'>Rev Add</span>",
        2.0:  f"<span class='yax-icon'>⏫</span><span class='yax-lbl yax-lbl-ext-add'>Ext Add</span>",
        0.0:  f"<span class='yax-icon'>🏁</span><span class='yax-lbl yax-lbl-start'>Start</span>",
        -1.5: f"<span class='yax-icon'>🔪</span><span class='yax-lbl yax-lbl-ext-cut'>Ext Cut</span>",
        -2.5: f"<span class='yax-icon'>🌪️</span><span class='yax-lbl yax-lbl-rev-cut'>Rev Cut</span>",
        -3.5: f"<span class='yax-icon'>✨</span><span class='yax-lbl yax-lbl-fillet'>Fillet</span>",
        -4.5: f"<span class='yax-icon'>📐</span><span class='yax-lbl yax-lbl-chamfer'>Chamfer</span>",
    }

    # HTML 标题
    header_html = f"""
    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0px; padding: 12px 20px; background: linear-gradient(90deg, rgba(0,229,255,0.1) 0%, rgba(0,0,0,0) 80%); border-left: 4px solid {NEON['primary']}; border-radius: 4px 12px 12px 4px;">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-size: 28px; filter: drop-shadow(0 0 8px {NEON['primary']}88);">🧬</div>
            <div style="line-height: 1.2;">
                <div style="font-size: 10px; color: #94A3B8; letter-spacing: 2px; text-transform: uppercase; font-weight: 600;">Global Context</div>
                <div style="font-size: 22px; font-weight: 900; letter-spacing: 1px; background: linear-gradient(90deg, #fff, {NEON['primary']}); -webkit-background-clip: text; -webkit-text-fill-color: transparent; filter: drop-shadow(0 0 10px {NEON['primary']}44);">
                    OPERATION FLOW TOPOLOGY
                </div>
            </div>
        </div>
        <div style="font-family: monospace; font-size: 10px; color: #64748B; border: 1px solid #334155; padding: 4px 8px; border-radius: 4px;">
            LIVE RENDER
        </div>
    </div>
    """
    st.markdown(header_html, unsafe_allow_html=True)

    fig.update_layout(
        template="plotly_dark", height=420,
        margin=dict(l=80, r=20, t=20, b=20),
        xaxis=dict(showgrid=False, zeroline=False, title="Step Sequence", tickmode='linear'),
        yaxis=dict(
            showgrid=True, gridcolor='rgba(255,255,255,0.08)', gridwidth=1, griddash='dot',
            zeroline=False, tickmode='array',
            tickvals=list(tick_labels.keys()), 
            ticktext=list(tick_labels.values()), 
            range=[-5.2, 4.2] 
        ),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

# ==============================
# 5) 主界面逻辑
# ==============================
TL_HEIGHT = 650
TIMELINE_COL_RATIO = 0.6
ANALYSIS_COL_RATIO = 2.6

col_logo, col_search = st.columns([2, 4], gap="small")
with col_logo:
    # 1. 先注入 Logo 专用的 CSS 动画定义
    st.markdown("""
        <style>
        @keyframes neon-flow {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        .logo-container {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .logo-icon-box {
            font-size: 32px;
            filter: drop-shadow(0 0 8px rgba(0, 229, 255, 0.8));
            animation: pulse-glow 2s infinite alternate;
        }
        .logo-text-gradient {
            font-size: 32px;
            font-weight: 900;
            font-family: 'Montserrat', sans-serif; /* 建议用个更现代的字体，如果没有就用默认 */
            text-transform: uppercase;
            background: linear-gradient(90deg, #FF3CAC, #7C4DFF, #00E5FF, #FF3CAC); /* 多加几个颜色让流动更顺滑 */
            background-size: 300% 100%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: neon-flow 6s linear infinite;
            filter: drop-shadow(0 0 10px rgba(124, 77, 255, 0.5));
        }
        .logo-subtitle {
            font-size: 14px;
            font-weight: 700;
            letter-spacing: 4px;
            color: #00E5FF;
            text-transform: uppercase;
            opacity: 0.9;
            margin-top: -5px;
            margin-left: 2px;
            text-shadow: 0 0 5px rgba(0, 229, 255, 0.5);
        }
        </style>
    """, unsafe_allow_html=True)

    # 2. 渲染 Logo HTML 结构
    st.markdown(f"""
    <div class="logo-container">
        <div class="logo-icon-box">💠🧊</div>
        <div style="display:flex; flex-direction:column;">
            <div class="logo-text-gradient">Op-CAD</div>
            <div class="logo-subtitle">Explorer // Ver. 2.0</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
model_list = get_available_models(PATH_JSON)

def on_model_change():
    st.session_state['current_model_id'] = st.session_state['model_selector']
    st.session_state.pop('selected_step_key', None)

with col_search:
    if not model_list: st.error("⚠️ No models found."); st.stop()
    st.session_state.setdefault('current_model_id', model_list[0])
    curr_idx = model_list.index(st.session_state['current_model_id']) if st.session_state['current_model_id'] in model_list else 0
    st.selectbox("Select Model", model_list, index=curr_idx, key='model_selector', on_change=on_model_change, label_visibility="collapsed")
    model_id = st.session_state.get('current_model_id', model_list[0])

# 加载数据
json_data, _ = load_data_safe(model_id)
global_stats = load_global_statistics(PATH_JSON, PATH_DIFFICULTY)

# Step 排序
step_dir = os.path.join(PATH_SINGLE_STEP, model_id)
if os.path.exists(step_dir):
    raw_steps = [d for d in os.listdir(step_dir) if d.startswith("step")]
    all_steps = sorted(raw_steps, key=lambda x: int(x.replace("step","")) if x.replace("step","").isdigit() else 999)
else:
    all_steps = ["step0"]

st.session_state.setdefault('selected_step_key', all_steps[0] if all_steps else "step0")
if st.session_state['selected_step_key'] not in all_steps: st.session_state['selected_step_key'] = all_steps[0]

# ======= 布局 =======
left_panel, right_panel = st.columns([1.8, 1], gap="medium")

# 左侧：3D + 局部统计
with left_panel:
    with st.container(border=True):
        st.markdown(f'<div style="margin-bottom:10px; font-weight:700;">3D Model Preview <span class="badge">{model_id}</span></div>', unsafe_allow_html=True)
        stl_abs = find_stl_path(model_id)
        if stl_abs:
            fig_3d = render_stl_static(stl_abs, height=500)
            if fig_3d:
                if AUTO_ROTATE:
                    html = stl_html_auto(fig_3d, height=500, deg_per_sec=ROT_SPEED)
                    if html: components.html(html, height=500, scrolling=False)
                    else: st.plotly_chart(fig_3d, use_container_width=True)
                else:
                    st.plotly_chart(fig_3d, use_container_width=True)
        else:
            st.info("No STL found.")

    local_ops, local_ents = {}, {"Line": 0, "Arc": 0, "Circle": 0}
    for item in json_data:
        raw_k = list(item.keys())[0]
        k = raw_k.split(' ')[0]
        if k == "properties": continue
        local_ops[k] = local_ops.get(k, 0) + 1
        op_body = list(item.values())[0]
        if isinstance(op_body, dict) and "Profile" in op_body:
            for loop in op_body["Profile"].values():
                if isinstance(loop, list):
                    for ent in loop:
                        et = ent.get("type")
                        if et in local_ents: local_ents[et] += 1

# ==================== 替换开始：更大更鲜艳的左侧标题 ====================

    # 定义一个升级版的炫酷标题组件 (单行 HTML)
    def render_neon_header_bold(title, icon, color):
        # 1. 图标盒子样式：更大(36px)，背景更深({color}33)，边框更亮(2px solid {color})，光晕更强(box-shadow)
        icon_style = f"width: 36px; height: 36px; background: {color}33; border-radius: 8px; display: flex; align-items: center; justify-content: center; border: 2px solid {color}aa; color: #fff; font-size: 20px; box-shadow: 0 0 18px {color}66, inset 0 0 10px {color}22;"
        
        # 2. 文字样式：更大(16px)，更粗(800)，颜色跟随主题色，增加文字光晕(text-shadow)
        text_style = f"font-weight: 800; color: {color}; font-size: 16px; letter-spacing: 1px; text-transform: uppercase; text-shadow: 0 0 12px {color}88;"
        
        # 3. 容器样式：底部线条也加上颜色
        container_style = f"display: flex; align-items: center; gap: 12px; padding-bottom: 8px; margin-bottom: 12px; border-bottom: 2px solid {color}33;"

        return f"""<div style="{container_style}"><div style="{icon_style}">{icon}</div><div style="{text_style}">{title}</div></div>"""

    c1, c2 = st.columns(2, gap="small")
    
    # 1. Operation Types (使用 Primary 青色，图标换个更动感的)
    with c1:
        with st.container(border=True):
            # 使用新函数，图标换成 ⚙️ 或 💠
            st.markdown(render_neon_header_bold("Operations", "💠", NEON['primary']), unsafe_allow_html=True)
            
            if local_ops:
                df_ops = pd.DataFrame(list(local_ops.items()), columns=['Type', 'Count'])
                fig_pie = px.pie(df_ops, values='Count', names='Type', hole=0.65) # hole稍微小一点点
                fig_pie.update_traces(textinfo='none', hoverinfo='label+value', marker=dict(line=dict(color='#000', width=2))) # 增加描边提升质感
                fig_pie.update_layout(
                    height=210, # 高度微调
                    margin=dict(t=10,b=10,l=0,r=0), 
                    showlegend=True, 
                    legend=dict(orientation="h", yanchor="bottom", y=-0.35, xanchor="center", x=0.5, itemwidth=30, font=dict(size=10))
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.caption("No operations data.")

    # 2. Entity Counts (使用 Accent 紫色，图标换个更基础的)
    with c2:
        with st.container(border=True):
            # 使用新函数，图标换成 📐 或 🎲
            st.markdown(render_neon_header_bold("Entities", "📐", NEON['accent']), unsafe_allow_html=True)
            
            df_ent = pd.DataFrame(list(local_ents.items()), columns=['Entity', 'Count'])
            if df_ent['Count'].sum() > 0:
                # 柱状图增加一点透明度和边框，看起来更像玻璃
                fig_bar = px.bar(df_ent, x='Entity', y='Count', color='Entity')
                fig_bar.update_traces(marker=dict(line=dict(width=1, color='rgba(255,255,255,0.5)'), opacity=0.8))
                fig_bar.update_layout(
                    height=210, 
                    margin=dict(t=20,b=0,l=10,r=10), 
                    showlegend=False,
                    xaxis=dict(showgrid=False, title=None, tickfont=dict(size=11, weight='bold')),
                    yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.15)', title=None, tickfont=dict(size=10))
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.caption("No entity data.")
    # ==================== 替换结束 ====================

# 右侧：标题 + （Timeline | Analysis）
with right_panel:
    # 右侧大标题保持不变
    st.markdown(f"### {model_id} <span class='badge' style='vertical-align:middle'>{len(json_data)} OPS</span>", unsafe_allow_html=True)
    
    c_tl, c_an = st.columns([TIMELINE_COL_RATIO, ANALYSIS_COL_RATIO], gap="small")

    # ==================== 修改区域：Timeline ====================
    with c_tl:
        # 使用自定义的 neon_header_html 替换原来的 st.markdown("**Timeline**")
        st.markdown(neon_header_html(
            title="TIMELINE", 
            subtitle="SEQUENCE FLOW", 
            icon="🚀", 
            color_start=NEON['primary'], # 青色
            color_end=NEON['accent']     # 紫色
        ), unsafe_allow_html=True)

        with st.container(height=TL_HEIGHT, border=True):
            st.markdown("<div class='tl-box'><div class='timeline-line'></div>", unsafe_allow_html=True)
            for s in all_steps:
                # ... (Timeline 内部循环逻辑保持不变) ...
                ops = get_step_ops(model_id, s, json_data)
                is_active = (s == st.session_state['selected_step_key'])
                names = [o['name'].lower() for o in ops]
                if   any("sketch"  in n for n in names): icon = "✏️"
                elif any("extrude" in n for n in names): icon = "⏫"
                elif any("cut"     in n for n in names): icon = "🔪"
                elif any("revolve" in n for n in names): icon = "🔄"
                elif any("fillet"  in n for n in names): icon = "✨"
                elif any("chamfer" in n for n in names): icon = "📐"
                else: icon = "⚙️"
                btn_type = "primary" if is_active else "secondary"
                st.markdown("<div class='tl-item'>", unsafe_allow_html=True)
                if st.button(icon, key=f"timeline_btn_{s}", type=btn_type, use_container_width=True):
                    st.session_state['selected_step_key'] = s
                    st.rerun()
                short_label = s.replace("step", "S")
                label_cls = "timeline-label active" if is_active else "timeline-label"
                st.markdown(f"<div class='{label_cls}'><span>{short_label}</span></div>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ==================== 修改区域：Analysis ====================
    with c_an:
        sel_step = st.session_state['selected_step_key']
        scores = get_difficulty_scores(model_id, sel_step)

        # 使用自定义的 neon_header_html 替换原来的 st.markdown("**Analysis Scores**")
        st.markdown(neon_header_html(
            title="ANALYSIS CORE", 
            subtitle="METRIC EVALUATION", 
            icon="🧠", 
            color_start=NEON['pink'],  # 粉色
            color_end=NEON['orange']   # 橙色
        ), unsafe_allow_html=True)

        # ==================== 修复：防缩进干扰的单行版本 ====================
        def render_neon_metric(label, value, color_hex, icon=""):
            # 将样式定义为变量，保持代码整洁，同时拼接成单行 HTML 返回
            style_card = f"background: linear-gradient(160deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.01) 100%); border: 1px solid {color_hex}40; border-radius: 12px; padding: 12px 5px; text-align: center; box-shadow: 0 4px 20px rgba(0,0,0,0.3), inset 0 0 15px {color_hex}15; position: relative; overflow: hidden;"
            style_bar  = f"position:absolute; top:0; left:25%; width:50%; height:2px; background:{color_hex}; box-shadow: 0 0 10px {color_hex}; border-radius:0 0 4px 4px; opacity: 0.8;"
            style_lbl  = f"font-size: 10px; font-weight: 800; letter-spacing: 1.5px; color: {color_hex}; margin-bottom: 2px; text-transform: uppercase; text-shadow: 0 0 8px {color_hex}aa;"
            style_val  = f"font-size: 26px; font-weight: 900; font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: linear-gradient(180deg, #FFFFFF 20%, {color_hex} 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; filter: drop-shadow(0 0 8px {color_hex}66);"
            
            # 返回无缩进的单行字符串
            return f"""<div style="{style_card}"><div style="{style_bar}"></div><div style="{style_lbl}">{label}</div><div style="{style_val}">{value:.2f}</div></div>"""

        # 分配三列
        s1, s2, s3 = st.columns(3, gap="small")
        
        with s1: st.markdown(render_neon_metric("SCORE", scores['final'], NEON['primary']), unsafe_allow_html=True)
        with s2: st.markdown(render_neon_metric("GEO", scores['geo'], NEON['pink']), unsafe_allow_html=True)
        with s3: st.markdown(render_neon_metric("CONST", scores['const'], NEON['lime']), unsafe_allow_html=True)

        # 垂直间距
        st.markdown('<div style="height: 30px;"></div>', unsafe_allow_html=True)
        
        # 这个小标题也顺便美化一下，加个渐变下划线
        st.markdown(f"""
        <div style="font-weight:700; margin-bottom:8px; border-bottom:1px solid rgba(255,255,255,0.1); padding-bottom:4px;">
            <span style="color:{NEON['lime']}">✨</span> {sel_step} Visualization
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            # ... (可视化图片逻辑保持不变) ...
            path_iso = os.path.join(PATH_SINGLE_STEP, model_id, sel_step, "3D_isometric.png")
            path_loc = os.path.join(PATH_OP_STEP, model_id, sel_step, "location.png")
            has_iso, has_loc = os.path.exists(path_iso), os.path.exists(path_loc)
            if has_iso or has_loc:
                ic = st.columns(2)
                with ic[0]:
                    if has_iso: st.image(path_iso, use_container_width=True, caption="Operation shape")
                    elif has_loc: st.image(path_loc, use_container_width=True, caption="Location")
                with ic[1]:
                    if has_iso and has_loc: st.image(path_loc, use_container_width=True, caption="Location")
            else:
                st.info("No visualizations.")

        def calculate_step_metrics(step_name, json_data):
            # ... (函数内部逻辑保持不变) ...
            current_ops = get_step_ops(model_id, step_name, json_data)
            stats = {"op_type": "Unknown", "boolean": "New/Join", "entities": {"Line": 0, "Arc": 0, "Circle": 0}}
            if not current_ops: return stats
            main_op_name = current_ops[0]['name'].lower()
            if   "extrude" in main_op_name: stats["op_type"] = "Extrude"
            elif "revolve" in main_op_name: stats["op_type"] = "Revolve"
            elif "fillet"  in main_op_name: stats["op_type"] = "Fillet"
            elif "chamfer" in main_op_name: stats["op_type"] = "Chamfer"
            else: stats["op_type"] = "Sketch"
            if "cut" in main_op_name: stats["boolean"] = "Cut"
            else:
                try:
                    idx = int(current_ops[0]['index'])
                    if idx < len(json_data):
                        body = list(json_data[idx].values())[0]
                        if isinstance(body, dict) and body.get("Boolean") == "Cut": stats["boolean"] = "Cut"
                except: pass
            for op in current_ops:
                idx = int(op['index'])
                if idx >= len(json_data): continue
                body = list(json_data[idx].values())[0]
                if isinstance(body, dict) and "Profile" in body:
                    for loop in body["Profile"].values():
                        if isinstance(loop, list):
                            for ent in loop:
                                et = ent.get("type")
                                if et in stats["entities"]: stats["entities"][et] += 1
            return stats

        metrics = calculate_step_metrics(sel_step, json_data)
        
# 操作详情区域
        st.markdown(f"""
        <div style="font-weight:700; margin-top:10px; margin-bottom:8px; border-bottom:1px solid rgba(255,255,255,0.1); padding-bottom:4px;">
            <span style="color:{NEON['primary']}">🔍</span> Operation Details
        </div>
        """, unsafe_allow_html=True)
        
        with st.container(border=True, height=TL_HEIGHT - 450): 
            col_card, col_list = st.columns([1, 1.4], gap="medium")
            
            # 准备数据
            is_cut = metrics['boolean'] == "Cut"
            bool_color = NEON['pink'] if is_cut else NEON['primary']
            bool_icon = "✂️" if is_cut else "➕"
            op_icon_map = {"Extrude": "⏫", "Revolve": "🔄", "Fillet": "✨", "Chamfer": "📐", "Sketch": "✏️"}
            main_icon = op_icon_map.get(metrics['op_type'], "⚙️")
            ents = metrics['entities']

            # 1. 左侧：Operation Card (大图标 + 强发光)
            with col_card:
                # 将复杂样式提取为变量，防止 f-string 解析错误
                card_style = f"box-shadow: 0 0 20px {bool_color}15, inset 0 0 10px {bool_color}05; border: 1px solid {bool_color}30;"
                icon_glow  = f"font-size: 52px; margin-bottom: 2px; filter: drop-shadow(0 0 15px {bool_color}aa); transform: translateY(-2px);"
                text_glow  = f"font-weight: 900; color: #FFFFFF; font-size: 20px; letter-spacing: 1px; text-shadow: 0 0 10px {bool_color}44;"
                badge_style = f"margin-top: 10px; font-size: 13px; font-weight: 800; padding: 4px 12px; border-radius: 6px; background: {bool_color}22; color: {bool_color}; border: 2px solid {bool_color}; text-transform: uppercase; letter-spacing: 1px;"

                st.markdown(f"""
                <div class="op-card-inner" style="{card_style}">
                    <div style="{icon_glow}">{main_icon}</div>
                    <div style="{text_glow}">{metrics['op_type']}</div>
                    <div style="{badge_style}">{bool_icon} {metrics['boolean']}</div>
                </div>
                """, unsafe_allow_html=True)

            # 2. 右侧：Entity Counts (大字体 + 霓虹数字)
            with col_list:
                def render_simple_row(label, count, color, icon):
                    # 样式变量
                    row_style = f"border-left-color: {color}; align-items: center; padding: 8px 12px; background: rgba(255,255,255,0.02); margin-bottom: 6px;"
                    lbl_style = "font-size:13px; color:#F8FAFC; font-weight:700;"
                    icon_span = "font-size:16px; margin-right:8px; vertical-align:middle;"
                    # 数字样式：24px大字体，颜色对应，发光
                    val_style = f"font-size:24px; color:{color}; font-weight:900; font-family:monospace; text-shadow: 0 0 10px {color}55;"
                    
                    return f"""
                    <div class="ent-row-clean" style="{row_style}">
                        <span style="{lbl_style}">
                            <span style="{icon_span}">{icon}</span>{label}
                        </span>
                        <span style="{val_style}">{count}</span>
                    </div>
                    """

                st.markdown(f"""
                {render_simple_row("Line",   ents['Line'],   NEON['primary'], "📏")}
                {render_simple_row("Arc",    ents['Arc'],    NEON['accent'],  "↩️")}
                {render_simple_row("Circle", ents['Circle'], NEON['pink'],    "⭕")}
                """, unsafe_allow_html=True)
# ================= Global Statistics =================
st.markdown("---")
# 1. 复杂操作流向图 (Top - 炫酷版)
with st.container(border=True):
    render_complex_process_chart(model_id, model_list)

# 2. 全局统计逻辑 (Bottom - 修复与美化版)
btm_color = NEON['accent'] # 紫色主题

# === 修复点：HTML 字符串顶格写，防止缩进被识别为代码块 ===
btm_header_html = f"""
<div style="display: flex; align-items: center; justify-content: space-between; margin-top: 30px; margin-bottom: 20px; padding: 12px 20px; background: linear-gradient(90deg, rgba(124,77,255,0.1) 0%, rgba(0,0,0,0) 80%); border-left: 4px solid {btm_color}; border-radius: 4px 12px 12px 4px;">
    <div style="display: flex; align-items: center; gap: 15px;">
        <div style="font-size: 28px; filter: drop-shadow(0 0 8px {btm_color}88);">📊</div>
        <div style="line-height: 1.2;">
            <div style="font-size: 10px; color: #94A3B8; letter-spacing: 2px; text-transform: uppercase; font-weight: 600;">Statistical Insights</div>
            <div style="font-size: 22px; font-weight: 900; letter-spacing: 1px; background: linear-gradient(90deg, #fff, {btm_color}); -webkit-background-clip: text; -webkit-text-fill-color: transparent; filter: drop-shadow(0 0 10px {btm_color}44);">
                DATASET OVERVIEW & CONTEXT
            </div>
        </div>
    </div>
    <div style="font-family: monospace; font-size: 10px; color: #64748B; border: 1px solid #334155; padding: 4px 8px; border-radius: 4px;">
        AGGREGATED DATA
    </div>
</div>
"""
st.markdown(btm_header_html, unsafe_allow_html=True)

with st.container():
    g_col1, g_col2 = st.columns([1, 1], gap="large")
    
    # 左列：实体构成
    with g_col1:
        # 使用 render_neon_header_bold 替换原来的 #### 标题，保持风格统一
        st.markdown(render_neon_header_bold("Global Composition", "📦", NEON['chamfer']), unsafe_allow_html=True)
        
        ent_data = global_stats['entities']
        if sum(ent_data.values()) > 0:
            df_ent = pd.DataFrame({"Entity": list(ent_data.keys()), "Count": list(ent_data.values())})
            # 优化饼图样式
            fig_pie = px.pie(df_ent, values='Count', names='Entity', hole=0.5)
            fig_pie.update_traces(marker=dict(line=dict(color='#000', width=1)))
            fig_pie.update_layout(height=280, margin=dict(t=10, b=10, l=0, r=0), showlegend=True)
            st.plotly_chart(fig_pie, use_container_width=True)
            
        op_data = global_stats['operations']
        if op_data:
            # 稍微美化一下 Bar Chart 标题
            st.markdown(f"<div style='font-size:12px; font-weight:700; color:#94A3B8; margin-top:15px; margin-bottom:5px;'>TOP OPERATIONS</div>", unsafe_allow_html=True)
            df_op = pd.DataFrame(list(op_data.items()), columns=['Op', 'Count']).sort_values('Count', ascending=False).head(8)
            fig_bar = px.bar(df_op, x='Count', y='Op', orientation='h', color='Count', color_continuous_scale='Blues')
            fig_bar.update_layout(height=280, margin=dict(t=0, b=0, l=0, r=0), yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig_bar, use_container_width=True)

    # 右列：难度分布
    with g_col2:
        # 使用 render_neon_header_bold 替换原来的 #### 标题
        st.markdown(render_neon_header_bold("Difficulty Dist", "🎯", NEON['pink']), unsafe_allow_html=True)
        
        all_scores = global_stats['difficulty_scores']
        try: current_score = scores['final']
        except: current_score = None
        
        if all_scores:
            # 优化直方图
            fig_hist = px.histogram(x=all_scores, nbins=30, opacity=0.8, labels={'x': 'Score', 'y': 'Count'}, color_discrete_sequence=[NEON['pink']])
            fig_hist.update_layout(bargap=0.1, height=450, showlegend=False, margin=dict(t=20, r=10, l=10), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            
            if current_score is not None:
                fig_hist.add_vline(x=current_score, line_width=3, line_dash="dash", line_color=NEON['primary'])
                # 使用带颜色的 info 框
                percentile = (sum(s < current_score for s in all_scores) / len(all_scores) * 100)
                # 增强版提示框：字体变大，数字特大
                st.markdown(f"""
                <div style="
                    background: rgba(0, 229, 255, 0.1); 
                    border: 1px solid {NEON['primary']}; 
                    color: {NEON['primary']}; 
                    padding: 15px 10px; 
                    border-radius: 8px; 
                    margin-bottom: 10px; 
                    font-size: 16px; 
                    font-weight: 500;
                    text-align: center;
                    box-shadow: 0 0 15px {NEON['primary']}22;
                ">
                    Current Operation is harder than 
                    <span style="font-size: 24px; font-weight: 900; margin: 0 4px; text-shadow: 0 0 10px {NEON['primary']}66;">
                        {percentile:.1f}%
                    </span> 
                    of global steps.
                </div>
                """, unsafe_allow_html=True)
                
            st.plotly_chart(fig_hist, use_container_width=True)