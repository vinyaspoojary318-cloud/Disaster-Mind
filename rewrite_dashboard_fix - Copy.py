import sys

css_code = '''
css = """
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600;700&display=swap');

    .gradio-container { 
        max-width: 1400px !important; 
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
            radial-gradient(ellipse 800px 600px at 20% 20%, rgba(220,38,38,0.05) 0%, transparent 70%),
            radial-gradient(ellipse 600px 400px at 80% 80%, rgba(56,189,248,0.04) 0%, transparent 70%),
            radial-gradient(ellipse 500px 500px at 50% 50%, rgba(168,85,247,0.03) 0%, transparent 70%);
        pointer-events: none;
        z-index: 0;
    }

    /* Sidebar Styling */
    .sidebar-panel {
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(16px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        height: 100% !important;
        box-shadow: inset -1px 0 0 rgba(255,255,255,0.02) !important;
    }

    /* Metric Cards */
    .metric-card {
        background: rgba(15, 23, 42, 0.4) !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(148, 163, 184, 0.1) !important;
        border-radius: 12px !important;
        padding: 16px !important;
        transition: all 0.3s ease !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
    }
    .metric-card:hover {
        border-color: rgba(56, 189, 248, 0.3) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(0,0,0,0.3), 0 0 15px rgba(56, 189, 248, 0.1) !important;
    }
    
    .gradio-textbox textarea, .gradio-textbox input {
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(148, 163, 184, 0.12) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.9rem !important;
        transition: all 0.3s ease !important;
    }
    
    .gradio-textbox textarea:focus, .gradio-textbox input:focus {
        border-color: rgba(56, 189, 248, 0.5) !important;
        box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.1) !important;
    }
    
    .reasoning-box textarea {
        background: linear-gradient(180deg, #040d04 0%, #061406 100%) !important;
        color: #00ff41 !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 12px !important;
        line-height: 1.6 !important;
        border: 1px solid rgba(0,255,65,0.15) !important;
        border-radius: 12px !important;
        box-shadow: inset 0 0 20px rgba(0,0,0,0.5) !important;
    }
    
    .primary-btn button {
        background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%) !important;
        border: none !important;
        border-radius: 12px !important;
        color: white !important;
        font-weight: 800 !important;
        letter-spacing: 1px !important;
        padding: 14px 20px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(220,38,38,0.3) !important;
    }
    .primary-btn button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(220,38,38,0.5) !important;
        filter: brightness(1.1) !important;
    }

    .panic-btn button {
        background: linear-gradient(135deg, #991b1b, #ef4444) !important;
        border: 2px solid rgba(239,68,68,0.5) !important;
        border-radius: 12px !important;
        color: white !important;
        font-weight: 900 !important;
        font-size: 1.2rem !important;
        letter-spacing: 2px !important;
        animation: panicPulse 2s infinite !important;
    }
    
    @keyframes panicPulse { 0%, 100% { box-shadow: 0 0 20px rgba(239,68,68,0.3); } 50% { box-shadow: 0 0 40px rgba(239,68,68,0.6); } }
    
    .gradio-radio label, .gradio-checkbox label {
        color: #cbd5e1 !important;
        border: 1px solid rgba(148, 163, 184, 0.1) !important;
        border-radius: 8px !important;
        padding: 8px 12px !important;
        background: rgba(15, 23, 42, 0.4) !important;
        font-size: 0.85rem !important;
    }
    
    .glow-divider {
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, transparent, rgba(56, 189, 248, 0.2), transparent) !important;
        margin: 15px 0 !important;
    }

    .glass-panel-3d {
        background: rgba(15, 23, 42, 0.4) !important;
        backdrop-filter: blur(16px) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 16px !important;
        padding: 20px !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3) !important;
    }
"""
'''

