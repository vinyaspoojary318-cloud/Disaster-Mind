import sys

def rebuild():
    with open('app.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Keep lines 0 to 420 (which is up to "GRADIO UI" comment)
    top_lines = lines[:421]
    
    new_css_and_ui = """css = '''
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600;700&display=swap');

    .gradio-container { 
        max-width: 1200px !important; 
        margin: auto;
        background: #06080f !important;
        font-family: 'Inter', system-ui, -apple-system, sans-serif !important;
        overflow-x: hidden !important;
    }
    
    footer { display: none !important; }

    .gradio-container::before {
        content: '';
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: 
            radial-gradient(ellipse 800px 600px at 20% 20%, rgba(220,38,38,0.08) 0%, transparent 70%),
            radial-gradient(ellipse 600px 400px at 80% 80%, rgba(56,189,248,0.06) 0%, transparent 70%),
            radial-gradient(ellipse 500px 500px at 50% 50%, rgba(168,85,247,0.04) 0%, transparent 70%);
        animation: meshShift 12s ease-in-out infinite alternate;
        pointer-events: none;
        z-index: 0;
    }
    @keyframes meshShift {
        0% { 
            background: 
                radial-gradient(ellipse 800px 600px at 20% 20%, rgba(220,38,38,0.08) 0%, transparent 70%),
                radial-gradient(ellipse 600px 400px at 80% 80%, rgba(56,189,248,0.06) 0%, transparent 70%),
                radial-gradient(ellipse 500px 500px at 50% 50%, rgba(168,85,247,0.04) 0%, transparent 70%);
        }
        100% { 
            background: 
                radial-gradient(ellipse 800px 600px at 80% 30%, rgba(220,38,38,0.06) 0%, transparent 70%),
                radial-gradient(ellipse 600px 400px at 20% 70%, rgba(56,189,248,0.08) 0%, transparent 70%),
                radial-gradient(ellipse 500px 500px at 60% 40%, rgba(168,85,247,0.06) 0%, transparent 70%);
        }
    }

    .glass-panel {
        background: rgba(255, 255, 255, 0.02) !important;
        backdrop-filter: blur(24px) saturate(180%) !important;
        -webkit-backdrop-filter: blur(24px) saturate(180%) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 20px !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255,255,255,0.05) !important;
    }
    
    .gradio-textbox textarea, .gradio-textbox input {
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(148, 163, 184, 0.12) !important;
        border-radius: 14px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.9rem !important;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2) !important;
    }
    
    .gradio-textbox textarea:focus, .gradio-textbox input:focus {
        border-color: rgba(56, 189, 248, 0.5) !important;
        box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.08), 0 0 20px rgba(56, 189, 248, 0.1), 0 4px 12px rgba(0,0,0,0.3) !important;
        transform: translateY(-1px) !important;
    }
    
    .reasoning-box textarea {
        background: linear-gradient(180deg, #020c02 0%, #030f03 100%) !important;
        color: #00ff41 !important;
        font-family: 'JetBrains Mono', 'Courier New', monospace !important;
        font-size: 12px !important;
        line-height: 1.6 !important;
        border: 1px solid rgba(0,255,65,0.15) !important;
        border-radius: 14px !important;
        box-shadow: 0 0 25px rgba(0,255,65,0.04), inset 0 0 40px rgba(0,0,0,0.6), 0 8px 32px rgba(0,0,0,0.4) !important;
        text-shadow: 0 0 6px rgba(0,255,65,0.3) !important;
    }
    
    .sms-box textarea { font-family: 'JetBrains Mono', monospace !important; font-size: 14px !important; font-weight: 600 !important; letter-spacing: 0.3px !important; }
    .status-box textarea { font-size: 12px !important; font-family: 'JetBrains Mono', monospace !important; }
    
    .primary-btn button {
        background: linear-gradient(135deg, #991b1b 0%, #dc2626 25%, #ef4444 50%, #dc2626 75%, #991b1b 100%) !important;
        background-size: 300% 300% !important;
        border: none !important;
        border-radius: 14px !important;
        color: white !important;
        font-weight: 800 !important;
        font-size: 1.05rem !important;
        font-family: 'Inter', sans-serif !important;
        letter-spacing: 2.5px !important;
        text-transform: uppercase !important;
        padding: 18px 24px !important;
        position: relative !important;
        overflow: hidden !important;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 15px rgba(220,38,38,0.4), 0 0 40px rgba(220,38,38,0.15), inset 0 1px 0 rgba(255,255,255,0.15) !important;
        animation: pulseGlow 3s ease-in-out infinite, gradientMove 4s ease infinite !important;
    }
    
    .primary-btn button:hover {
        transform: translateY(-3px) scale(1.02) !important;
        box-shadow: 0 8px 25px rgba(220,38,38,0.5), 0 0 60px rgba(220,38,38,0.25), inset 0 1px 0 rgba(255,255,255,0.2) !important;
        filter: brightness(1.1) !important;
    }
    
    .panic-btn button {
        background: linear-gradient(135deg, #7f1d1d, #ef4444, #dc2626, #7f1d1d) !important;
        background-size: 300% 300% !important;
        border: 2px solid rgba(239,68,68,0.5) !important;
        border-radius: 50px !important;
        color: white !important;
        font-weight: 900 !important;
        font-size: 1.3rem !important;
        font-family: 'Inter', sans-serif !important;
        letter-spacing: 3px !important;
        padding: 22px !important;
        animation: panicPulse 1.5s ease-in-out infinite, gradientMove 3s ease infinite !important;
        box-shadow: 0 0 40px rgba(239,68,68,0.4), 0 0 80px rgba(239,68,68,0.15), inset 0 1px 0 rgba(255,255,255,0.1), inset 0 0 20px rgba(0,0,0,0.2) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    .panic-btn button:hover {
        transform: scale(1.06) !important;
        box-shadow: 0 0 50px rgba(239,68,68,0.6), 0 0 100px rgba(239,68,68,0.3), inset 0 1px 0 rgba(255,255,255,0.15) !important;
        filter: brightness(1.15) !important;
    }
    
    .gradio-radio label {
        color: #cbd5e1 !important;
        border: 1px solid rgba(148, 163, 184, 0.12) !important;
        border-radius: 10px !important;
        padding: 10px 18px !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        background: rgba(15, 23, 42, 0.4) !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.85rem !important;
    }
    
    .gradio-radio label:hover {
        border-color: rgba(56, 189, 248, 0.4) !important;
        background: rgba(56, 189, 248, 0.06) !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2) !important;
    }
    
    .gradio-checkbox label { color: #94a3b8 !important; font-size: 0.85rem !important; font-family: 'Inter', sans-serif !important; }
    
    @keyframes pulseGlow { 0%, 100% { box-shadow: 0 4px 15px rgba(220,38,38,0.4), 0 0 40px rgba(220,38,38,0.15); } 50% { box-shadow: 0 4px 25px rgba(220,38,38,0.6), 0 0 60px rgba(220,38,38,0.25); } }
    @keyframes panicPulse { 0%, 100% { box-shadow: 0 0 40px rgba(239,68,68,0.4), 0 0 80px rgba(239,68,68,0.15); border-color: rgba(239,68,68,0.5); } 50% { box-shadow: 0 0 60px rgba(239,68,68,0.7), 0 0 100px rgba(239,68,68,0.3); border-color: rgba(239,68,68,0.9); } }
    @keyframes gradientMove { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
    @keyframes scanline { 0% { transform: translateX(-100%); } 100% { transform: translateX(100%); } }
    @keyframes fadeInUp { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes titleGlow { 0%, 100% { text-shadow: 0 0 20px rgba(239,68,68,0.4), 0 0 40px rgba(239,68,68,0.1); filter: brightness(1); } 50% { text-shadow: 0 0 30px rgba(239,68,68,0.7), 0 0 60px rgba(239,68,68,0.3), 0 0 100px rgba(239,68,68,0.1); filter: brightness(1.05); } }
    @keyframes breathe { 0%, 100% { transform: scale(1); opacity: 0.6; } 50% { transform: scale(1.05); opacity: 1; } }
    
    .section-title { color: #e2e8f0 !important; font-size: 1.1rem !important; font-weight: 700 !important; letter-spacing: 1px !important; font-family: 'Inter', sans-serif !important; }
    
    .gradio-dropdown select, .gradio-dropdown input {
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(148, 163, 184, 0.12) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    .gradio-dropdown select:hover, .gradio-dropdown input:hover { border-color: rgba(56, 189, 248, 0.3) !important; box-shadow: 0 2px 8px rgba(0,0,0,0.2) !important; }
    
    label span { color: #94a3b8 !important; font-weight: 500 !important; letter-spacing: 0.5px !important; font-family: 'Inter', sans-serif !important; }
    
    .glow-divider {
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, transparent 0%, rgba(56, 189, 248, 0.15) 20%, rgba(239,68,68,0.3) 50%, rgba(168, 85, 247, 0.15) 80%, transparent 100%) !important;
        margin: 20px 0 !important;
        box-shadow: 0 0 12px rgba(239,68,68,0.1) !important;
        animation: breathe 4s ease-in-out infinite !important;
    }

    @keyframes btnSweep { 0% { left: -100%; } 100% { left: 100%; } }
    .primary-btn button::after {
        content: '' !important; position: absolute !important; top: 0 !important; left: -100% !important;
        width: 100% !important; height: 100% !important;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.12), transparent) !important;
        animation: btnSweep 3.5s ease-in-out infinite !important; pointer-events: none !important;
    }

    .glass-panel-3d {
        background: rgba(255, 255, 255, 0.03) !important;
        backdrop-filter: blur(28px) saturate(200%) !important;
        -webkit-backdrop-filter: blur(28px) saturate(200%) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 20px !important;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.1), inset 0 -1px 0 rgba(0, 0, 0, 0.3) !important;
        transform: perspective(1200px) rotateX(1.5deg) rotateY(-1.5deg) !important;
        transition: transform 0.6s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.6s ease !important;
        animation: float3D 8s ease-in-out infinite !important;
    }
    .glass-panel-3d:hover {
        transform: perspective(1200px) rotateX(0deg) rotateY(0deg) translateY(-6px) !important;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5), 0 0 30px rgba(56, 189, 248, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.15) !important;
    }
    @keyframes float3D { 0%, 100% { transform: perspective(1200px) rotateX(1.5deg) rotateY(-1.5deg) translateY(0); } 50% { transform: perspective(1200px) rotateX(0.5deg) rotateY(-0.5deg) translateY(-8px); } }

    .airplane-checkbox label span::before {
        content: '\\2708\\FE0F'; display: inline-block; margin-right: 8px; animation: flyPlane 3s ease-in-out infinite;
    }
    @keyframes flyPlane { 0% { transform: translate(0, 0) rotate(0deg); } 25% { transform: translate(10px, -5px) rotate(15deg); } 50% { transform: translate(20px, 0px) rotate(0deg); } 75% { transform: translate(10px, 5px) rotate(-15deg); } 100% { transform: translate(0, 0) rotate(0deg); } }

    .floating-slide {
        animation: slideFloat 8s ease-in-out infinite !important;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
        background: rgba(15, 23, 42, 0.4) !important; backdrop-filter: blur(12px) !important;
        border-radius: 14px !important; border: 1px solid rgba(148, 163, 184, 0.08) !important;
    }
    .floating-slide:hover {
        transform: translateY(-4px) scale(1.01) !important;
        box-shadow: 0 12px 30px rgba(0,0,0,0.3), 0 0 20px rgba(56,189,248,0.08) !important;
        border-color: rgba(56, 189, 248, 0.2) !important;
    }
    @keyframes slideFloat { 0%, 100% { transform: translateY(0px) translateX(0px); } 33% { transform: translateY(-3px) translateX(1px); } 66% { transform: translateY(-1px) translateX(-1px); } }
    
    /* Particles */
    .particle { position: absolute; border-radius: 50%; pointer-events: none; }
    .particle-1 { width: 6px; height: 6px; background: rgba(56,189,248,0.6); box-shadow: 0 0 10px rgba(56,189,248,0.8); top: 20%; left: 10%; animation: pFloat1 10s infinite; }
    .particle-2 { width: 8px; height: 8px; background: rgba(239,68,68,0.5); box-shadow: 0 0 12px rgba(239,68,68,0.8); top: 60%; left: 85%; animation: pFloat2 15s infinite; }
    .particle-3 { width: 4px; height: 4px; background: rgba(168,85,247,0.7); box-shadow: 0 0 8px rgba(168,85,247,0.8); top: 80%; left: 15%; animation: pFloat3 12s infinite; }
    @keyframes pFloat1 { 0%, 100% { transform: translate(0, 0); opacity: 0.3; } 50% { transform: translate(30px, -40px); opacity: 0.8; } }
    @keyframes pFloat2 { 0%, 100% { transform: translate(0, 0); opacity: 0.4; } 50% { transform: translate(-20px, -50px); opacity: 1; } }
    @keyframes pFloat3 { 0%, 100% { transform: translate(0, 0); opacity: 0.2; } 50% { transform: translate(40px, -20px); opacity: 0.7; } }
'''

with gr.Blocks(
    theme=gr.themes.Base(
        primary_hue="red",
        neutral_hue="slate",
    ),
    css=css,
    title="DisasterMind — AI Emergency Triage Agent"
) as demo:
    
    # Header with crazy animations
    gr.HTML('''
<div style="
    text-align: center; 
    padding: 60px 20px 40px 20px;
    background: radial-gradient(ellipse at 50% 0%, rgba(127,29,29,0.2) 0%, rgba(3,7,18,0) 70%);
    position: relative;
    overflow: hidden;
    animation: fadeInUp 1s cubic-bezier(0.4, 0, 0.2, 1);
">
    <div class="particle particle-1"></div>
    <div class="particle particle-2"></div>
    <div class="particle particle-3"></div>
    
    <!-- Animated scan line -->
    <div style="position: absolute; top: 0; left: 0; right: 0; height: 2px; background: linear-gradient(90deg, transparent, rgba(239,68,68,0.8), transparent); animation: scanline 3s linear infinite; pointer-events: none;"></div>
    
    <!-- Logo -->
    <div style="font-size: 4.5rem; margin-bottom: 16px; filter: drop-shadow(0 0 25px rgba(239,68,68,0.6)); animation: panicPulse 2s infinite; display: inline-block;">🚨</div>
    
    <!-- Title -->
    <h1 style="font-size: 4rem; font-weight: 900; margin: 0; background: linear-gradient(135deg, #ff6b6b 0%, #ff4444 30%, #ff8c00 60%, #ff4444 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; letter-spacing: 6px; animation: titleGlow 2.5s infinite; font-family: 'Inter', 'Arial Black', sans-serif;">DISASTERMIND</h1>
    
    <!-- Glowing divider -->
    <div style="width: 350px; height: 2px; background: linear-gradient(90deg, transparent, #ef4444, #ff8c00, #ef4444, transparent); margin: 20px auto; box-shadow: 0 0 15px rgba(239,68,68,0.6);"></div>
    
    <!-- Subtitle -->
    <p style="color: #94a3b8; margin: 12px 0 8px 0; font-size: 1.1rem; letter-spacing: 4px; text-transform: uppercase; font-family: 'Inter', sans-serif; font-weight: 600;">AI Emergency Triage Agent</p>
    
    <!-- Tech badges -->
    <div style="display: flex; justify-content: center; gap: 12px; margin-top: 24px; flex-wrap: wrap; animation: fadeInUp 1.2s cubic-bezier(0.4, 0, 0.2, 1);">
        <span style="background: rgba(239,68,68,0.1); border: 1px solid rgba(239,68,68,0.3); color: #f87171; padding: 6px 16px; border-radius: 24px; font-size: 0.8rem; font-weight: 600; letter-spacing: 1.5px; box-shadow: 0 0 10px rgba(239,68,68,0.1);">MICROSOFT FOUNDRY</span>
        <span style="background: rgba(168,85,247,0.1); border: 1px solid rgba(168,85,247,0.3); color: #c084fc; padding: 6px 16px; border-radius: 24px; font-size: 0.8rem; font-weight: 600; letter-spacing: 1.5px; box-shadow: 0 0 10px rgba(168,85,247,0.1);">PHI-4</span>
        <span style="background: rgba(0,255,65,0.05); border: 1px solid rgba(0,255,65,0.2); color: #4ade80; padding: 6px 16px; border-radius: 24px; font-size: 0.8rem; font-weight: 600; letter-spacing: 1.5px; box-shadow: 0 0 10px rgba(0,255,65,0.1);">ONNX OFFLINE</span>
        <span style="background: rgba(251,191,36,0.1); border: 1px solid rgba(251,191,36,0.3); color: #fbbf24; padding: 6px 16px; border-radius: 24px; font-size: 0.8rem; font-weight: 600; letter-spacing: 1.5px; box-shadow: 0 0 10px rgba(251,191,36,0.1);">REASONING AGENTS</span>
    </div>
</div>
''')
    
    gr.HTML('<hr class="glow-divider">')
    
    with gr.Row():
        # Left Column — Input
        with gr.Column(scale=1):
            gr.HTML('''
            <div style="display:flex; align-items:center; gap:10px; margin-bottom:12px;">
                <div style="width:40px; height:40px; border-radius:12px;
                background: linear-gradient(135deg, rgba(239,68,68,0.2), rgba(239,68,68,0.05));
                display:flex; align-items:center; justify-content:center;
                border: 1px solid rgba(239,68,68,0.25);
                box-shadow: 0 0 20px rgba(239,68,68,0.15);
                font-size:1.2rem;">📡</div>
                <span style="color:#f87171; font-size:1.2rem; font-weight:800; letter-spacing:1px; font-family:'Inter', sans-serif;">Emergency Input</span>
                <div style="flex:1; height:2px; background: linear-gradient(90deg, rgba(239,68,68,0.4), transparent);"></div>
            </div>
            ''')
            
            mode_selector = gr.Radio(
                choices=["App/Voice (Full Details)", "SMS (Low Bandwidth)"],
                value="App/Voice (Full Details)",
                label="Response Mode"
            )
            
            offline_toggle = gr.Checkbox(
                label="Airplane Mode — Simulate complete network failure (Phi-4 runs locally via ONNX)",
                value=False,
                elem_classes=["airplane-checkbox"]
            )
            
            scenario_dropdown = gr.Dropdown(
                choices=["Flood Trapped", "Earthquake Collapse", "Wildfire Escape"],
                label="Quick Scenarios (Auto-fill)",
                value=None
            )
            
            user_msg = gr.Textbox(
                label="Describe your emergency",
                placeholder='e.g. "Flood water rising, stuck on roof at 12 Broad St, 2 people, no injuries"',
                lines=4
            )
            
            def fill_scenario(choice):
                scenarios = {
                    "Flood Trapped": "Flood water rising fast, stuck on roof at 12 Broad St. 2 people, no injuries. Phone at 15%.",
                    "Earthquake Collapse": "Earthquake hit, building damaged. Trapped on ground floor under debris. 1 injured leg.",
                    "Wildfire Escape": "Wildfire approaching rapidly from the north. I am in my car trapped on Highway 5 traffic."
                }
                return scenarios.get(choice, "")
                
            scenario_dropdown.change(fn=fill_scenario, inputs=scenario_dropdown, outputs=user_msg)
            
            submit_btn = gr.Button(
                "🚨 ACTIVATE EMERGENCY TRIAGE",
                variant="primary",
                size="lg",
                elem_classes=["primary-btn"]
            )
            
            gr.HTML('''
            <div style="background: rgba(56,189,248,0.03); border: 1px solid rgba(56,189,248,0.1);
            border-radius: 12px; padding: 16px; margin-top: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.2);">
                <p style="color:#38bdf8; font-size:0.85rem; margin:0 0 8px 0; font-weight:700; letter-spacing:0.5px;">💡 TRY THESE EXAMPLES:</p>
                <p style="color:#94a3b8; font-size:0.8rem; margin:0; line-height:1.8; font-family:'Inter', sans-serif;">
                    • "Flood rising at 300 Main St, 3 people on second floor"<br>
                    • "Earthquake, building damaged, I'm on ground floor"<br>
                    • "Wildfire approaching from north, I'm in my car on Highway 5"
                </p>
            </div>
            ''')
        
        # Right Column — Reasoning Chain Output
        with gr.Column(scale=1):
            gr.HTML('''
            <div style="display:flex; align-items:center; gap:10px; margin-bottom:12px;">
                <div style="width:40px; height:40px; border-radius:12px;
                background: linear-gradient(135deg, rgba(0,255,65,0.15), rgba(0,255,65,0.03));
                display:flex; align-items:center; justify-content:center;
                border: 1px solid rgba(0,255,65,0.2);
                box-shadow: 0 0 20px rgba(0,255,65,0.1);
                font-size:1.2rem;">🧠</div>
                <span style="color:#4ade80; font-size:1.2rem; font-weight:800; letter-spacing:1px; font-family:'Inter', sans-serif;">6-Step Reasoning Chain</span>
                <div style="flex:1; height:2px; background: linear-gradient(90deg, rgba(0,255,65,0.4), transparent);"></div>
            </div>
            ''')
            
            reasoning_output = gr.Textbox(
                label="Live Reasoning (Microsoft Foundry + Phi-4)",
                lines=14,
                interactive=False,
                elem_classes=["reasoning-box"]
            )
    
    gr.HTML('<hr class="glow-divider">')
    
    # Bottom Row — Outputs
    gr.HTML('''
    <div style="display:flex; align-items:center; gap:10px; margin-bottom:8px;">
        <div style="width:40px; height:40px; border-radius:12px;
        background: linear-gradient(135deg, rgba(56,189,248,0.15), rgba(56,189,248,0.03));
        display:flex; align-items:center; justify-content:center;
        border: 1px solid rgba(56,189,248,0.2);
        box-shadow: 0 0 20px rgba(56,189,248,0.1);
        font-size:1.2rem;">📤</div>
        <span style="color:#38bdf8; font-size:1.2rem; font-weight:800; letter-spacing:1px; font-family:'Inter', sans-serif;">Agent Outputs</span>
        <div style="flex:1; height:2px; background: linear-gradient(90deg, rgba(56,189,248,0.4), transparent);"></div>
    </div>
    ''')
    
    with gr.Row():
        with gr.Column(scale=2):
            sms_output = gr.Textbox(
                label="📱 SMS Response (≤140 characters)",
                lines=3,
                interactive=False,
                elem_classes=["sms-box", "floating-slide"]
            )
            auto_alert_output = gr.Textbox(
                label="🚨 Auto-Alert Status",
                lines=3,
                interactive=False,
                elem_classes=["floating-slide"]
            )
        with gr.Column(scale=2):
            family_output = gr.Textbox(
                label="👨‍👩‍👧 Message to Family",
                lines=3,
                interactive=False,
                elem_classes=["floating-slide"]
            )
        with gr.Column(scale=1):
            status_output = gr.Textbox(
                label="⚙️ System Status",
                lines=3,
                interactive=False,
                elem_classes=["status-box", "floating-slide"]
            )
    
    gr.HTML('<hr class="glow-divider">')
    
    # Auto-alert Panel
    gr.HTML("""
    <div class="glass-panel-3d" style="padding:24px; margin-bottom:20px;">
        <div style="display:flex; align-items:center; gap:12px; margin-bottom:16px;">
            <div style="width:36px; height:36px; border-radius:10px;
            background: linear-gradient(135deg, rgba(239,68,68,0.25), rgba(239,68,68,0.05));
            display:flex; align-items:center; justify-content:center;
            border: 1px solid rgba(239,68,68,0.3);
            font-size:1.1rem; box-shadow: 0 0 15px rgba(239,68,68,0.2);">📞</div>
            <span style="color:#f87171; font-size:1.1rem; font-weight:800; letter-spacing:1.5px; font-family:'Inter', sans-serif;">EMERGENCY AUTO-ALERT PANEL</span>
        </div>
        <div style='display:flex; justify-content:space-between; flex-wrap:wrap; gap:24px;'>
            <div style='flex:1; min-width:220px; background: rgba(15,23,42,0.4); backdrop-filter: blur(8px);
            border: 1px solid rgba(239,68,68,0.12); border-radius:14px; padding:18px; transition: all 0.3s ease;'>
                <h4 style='color:#f87171; margin:0 0 10px 0; font-size:0.95rem; font-weight:700; letter-spacing:1.5px;'>🇮🇳 INDIA</h4>
                <ul style='color:#cbd5e1; font-family:"JetBrains Mono", monospace; list-style-type:none; padding-left:0; margin:0; font-size:0.9rem; line-height:2;'>
                    <li><strong style='color:#ef4444; font-size:1.1rem; text-shadow: 0 0 8px rgba(239,68,68,0.4);'>112</strong> <span style='color:#64748b;'>—</span> National Emergency</li>
                    <li><strong style='color:#ef4444; font-size:1.1rem; text-shadow: 0 0 8px rgba(239,68,68,0.4);'>108</strong> <span style='color:#64748b;'>—</span> Disaster Management</li>
                    <li><strong style='color:#ef4444; font-size:1.1rem; text-shadow: 0 0 8px rgba(239,68,68,0.4);'>100</strong> <span style='color:#64748b;'>—</span> Police &nbsp;|&nbsp; <strong style='color:#ef4444; font-size:1.1rem; text-shadow: 0 0 8px rgba(239,68,68,0.4);'>101</strong> <span style='color:#64748b;'>—</span> Fire</li>
                </ul>
            </div>
            <div style='flex:1; min-width:220px; background: rgba(15,23,42,0.4); backdrop-filter: blur(8px);
            border: 1px solid rgba(56,189,248,0.12); border-radius:14px; padding:18px; transition: all 0.3s ease;'>
                <h4 style='color:#38bdf8; margin:0 0 10px 0; font-size:0.95rem; font-weight:700; letter-spacing:1.5px;'>🌍 GLOBAL</h4>
                <ul style='color:#cbd5e1; font-family:"JetBrains Mono", monospace; list-style-type:none; padding-left:0; margin:0; font-size:0.9rem; line-height:2;'>
                    <li><strong style='color:#38bdf8; font-size:1.1rem; text-shadow: 0 0 8px rgba(56,189,248,0.4);'>911</strong> <span style='color:#64748b;'>—</span> Americas</li>
                    <li><strong style='color:#38bdf8; font-size:1.1rem; text-shadow: 0 0 8px rgba(56,189,248,0.4);'>112</strong> <span style='color:#64748b;'>—</span> Europe / Global Standard</li>
                    <li><strong style='color:#38bdf8; font-size:1.1rem; text-shadow: 0 0 8px rgba(56,189,248,0.4);'>999</strong> <span style='color:#64748b;'>—</span> UK / Asia</li>
                </ul>
            </div>
        </div>
    </div>
    """)
    
    gr.HTML("""
    <div style='text-align:center; padding:16px 0; color:#475569; font-size:0.75rem; font-weight:600; letter-spacing:3px; font-family:"Inter", sans-serif;'>
        DISASTERMIND · MICROSOFT FOUNDRY · BUILT BY VINYAS POOJARY
    </div>
    """)
    
    gr.HTML('<hr class="glow-divider">')

    gr.HTML('''
    <div style="text-align:center; padding: 20px 0 12px 0;">
        <div style="display:inline-flex; align-items:center; gap:12px; margin-bottom:8px;">
            <div style="width:48px; height:48px; border-radius:50%;
            background: linear-gradient(135deg, rgba(239,68,68,0.4), rgba(239,68,68,0.1));
            display:flex; align-items:center; justify-content:center;
            border: 2px solid rgba(239,68,68,0.5);
            box-shadow: 0 0 25px rgba(239,68,68,0.3);
            animation: panicPulse 1.5s infinite;
            font-size:1.4rem;">🔴</div>
            <span style="color:#ef4444; font-size:1.6rem; font-weight:900; letter-spacing:4px; font-family:'Inter', sans-serif;">PANIC BUTTON</span>
        </div>
        <p style="color:#94a3b8; font-size:0.9rem; margin:8px 0 0 0; letter-spacing:1px; font-family:'Inter', sans-serif;">
            Press if you cannot type · Auto-captures GPS · 3-layer verification
        </p>
    </div>
    ''')

    with gr.Row():
        with gr.Column(scale=1):
            panic_btn = gr.Button(
                "🆘 PRESS IF IN DANGER",
                variant="stop",
                size="lg",
                elem_classes=["panic-btn"]
            )
            gr.HTML('''
            <div style="text-align:center; color:#64748b; font-size:0.8rem; margin-top:12px; font-family:'Inter', sans-serif;">
                ⚠️ Only press in genuine emergency<br>
                GPS will be captured automatically
            </div>
            ''')
        
        with gr.Column(scale=2):
            panic_output = gr.Textbox(
                label="🚨 Emergency Response Status",
                lines=20,
                interactive=False,
                elem_classes=["reasoning-box"]
            )

    panic_btn.click(
        fn=activate_panic_button,
        inputs=[],
        outputs=[panic_output]
    )
    
    # Connect button to function
    submit_btn.click(
        fn=run_disaster_agent,
        inputs=[user_msg, mode_selector, offline_toggle],
        outputs=[reasoning_output, sms_output, family_output, status_output, auto_alert_output]
    )

if __name__ == "__main__":
    demo.launch(share=True)  # share=True gives a public URL for demo video
"""
    
    lines_to_write = top_lines + [new_css_and_ui]
    
    with open('app.py', 'w', encoding='utf-8') as f:
        for line in lines_to_write:
            f.write(line)

if __name__ == "__main__":
    rebuild()