ui_code = f'''
with gr.Blocks(
    theme=gr.themes.Base(primary_hue="red", neutral_hue="slate"),
    css=css,
    title="DisasterMind Dashboard"
) as demo:
    
    # Minimalist Header for Dashboard
    gr.HTML("""
    <div style="display:flex; justify-content:space-between; align-items:center; padding: 15px 20px; border-bottom: 1px solid rgba(255,255,255,0.05); margin-bottom: 20px;">
        <div style="display:flex; align-items:center; gap: 12px;">
            <div style="font-size: 2rem; filter: drop-shadow(0 0 10px rgba(239,68,68,0.5)); animation: panicPulse 2s infinite;">🚨</div>
            <div>
                <h1 style="margin:0; font-size: 1.8rem; font-weight: 900; background: linear-gradient(90deg, #ff6b6b, #ff8c00); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">DISASTERMIND</h1>
                <p style="margin:0; color:#94a3b8; font-size:0.8rem; letter-spacing:2px; font-weight:600;">COMMAND CENTER</p>
            </div>
        </div>
        <div style="display:flex; gap:8px;">
            <span style="background: rgba(239,68,68,0.1); border: 1px solid rgba(239,68,68,0.3); color: #f87171; padding: 4px 12px; border-radius: 12px; font-size: 0.7rem; font-weight: 700;">MICROSOFT FOUNDRY</span>
            <span style="background: rgba(168,85,247,0.1); border: 1px solid rgba(168,85,247,0.3); color: #c084fc; padding: 4px 12px; border-radius: 12px; font-size: 0.7rem; font-weight: 700;">PHI-4 ONNX</span>
        </div>
    </div>
    """)

    with gr.Row():
        # LEFT COLUMN - SIDEBAR (Controls)
        with gr.Column(scale=1, elem_classes=["sidebar-panel"]):
            gr.HTML("<h3 style='color:#f87171; margin-top:0; font-size:1.1rem; border-bottom:1px solid rgba(239,68,68,0.2); padding-bottom:10px;'>🎛️ CONTROLS</h3>")
            
            mode_selector = gr.Radio(
                choices=["App/Voice (Full Details)", "SMS (Low Bandwidth)"],
                value="App/Voice (Full Details)",
                label="Response Mode"
            )
            
            offline_toggle = gr.Checkbox(
                label="Simulate Offline Mode (No Signal)",
                value=False
            )
            
            signal_slider = gr.Slider(minimum=0, maximum=4, value=1, step=1, label="Signal Bars Detected")
            
            gr.HTML("<div class='glow-divider'></div>")
            
            user_msg = gr.Textbox(
                label="Emergency Input",
                placeholder='e.g. "Flood water rising, stuck on roof..."',
                lines=5
            )
            
            gr.Examples(
                examples=[
                    ["Medical Emergency: Unconscious patient, need ambulance immediately."],
                    ["Natural Disaster: Flooding has reached first floor, escaping to roof."],
                    ["Fire Outbreak: Severe smoke in residential building, exits blocked."]
                ],
                inputs=user_msg,
                label="Quick Templates"
            )
            
            submit_btn = gr.Button("🚨 BROADCAST ALERT", variant="primary", size="lg", elem_classes=["primary-btn"])

            gr.HTML("<div class='glow-divider'></div>")
            
            # Moved Panic Button to Sidebar Bottom
            panic_btn = gr.Button("🆘 PANIC BUTTON", variant="stop", elem_classes=["panic-btn"])
            panic_output = gr.Textbox(label="Panic Status", lines=2, interactive=False, elem_classes=["reasoning-box"])
            
        # RIGHT COLUMN - MAIN DASHBOARD
        with gr.Column(scale=3):
            # Top Row: Metric Cards
            with gr.Row():
                with gr.Column(elem_classes=["metric-card"]):
                    gr.HTML("<div style='color:#94a3b8; font-size:0.8rem; font-weight:700;'>SYSTEM STATUS</div>")
                    gr.HTML("<div style='color:#4ade80; font-size:1.5rem; font-weight:800; text-shadow:0 0 10px rgba(74,222,128,0.5);'>ONLINE</div>")
                
                with gr.Column(elem_classes=["metric-card"]):
                    gr.HTML("<div style='color:#94a3b8; font-size:0.8rem; font-weight:700;'>ACTIVE AGENT</div>")
                    gr.HTML("<div style='color:#c084fc; font-size:1.5rem; font-weight:800; text-shadow:0 0 10px rgba(192,132,252,0.5);'>FOUNDRY CLOUD</div>")
                
                with gr.Column(elem_classes=["metric-card"]):
                    gr.HTML("<div style='color:#94a3b8; font-size:0.8rem; font-weight:700;'>THREAT LEVEL</div>")
                    gr.HTML("<div style='color:#f87171; font-size:1.5rem; font-weight:800; text-shadow:0 0 10px rgba(248,113,113,0.5);'>STANDBY</div>")

            # Middle Row: Intelligence Feed
            gr.HTML("<h3 style='color:#38bdf8; font-size:1.1rem; border-bottom:1px solid rgba(56,189,248,0.2); padding-bottom:10px; margin-top:20px;'>🧠 INTELLIGENCE FEED</h3>")
            with gr.Row():
                with gr.Column(scale=1):
                    reasoning_output = gr.Textbox(
                        label="6-Step Local Agent Reasoning Chain",
                        lines=10,
                        interactive=False,
                        elem_classes=["reasoning-box"]
                    )
                with gr.Column(scale=1):
                    cloud_log_output = gr.Textbox(
                        label="⚙️ Cloud Automation Logs", 
                        lines=10, 
                        interactive=False,
                        elem_classes=["reasoning-box"]
                    )
            
            # Bottom Row: Outputs
            gr.HTML("<h3 style='color:#f472b6; font-size:1.1rem; border-bottom:1px solid rgba(244,114,182,0.2); padding-bottom:10px; margin-top:20px;'>📤 OUTBOUND COMMUNICATIONS</h3>")
            with gr.Row():
                sms_output = gr.Textbox(label="📱 SMS Response", lines=3, interactive=False)
                family_output = gr.Textbox(label="👨‍👩‍👧 Family Msg", lines=3, interactive=False)
                auto_alert_output = gr.Textbox(label="🚨 Auto-Alert", lines=3, interactive=False)
                status_output = gr.Textbox(label="⚙️ System", lines=3, interactive=False)

            # Emergency Panel
            gr.HTML("""
            <div class="glass-panel-3d" style="margin-top:20px;">
                <div style="display:flex; align-items:center; gap:12px; margin-bottom:12px;">
                    <span style="color:#f87171; font-size:1.1rem; font-weight:800; letter-spacing:1.5px;">📞 DISPATCH ROUTING PANEL</span>
                </div>
                <div style='display:flex; justify-content:space-between; flex-wrap:wrap; gap:20px;'>
                    <div style='flex:1; min-width:200px;'>
                        <h4 style='color:#ffffff; background: linear-gradient(90deg, #ef4444, #b91c1c); padding: 4px 10px; border-radius: 6px; display: inline-block; margin:0 0 8px 0; font-size:0.9rem; font-weight:800;'>🇮🇳 INDIA</h4>
                        <ul style='color:#cbd5e1; font-family:"JetBrains Mono", monospace; list-style-type:none; padding-left:0; margin:0; font-size:0.85rem; line-height:1.8;'>
                            <li><strong style='color:#ef4444;'>112</strong> <span style='color:#64748b;'>—</span> National Emergency</li>
                            <li><strong style='color:#ef4444;'>100</strong> <span style='color:#64748b;'>—</span> Police (India)</li>
                            <li><strong style='color:#ef4444;'>102</strong> <span style='color:#64748b;'>—</span> Ambulance</li>
                            <li><strong style='color:#ef4444;'>1078</strong> <span style='color:#64748b;'>—</span> NDRF</li>
                        </ul>
                    </div>
                    <div style='flex:1; min-width:200px;'>
                        <h4 style='color:#ffffff; background: linear-gradient(90deg, #38bdf8, #0284c7); padding: 4px 10px; border-radius: 6px; display: inline-block; margin:0 0 8px 0; font-size:0.9rem; font-weight:800;'>🌍 GLOBAL</h4>
                        <ul style='color:#cbd5e1; font-family:"JetBrains Mono", monospace; list-style-type:none; padding-left:0; margin:0; font-size:0.85rem; line-height:1.8;'>
                            <li><strong style='color:#38bdf8;'>911</strong> <span style='color:#64748b;'>—</span> Americas</li>
                            <li><strong style='color:#38bdf8;'>112</strong> <span style='color:#64748b;'>—</span> Europe</li>
                            <li><strong style='color:#38bdf8;'>999</strong> <span style='color:#64748b;'>—</span> UK / Asia</li>
                        </ul>
                    </div>
                </div>
            </div>
            """)

    # Events
    panic_btn.click(fn=activate_panic_button, inputs=[], outputs=[panic_output])
    submit_btn.click(
        fn=run_disaster_agent,
        inputs=[user_msg, mode_selector, offline_toggle, signal_slider],
        outputs=[reasoning_output, sms_output, family_output, status_output, auto_alert_output, cloud_log_output]
    )

if __name__ == "__main__":
    demo.launch(share=True)
'''

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

gradio_idx = -1
for i, line in enumerate(lines):
    if line.startswith('with gr.Blocks(') or line.startswith('css = """'):
        gradio_idx = i
        break

if gradio_idx != -1:
    backend_logic = lines[:gradio_idx]
else:
    backend_logic = lines[:420]

with open('app_dashboard.py', 'w', encoding='utf-8') as f:
    f.writelines(backend_logic)
    f.write(css_code)
    f.write(ui_code)

import shutil
shutil.copy('app_dashboard.py', 'app.py')
print("Dashboard rewrite complete with CSS fixed.")
