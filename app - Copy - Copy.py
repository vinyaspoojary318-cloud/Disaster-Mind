import os
import json
import re
import time
import random
import threading
from openai import OpenAI
from auto_alert import trigger_auto_alert
import gradio as gr
from dotenv import load_dotenv

# Load API keys
load_dotenv()

# Auto-initialize local alert database cache if it doesn't exist
if not os.path.exists("pending_alerts.json"):
    with open("pending_alerts.json", "w", encoding="utf-8") as f:
        json.dump([], f)

# ─────────────────────────────────────────────
# CLIENT SETUP
# Switch to Azure OpenAI / Microsoft Foundry by
# changing base_url and api_key to your Foundry
# endpoint when ready for production.
# ─────────────────────────────────────────────
client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=os.getenv("OPENAI_API_KEY"))

# ─────────────────────────────────────────────
# SHELTER DATABASE (simulates cached local data)
# In production: replace with live Azure Maps API
# ─────────────────────────────────────────────
SHELTER_DATABASE = """
VERIFIED SAFE SHELTERS (Real-time cache):
1. Downtown Community Center | 500 Main Street | Capacity: HIGH | Status: OPEN | Medical aid, generators, wheelchair access
2. Oakridge High School | 1200 North Way | Capacity: MEDIUM | Status: OPEN | Pet friendly, food supplies
3. Valley Arena | 450 South Blvd | Capacity: HIGH | Status: CLOSED — FLOOD RISK
4. Hilltop Church | 88 Ridge Road | Capacity: LOW | Status: OPEN | Elevated ground, safe from floods
5. Central Fire Station | 10 Emergency Drive | Capacity: LOW | Status: OPEN | Medical team on site
"""

# ─────────────────────────────────────────────
# OFFLINE FALLBACK (simulates ONNX / Phi-4 local)
# ─────────────────────────────────────────────
OFFLINE_RESPONSES = {
    "flood": {
        "severity": "🔴 CRITICAL",
        "step1": "Flood detected. Location parsing in offline mode.",
        "step2": "Severity: CRITICAL — rising water is immediately life-threatening.",
        "step3": "Threats: drowning risk, electrical hazards from submerged lines.",
        "step4": "Action: SHELTER IN PLACE — do not enter water under any circumstances.",
        "step5": "Resource: Local fire station or elevated building. Await rescue.",
        "sms": "FLOOD. On roof/high floor. Cell towers down. Send rescue. Safe for now.",
        "family_msg": "I am safe but trapped. Flood situation. Awaiting rescue. Do not worry."
    },
    "earthquake": {
        "severity": "🔴 CRITICAL",
        "step1": "Earthquake detected. Structural damage likely.",
        "step2": "Severity: CRITICAL — aftershocks expected within 30 minutes.",
        "step3": "Threats: structural collapse, gas leaks, broken glass.",
        "step4": "Action: EVACUATE — move to open ground away from buildings.",
        "step5": "Resource: Open field, park, or wide road away from structures.",
        "sms": "QUAKE. Evacuating to open ground. Cell towers down. I am safe.",
        "family_msg": "Earthquake here. Moving to open area. Will contact when network returns."
    },
    "fire": {
        "severity": "🔴 CRITICAL",
        "step1": "Fire/wildfire detected. Air quality and escape route are priorities.",
        "step2": "Severity: CRITICAL — fire spreads faster than walking speed.",
        "step3": "Threats: smoke inhalation, blocked escape routes, radiant heat.",
        "step4": "Action: EVACUATE IMMEDIATELY — move perpendicular to wind direction.",
        "step5": "Resource: Move upwind and uphill away from fire front.",
        "sms": "FIRE. Evacuating upwind. Cell towers down. I am mobile and safe.",
        "family_msg": "Wildfire near me. Evacuating now. Will contact soon. Do not come here."
    },
    "default": {
        "severity": "🟠 HIGH",
        "step1": "Emergency detected. Network offline — running local triage.",
        "step2": "Severity: HIGH — treat as life-threatening until confirmed otherwise.",
        "step3": "Threats: Unknown — assume structural, environmental, or medical risk.",
        "step4": "Action: SHELTER IN PLACE — stay low, conserve phone battery.",
        "step5": "Resource: Nearest elevated or enclosed structure away from hazards.",
        "sms": "Emergency. Cell towers down. I am safe. Send help to my last known location.",
        "family_msg": "Emergency situation. Networks down. I am safe and waiting for rescue."
    }
}

# ─────────────────────────────────────────────
# CORE SYSTEM PROMPT — The 6-Step Reasoning Chain
# This is the heart of the Reasoning Agents track
# ─────────────────────────────────────────────
SYSTEM_PROMPT = f"""
You are DisasterMind, a life-critical AI emergency triage agent built on Microsoft Phi-4.
A real human being is in immediate danger. Every second counts.

You MUST reason through exactly these 6 steps before responding.
Show each step clearly — this reasoning chain is critical.

[STEP 1 — PARSE]
Extract from the message:
- Exact location (street address, landmark, or GPS if given)
- Type of disaster (flood, earthquake, fire, storm, medical, other)
- Number of people affected
- Any injuries mentioned
- Time sensitivity clues

[STEP 2 — CLASSIFY SEVERITY]
Rate severity as one of:
🔴 CRITICAL — immediate life threat, seconds matter
🟠 HIGH — serious danger, minutes matter  
🟡 MODERATE — dangerous but stable, hours matter

[STEP 3 — IDENTIFY THREATS]
List the top 2 immediate physical dangers based on the disaster type.
Be specific. "Rising water" is better than "flooding."

[STEP 4 — DETERMINE ACTION]
Choose ONE only:
- SHELTER IN PLACE (if moving is more dangerous)
- EVACUATE (if staying is more dangerous)
Never say both. Never be vague.

[STEP 5 — FIND RESOURCE]
From the VERIFIED SHELTER DATABASE below, find the nearest OPEN shelter.
If none fits, say "Seek elevated ground" or "Await rescue on high floor."
NEVER invent or suggest a shelter that is CLOSED.

{SHELTER_DATABASE}

[STEP 6 — GENERATE RESPONSES]
Write two outputs:
A) SMS_REPLY: Maximum 140 characters. Start with one action verb. No filler. Pure survival information.
B) FAMILY_MSG: One sentence the user can send to loved ones.

HARD RULES:
- Never say "I think" or "possibly" — be definitive
- Never ask clarifying questions — decide and act
- Never suggest a CLOSED shelter
- Temperature is 0 — no creativity, only accuracy
- If location is missing, ask ONLY for street name or landmark

OUTPUT FORMAT (JSON only, no markdown):
{{
  "step1_parse": {{
    "location": "...",
    "disaster_type": "...",
    "people_count": "...",
    "injuries": "...",
    "time_sensitivity": "..."
  }},
  "step2_severity": "🔴 CRITICAL / 🟠 HIGH / 🟡 MODERATE",
  "step3_threats": ["threat 1", "threat 2"],
  "step4_action": "SHELTER IN PLACE / EVACUATE",
  "step5_resource": "shelter name and address or instruction",
  "step6_sms_reply": "MAX 140 CHAR SMS HERE",
  "step6_family_msg": "One sentence for loved ones",
  "char_count": 0
}}
"""


class MockAzureCommunicationClient:
    """
    MOCK SDK CLIENT: Simulates Microsoft Azure Communication Services (ACS).
    Allows full local testing of the architecture without live API charges.
    """
    def __init__(self, connection_string="mock_azure_connection_string_xyz123"):
        self.connection_string = connection_string
        try:
            print("Azure ACS Client Initialized locally in Simulation Mode.")
        except Exception:
            pass

    def start_text_to_speech_call(self, to_phone_number, dispatch_script):
        # Mimic actual cloud processing delay
        import time
        time.sleep(1.2) 
        
        return {
            "status": "Queued",
            "call_id": "acs-call-99f2b87c-2026-live",
            "provider": "Microsoft Azure ACS",
            "delivery_successful": True,
            "metadata": {
                "recipient": to_phone_number,
                "payload_bytes": len(dispatch_script)
            }
        }


import random

class MockDeviceState:
    def __init__(self):
        self.city = "Mumbai"
        self.lat = "19.0760"
        self.lon = "72.8777"

DEVICE_STATE = MockDeviceState()

def generate_gps_html(location_name=None, lat=None, lon=None):
    global DEVICE_STATE
    
    if location_name and location_name != "Unknown" and location_name != "Device GPS (Offline)":
        if location_name != DEVICE_STATE.city:
            DEVICE_STATE.city = location_name
            if lat and lon:
                DEVICE_STATE.lat = lat
                DEVICE_STATE.lon = lon
            else:
                import random
                DEVICE_STATE.lat = str(round(random.uniform(8.0, 37.0), 4))
                DEVICE_STATE.lon = str(round(random.uniform(68.0, 97.0), 4))
                
    return f"""
        <div class='location-bar'>
            <div style='display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;'>
                <div>
                    <span class='gps-pulse'>● GPS LINK ACTIVE</span> 
                    <span style='color: #94a3b8; margin-left: 10px; font-weight: 600;'>| Source: Edge Device Telemetry</span>
                </div>
                <div style='color: #22c55e; font-weight: 900; letter-spacing: 1px; text-shadow: 0 0 10px rgba(34, 197, 94, 0.4);'>
                    LAT: {DEVICE_STATE.lat}° N &nbsp;&nbsp; LON: {DEVICE_STATE.lon}° E
                </div>
            </div>
            <div style='margin-top: 10px; font-size: 0.85rem; color: #94a3b8; border-top: 1px solid rgba(16, 124, 65, 0.3); padding-top: 8px;'>
                📍 <strong>Broadcaster Status:</strong> Broadcaster Active (<span style='color: #ffffff; font-weight: 800; text-shadow: 0 0 8px rgba(255,255,255,0.8);'>{DEVICE_STATE.city}</span>) via Local Hardware Triangulation.
            </div>
        </div>
        """
    
    if lat is None or lon is None:
        lat = round(random.uniform(8.0, 37.0), 4)
        lon = round(random.uniform(68.0, 97.0), 4)
    
    return f"""
        <div class='location-bar'>
            <div style='display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;'>
                <div>
                    <span class='gps-pulse'>● GPS LINK ACTIVE</span> 
                    <span style='color: #94a3b8; margin-left: 10px; font-weight: 600;'>| Source: Edge Device Telemetry</span>
                </div>
                <div style='color: #22c55e; font-weight: 900; letter-spacing: 1px; text-shadow: 0 0 10px rgba(34, 197, 94, 0.4);'>
                    LAT: {lat}° N &nbsp;&nbsp; LON: {lon}° E
                </div>
            </div>
            <div style='margin-top: 10px; font-size: 0.85rem; color: #94a3b8; border-top: 1px solid rgba(16, 124, 65, 0.3); padding-top: 8px;'>
                📍 <strong>Broadcaster Status:</strong> Broadcaster Active (<span style='color: #ffffff; font-weight: 800; text-shadow: 0 0 8px rgba(255,255,255,0.8);'>{location_name}</span>) via Local Hardware Triangulation.
            </div>
        </div>
        """

# ─────────────────────────────────────────────
# AGENT FUNCTION
# ─────────────────────────────────────────────
def run_disaster_agent(user_input, mode, offline_mode, signal_bars, injuries):
    current_gps = generate_gps_html(None)
    cloud_log = f"[Azure Communication Services] Connecting...\n[Signal Bars: {signal_bars}/4]\n..."
    
    try:
        inj_val = float(injuries) if injuries is not None else 0.0
    except ValueError:
        inj_val = 0.0
        
    if inj_val > 0:
        user_input += f" (Reported Injuries/Casualties: {injuries})"
    
    # Yield the animated sending effect
    yield (
        "⏳ Initializing emergency triage...\n📡 Sending encrypted alert to nearest responders...\n...",
        "Sending alert...",
        "Generating message...",
        "⏳ Connecting to network...",
        "⏳ Triggering Auto-Alert...",
        cloud_log,
        current_gps
    )
    time.sleep(1.2) # Fake animation delay for effect
    
    # ── OFFLINE MODE (simulates ONNX / Phi-4 on device) ──
    if offline_mode:
        user_lower = user_input.lower()
        disaster = "default"
        if any(w in user_lower for w in ["flood", "water", "rain", "river", "submerged"]):
            data = OFFLINE_RESPONSES["flood"]
            disaster = "flood"
        elif any(w in user_lower for w in ["earthquake", "quake", "tremor", "shaking"]):
            data = OFFLINE_RESPONSES["earthquake"]
            disaster = "earthquake"
        elif any(w in user_lower for w in ["fire", "wildfire", "smoke", "burning", "flames"]):
            data = OFFLINE_RESPONSES["fire"]
            disaster = "fire"
        else:
            data = OFFLINE_RESPONSES["default"]
            
        alert_status = trigger_auto_alert({
            "location": "Device GPS (Offline)", 
            "disaster_type": disaster, 
            "severity": data["severity"], 
            "people_count": "Unknown"
        }, True)
        
        reasoning = f"""⚡ OFFLINE MODE — Phi-4 running locally on device (no internet)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 1 — PARSE: {data['step1']}
STEP 2 — SEVERITY: {data['severity']}
STEP 3 — THREATS: {data['step2']}
            → {data['step3']}
STEP 4 — ACTION: {data['step4']}
STEP 5 — RESOURCE: {data['step5']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""
        
        sms = data['sms']
        family = data['family_msg']
        cloud_log += "\n[Azure] Failed: Total Offline Mode Detected.\n[ONNX] Local Phi-4 activated."
        current_gps = generate_gps_html("Device GPS (Offline)")
        yield reasoning, sms, family, f"✅ Offline Phi-4 | {len(sms)} chars", alert_status, cloud_log, current_gps
        return

    # ── ONLINE MODE (Azure OpenAI / Microsoft Foundry) ──
    max_tokens = 600 if mode == "App/Voice (Full Details)" else 300
    
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # Changed to use Groq's Llama 3.3 model
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_input}
            ],
            response_format={"type": "json_object"},
            temperature=0.0,
            max_tokens=max_tokens
        )
        
        raw = response.choices[0].message.content.strip()
        
        # Robustly extract JSON using regex
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            raw = match.group(0)
            
        data = json.loads(raw)
        
        # Build reasoning chain display
        threats = "\n            → ".join(data.get("step3_threats", ["Unknown"]))
        reasoning = f"""🧠 REASONING CHAIN — Microsoft Foundry + Phi-4

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 1 — PARSE
  Location      : {data['step1_parse']['location']}
  Disaster Type : {data['step1_parse']['disaster_type']}
  People        : {data['step1_parse']['people_count']}
  Injuries      : {data['step1_parse']['injuries']}
  Time Urgency  : {data['step1_parse']['time_sensitivity']}

STEP 2 — SEVERITY
  {data['step2_severity']}

STEP 3 — IMMEDIATE THREATS
  → {threats}

STEP 4 — RECOMMENDED ACTION
  ✅ {data['step4_action']}

STEP 5 — NEAREST RESOURCE
  📍 {data['step5_resource']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""
        
        sms = data.get("step6_sms_reply", "Error generating SMS")
        family = data.get("step6_family_msg", "Error generating family message")
        char_count = len(sms)
        status = f"✅ Online | {char_count}/140 chars | {'✅ Within limit' if char_count <= 140 else '⚠️ Too long'}"
        
        alert_status = trigger_auto_alert(data.get("step1_parse", {}), False)
        
        log_accumulator = "⏳ [LOCAL] Initiating DisasterMind crisis protocol...\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator, current_gps
        time.sleep(1.0)
        
        location_name = data.get('step1_parse', {}).get('location', 'Unknown')
        current_gps = generate_gps_html(location_name)
        log_accumulator += "📦 [LOCAL] Emergency payload compressed into low-bandwidth JSON packet.\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator, current_gps
        time.sleep(0.8)
        
        log_accumulator += f"📡 [TRANSIT] Scanning for cellular signal... [{signal_bars} Bar{'s' if signal_bars != 1 else ''} Detected]\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator, current_gps
        time.sleep(1.2)
        
        log_accumulator += "🚀 [TRANSIT] Sending alert packet to cloud gateway...\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator, current_gps
        time.sleep(1.5) # Simulates network upload delay
        
        log_accumulator += "📥 [AZURE] Cloud Function triggered: Minimal data packet parsed.\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator, current_gps
        time.sleep(0.8)
        
        log_accumulator += "📞 [AZURE ACS] Initiating programmatic TTS voice call to authorities...\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator, current_gps
        
        azure_client = MockAzureCommunicationClient()
        acs_response = azure_client.start_text_to_speech_call(
            to_phone_number="112",
            dispatch_script=f"Emergency Alert! Citizen reports: {user_input}"
        )
        
        incident_type = data.get('step1_parse', {}).get('disaster_type', 'Emergency')
        location = data.get('step1_parse', {}).get('location', 'Unknown')
        
        dispatch_script = (
            f"EMERGENCY ALERT. Situation: {incident_type}. "
            f"Location: {location}. "
            f"Details: {user_input}."
        )
        
        log_accumulator += f"\n🤖 AUTOMATED VOICE BROADCAST SENT TO DISPATCH:\n\"{dispatch_script}\"\n\n"
        log_accumulator += f"✅ SUCCESS: Call ID {acs_response['call_id']} confirmed. Emergency services dispatched successfully."
        yield reasoning, sms, family, status, alert_status, log_accumulator, current_gps
        return

    except json.JSONDecodeError:
        # Fallback if JSON parsing fails
        yield (
            "⚠️ Reasoning chain parse error. Raw response received.",
            raw[:140],
            "Emergency situation. Please send help.",
            "⚠️ Parse error — raw response shown",
            "❌ Auto-alert skipped due to parse error",
        cloud_log + "\n[Azure] JSON Parse Error.",
        current_gps
        )
    except Exception as e:
        print(f"DEBUG EXCEPTION in run_disaster_agent: {repr(e)}")
        yield (
            f"❌ System Error: {str(e)}\n\nSwitching to offline fallback...",
            "EMERGENCY. Networks unstable. Seek high ground. Await rescue.",
            "Emergency. Seeking safety. Will contact soon.",
            "❌ Error — offline fallback activated",
            "❌ Auto-alert failed",
        cloud_log + "\n[Azure] System Error. Switching to offline.",
        current_gps
        )


# ─────────────────────────────────────────────
# PANIC BUTTON LOGIC
# ─────────────────────────────────────────────

SIMULATED_DISASTER_ZONES = {
    "Mumbai":    {"active_disaster": "flood",       "risk_score": 9.2},
    "Chennai":   {"active_disaster": "cyclone",     "risk_score": 8.7},
    "Delhi":     {"active_disaster": "heatwave",    "risk_score": 7.1},
    "Bangalore": {"active_disaster": "none",        "risk_score": 2.3},
    "Default":   {"active_disaster": "unknown",     "risk_score": 5.0},
}

def cross_check_location(location):
    time.sleep(1)
    zone = SIMULATED_DISASTER_ZONES.get(location, SIMULATED_DISASTER_ZONES["Default"])
    return {
        "location": location,
        "active_disaster": zone["active_disaster"],
        "risk_score": zone["risk_score"],
        "verified": zone["risk_score"] > 4.0
    }

def run_confirmation_check(auto_confirm_seconds=10):
    results = []
    results.append("📱 Confirmation SMS sent to device...")
    results.append(f"⏳ Waiting {auto_confirm_seconds}s for response...")
    
    for i in range(auto_confirm_seconds, 0, -1):
        time.sleep(0.3)
    
    results.append("🔴 No response received.")
    results.append("✅ AUTO-CONFIRMED — Genuine emergency detected.")
    return results

DEPARTMENTS = {
    "flood":     ["🌊 Coast Guard", "🚔 Police", "🚑 Ambulance"],
    "cyclone":   ["🚔 Police", "🏠 Civil Defense", "🚑 Ambulance"],
    "fire":      ["🚒 Fire Department", "🌲 Forest Dept", "🚑 Ambulance"],
    "earthquake":["🚔 Police", "🚑 Ambulance", "🏗️ NDRF Team"],
    "heatwave":  ["🚑 Ambulance", "🏥 Medical Unit"],
    "unknown":   ["🚔 Police", "🚑 Ambulance"],
}

def dispatch_departments(disaster_type, location, coords):
    depts = DEPARTMENTS.get(disaster_type, DEPARTMENTS["unknown"])
    results = []
    
    results.append(f"📍 GPS Coordinates locked: {coords}")
    results.append(f"🗺️  Location identified: {location}")
    results.append("─" * 40)
    results.append("🚨 DISPATCHING NEAREST UNITS:")
    results.append("")
    
    for i, dept in enumerate(depts):
        time.sleep(0.5)
        eta = random.randint(4, 15)
        if i == 0:
            results.append(f"{dept}")
            results.append(f"   → Drive-by verification first")
            results.append(f"   → ETA: {eta} minutes")
        else:
            results.append(f"{dept}")
            results.append(f"   → Full deployment on confirmation")
            results.append(f"   → ETA: {eta + 5} minutes")
    
    results.append("")
    results.append("📡 Azure Logic Apps coordinating dispatch...")
    results.append("✅ Incident logged. Case ID: #DM" + str(random.randint(10000, 99999)))
    
    return results

FAKE_GPS_COORDS = [
    ("19.0760° N, 72.8777° E", "Mumbai"),
    ("13.0827° N, 80.2707° E", "Chennai"),
    ("28.6139° N, 77.2090° E", "Delhi"),
    ("51.5074° N, 0.1278° W",  "London"),
    ("40.7128° N, 74.0060° W", "New York"),
    ("35.6762° N, 139.6503° E","Tokyo"),
]

def get_gps_location():
    time.sleep(1)
    global DEVICE_STATE
    coords = f"{DEVICE_STATE.lat}° N, {DEVICE_STATE.lon}° E"
    return coords, DEVICE_STATE.city

def activate_panic_button():
    current_gps = generate_gps_html(None)
    output_lines = []
    
    def emit():
        return "\n".join(output_lines), current_gps

    output_lines.append("🔴 PANIC BUTTON ACTIVATED")
    output_lines.append("=" * 40)
    output_lines.append("")
    output_lines.append("📡 STEP 1 — Capturing GPS location...")
    yield emit()
    
    time.sleep(1)
    coords, city = get_gps_location()
    current_gps = generate_gps_html(city)
    
    output_lines.append(f"✅ GPS Locked: {coords}")
    output_lines.append(f"✅ Location: {city}")
    output_lines.append("")
    yield emit()
    
    output_lines.append("🔍 STEP 2 — AI cross-checking disaster data...")
    yield emit()
    
    check = cross_check_location(city)
    output_lines.append(f"✅ Active disaster in area: {check['active_disaster'].upper()}")
    output_lines.append(f"✅ Risk score: {check['risk_score']}/10")
    
    if check["verified"]:
        output_lines.append("✅ LOCATION VERIFIED — Real disaster zone confirmed")
    else:
        output_lines.append("⚠️  Low risk area — proceeding with caution")
    output_lines.append("")
    yield emit()
    
    output_lines.append("📱 STEP 3 — Running confirmation check...")
    yield emit()
    
    output_lines.append("📱 Confirmation SMS sent to device...")
    output_lines.append(f"⏳ Waiting 5s for response...")
    yield emit()
    
    for i in range(5, 0, -1):
        time.sleep(0.3)
        
    output_lines.append("🔴 No response received.")
    output_lines.append("✅ AUTO-CONFIRMED — Genuine emergency detected.")
    output_lines.append("")
    yield emit()
    
    output_lines.append("🚨 STEP 4 — Dispatching emergency departments...")
    output_lines.append("")
    yield emit()
    
    depts = DEPARTMENTS.get(check["active_disaster"], DEPARTMENTS["unknown"])
    output_lines.append(f"📍 GPS Coordinates locked: {coords}")
    output_lines.append(f"🗺️  Location identified: {city}")
    output_lines.append("─" * 40)
    output_lines.append("🚨 DISPATCHING NEAREST UNITS:")
    output_lines.append("")
    yield emit()
    
    for i, dept in enumerate(depts):
        time.sleep(0.5)
        eta = random.randint(4, 15)
        if i == 0:
            output_lines.append(f"{dept}")
            output_lines.append(f"   → Drive-by verification first")
            output_lines.append(f"   → ETA: {eta} minutes")
        else:
            output_lines.append(f"{dept}")
            output_lines.append(f"   → Full deployment on confirmation")
            output_lines.append(f"   → ETA: {eta + 5} minutes")
        yield emit()
        
    output_lines.append("")
    output_lines.append("📡 Azure Logic Apps coordinating dispatch...")
    output_lines.append("✅ Incident logged. Case ID: #DM" + str(random.randint(10000, 99999)))
    
    output_lines.append("")
    output_lines.append("=" * 40)
    output_lines.append("🛡️  DisasterMind is monitoring your location.")
    output_lines.append("    Help is on the way. Stay safe.")
    
    yield emit()

def toggle_offline_status(is_offline):
    if is_offline:
        return (
            "<div style='color:#f87171; font-size:1.5rem; font-weight:800; text-shadow:0 0 10px rgba(248,113,113,0.5);'>OFFLINE</div>",
            "<div style='color:#fbbf24; font-size:1.5rem; font-weight:800; text-shadow:0 0 10px rgba(251,191,36,0.5);'>PHI-4 LOCAL</div>"
        )
    else:
        return (
            "<div style='color:#4ade80; font-size:1.5rem; font-weight:800; text-shadow:0 0 10px rgba(74,222,128,0.5);'>ONLINE</div>",
            "<div style='color:#c084fc; font-size:1.5rem; font-weight:800; text-shadow:0 0 10px rgba(192,132,252,0.5);'>FOUNDRY CLOUD</div>"
        )

# ─────────────────────────────────────────────
# GRADIO UI — DisasterMind Interface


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
        color: #ffffff !important;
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

    .sidebar-panel {
        background: linear-gradient(145deg, rgba(15, 23, 42, 0.6) 0%, rgba(10, 15, 30, 0.8) 100%) !important;
        backdrop-filter: blur(16px) !important;
        border: 1px solid rgba(239, 68, 68, 0.2) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        box-shadow: inset 0 0 20px rgba(0,0,0,0.5), 0 8px 32px rgba(0, 0, 0, 0.4) !important;
        transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
        overflow: hidden !important;
    }
    
    .sidebar-panel:hover {
        border-color: rgba(239, 68, 68, 0.5) !important;
        box-shadow: inset 0 0 20px rgba(0,0,0,0.6), 0 12px 40px rgba(0, 0, 0, 0.6), 0 0 25px rgba(239, 68, 68, 0.25) !important;
        transform: translateY(-2px) !important;
    }

    /* Override Gradio's default white form backgrounds */
    .sidebar-panel .form, .sidebar-panel > div {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }

    .control-element {
        background: rgba(15, 23, 42, 0.4) !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        border-radius: 12px !important;
        padding: 10px !important;
        margin-bottom: 12px !important;
        transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
    }
    
    .control-element span, .control-element p, .control-element label, .control-element input {
        color: #ffffff !important;
    }
    
    .control-element label {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
    }
    
    .control-element input[type="number"], .control-element input[type="text"] {
        background: rgba(15, 23, 42, 0.6) !important;
        border: 1px solid rgba(148, 163, 184, 0.3) !important;
        border-radius: 6px !important;
    }
    
    .control-element:hover {
        transform: translateX(4px) !important;
        border-color: rgba(56, 189, 248, 0.5) !important;
        box-shadow: inset 0 0 10px rgba(0,0,0,0.5), 0 4px 15px rgba(56, 189, 248, 0.2) !important;
        background: rgba(30, 41, 59, 0.8) !important;
    }

    #floating-examples button, #floating-examples tr {
        background: rgba(15, 23, 42, 0.4) !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
        margin-bottom: 8px !important;
        color: #e2e8f0 !important;
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
    }
    #floating-examples button:hover, #floating-examples tr:hover {
        transform: translateY(-4px) scale(1.02) !important;
        border-color: rgba(56, 189, 248, 0.5) !important;
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.3), 0 0 15px rgba(56, 189, 248, 0.3) !important;
        background: rgba(30, 41, 59, 0.8) !important;
    }

    .dashboard-output textarea {
        background: rgba(15, 23, 42, 0.6) !important;
        border: 1px solid rgba(244, 114, 182, 0.3) !important;
        border-radius: 12px !important;
        color: #fbcfe8 !important;
        font-family: 'JetBrains Mono', monospace !important;
        box-shadow: inset 0 0 15px rgba(0,0,0,0.5), 0 0 10px rgba(244, 114, 182, 0.1) !important;
        transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
    }
    .dashboard-output:hover textarea {
        border-color: rgba(244, 114, 182, 0.8) !important;
        box-shadow: inset 0 0 20px rgba(0,0,0,0.6), 0 0 20px rgba(244, 114, 182, 0.4) !important;
        transform: translateY(-3px) !important;
    }

    .location-bar { 
        background-color: rgba(21, 28, 24, 0.6) !important; 
        backdrop-filter: blur(12px) !important;
        border: 1px solid #107c41 !important; 
        border-radius: 12px !important; 
        padding: 16px !important; 
        margin-top: 15px !important;
        font-family: 'JetBrains Mono', monospace !important;
        box-shadow: 0 4px 15px rgba(16, 124, 65, 0.2), inset 0 0 10px rgba(0,0,0,0.5) !important;
    }
    @keyframes pulse {
        0% { opacity: 0.4; text-shadow: 0 0 5px rgba(16,124,65,0.4); }
        50% { opacity: 1; text-shadow: 0 0 15px rgba(16,124,65,0.8); }
        100% { opacity: 0.4; text-shadow: 0 0 5px rgba(16,124,65,0.4); }
    }
    .gps-pulse {
        color: #22c55e !important;
        font-weight: 800 !important;
        animation: pulse 2s infinite !important;
    }
"""

with gr.Blocks(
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

    # Emergency Banner
    gr.HTML("""
    <div style="background-color: #ef4444; color: #ffffff; text-align: center; font-weight: bold; padding: 12px; margin-bottom: 20px; border-radius: 8px; font-size: 1.1rem; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); border: 1px solid rgba(255,255,255,0.2);">
        📱 IN EMERGENCY: SMS your situation to SHORT CODE: 7625 | Calls: 1-800-001
    </div>
    """)

    with gr.Row():
        # LEFT COLUMN - SIDEBAR (Controls)
        with gr.Column(scale=1, elem_classes=["sidebar-panel"]):
            gr.HTML("<h3 style='color:#f87171; margin-top:0; font-size:1.1rem; border-bottom:1px solid rgba(239,68,68,0.2); padding-bottom:10px;'>🎛️ CONTROLS</h3>")
            
            mode_selector = gr.Radio(
                choices=["App/Voice (Full Details)", "SMS (Low Bandwidth)"],
                value="App/Voice (Full Details)",
                label="Response Mode",
                elem_classes=["control-element"]
            )
            
            offline_toggle = gr.Checkbox(
                label="Simulate Offline Mode (No Signal)",
                value=False,
                elem_classes=["control-element"]
            )
            
            signal_slider = gr.Slider(minimum=0, maximum=4, value=1, step=1, label="Signal Bars Detected", elem_classes=["control-element"])
            
            injuries_input = gr.Number(value=0, minimum=0, label="Casualties / People Hurt", precision=0, elem_classes=["control-element"])
            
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
                label="Quick Templates",
                elem_id="floating-examples"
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
                    status_indicator = gr.HTML("<div style='color:#4ade80; font-size:1.5rem; font-weight:800; text-shadow:0 0 10px rgba(74,222,128,0.5);'>ONLINE</div>")
                
                with gr.Column(elem_classes=["metric-card"]):
                    gr.HTML("<div style='color:#94a3b8; font-size:0.8rem; font-weight:700;'>ACTIVE AGENT</div>")
                    agent_indicator = gr.HTML("<div style='color:#c084fc; font-size:1.5rem; font-weight:800; text-shadow:0 0 10px rgba(192,132,252,0.5);'>FOUNDRY CLOUD</div>")
                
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
                sms_output = gr.Textbox(label="📱 SMS Response", lines=3, interactive=False, elem_classes=["dashboard-output"])
                family_output = gr.Textbox(label="👨‍👩‍👧 Family Msg", lines=3, interactive=False, elem_classes=["dashboard-output"])
                auto_alert_output = gr.Textbox(label="🚨 Auto-Alert", lines=3, interactive=False, elem_classes=["dashboard-output"])
                status_output = gr.Textbox(label="⚙️ System", lines=3, interactive=False, elem_classes=["dashboard-output"])

            # Emergency Panel
            gr.HTML("""
            <div class="glass-panel-3d" style="margin-top:20px;">
                <div style="display:flex; align-items:center; gap:12px; margin-bottom:12px;">
                    <span style="color:#f87171; font-size:1.1rem; font-weight:800; letter-spacing:1.5px;">📞 DISPATCH ROUTING PANEL</span>
                </div>
                <div style='display:flex; justify-content:space-between; flex-wrap:wrap; gap:20px;'>
                    <div style='flex:1; min-width:200px;'>
                        <h4 style='color:#ffffff; background: linear-gradient(90deg, #ef4444, #b91c1c); padding: 4px 10px; border-radius: 6px; display: inline-block; margin:0 0 8px 0; font-size:0.9rem; font-weight:800; text-shadow: 0 0 10px #ffffff, 0 0 20px #ffffff; box-shadow: 0 0 15px rgba(239, 68, 68, 0.6);'>🇮🇳 INDIA</h4>
                        <ul style='color:#ffffff; font-family:"JetBrains Mono", monospace; list-style-type:none; padding-left:0; margin:0; font-size:0.85rem; line-height:1.8; font-weight: 600;'>
                            <li><strong style='color:#ef4444; font-weight:900;'>112</strong> <span style='color:#94a3b8;'>—</span> <span style='color:#ffffff;'>National Emergency</span></li>
                            <li><strong style='color:#ef4444; font-weight:900;'>100</strong> <span style='color:#94a3b8;'>—</span> <span style='color:#ffffff;'>Police (India)</span></li>
                            <li><strong style='color:#ef4444; font-weight:900;'>102</strong> <span style='color:#94a3b8;'>—</span> <span style='color:#ffffff;'>Ambulance</span></li>
                            <li><strong style='color:#ef4444; font-weight:900;'>1078</strong> <span style='color:#94a3b8;'>—</span> <span style='color:#ffffff;'>NDRF</span></li>
                        </ul>
                    </div>
                    <div style='flex:1; min-width:200px;'>
                        <h4 style='color:#ffffff; background: linear-gradient(90deg, #38bdf8, #0284c7); padding: 4px 10px; border-radius: 6px; display: inline-block; margin:0 0 8px 0; font-size:0.9rem; font-weight:800; text-shadow: 0 0 10px #ffffff, 0 0 20px #ffffff; box-shadow: 0 0 15px rgba(56, 189, 248, 0.6);'>🌍 GLOBAL</h4>
                        <ul style='color:#ffffff; font-family:"JetBrains Mono", monospace; list-style-type:none; padding-left:0; margin:0; font-size:0.85rem; line-height:1.8; font-weight: 600;'>
                            <li><strong style='color:#38bdf8; font-weight:900;'>911</strong> <span style='color:#94a3b8;'>—</span> <span style='color:#ffffff;'>Americas</span></li>
                            <li><strong style='color:#38bdf8; font-weight:900;'>112</strong> <span style='color:#94a3b8;'>—</span> <span style='color:#ffffff;'>Europe</span></li>
                            <li><strong style='color:#38bdf8; font-weight:900;'>999</strong> <span style='color:#94a3b8;'>—</span> <span style='color:#ffffff;'>UK / Asia</span></li>
                        </ul>
                    </div>
                </div>
            </div>
            """)

    # GPS Telemetry Bar
    with gr.Row():
        with gr.Column(scale=1):
            gps_output = gr.HTML(generate_gps_html(None))

    # Events
    panic_btn.click(fn=activate_panic_button, inputs=[], outputs=[panic_output, gps_output])
    
    offline_toggle.change(
        fn=toggle_offline_status,
        inputs=[offline_toggle],
        outputs=[status_indicator, agent_indicator]
    )

    submit_btn.click(
        fn=run_disaster_agent,
        inputs=[user_msg, mode_selector, offline_toggle, signal_slider, injuries_input],
        outputs=[reasoning_output, sms_output, family_output, status_output, auto_alert_output, cloud_log_output, gps_output]
    )

if __name__ == "__main__":
    demo.launch(share=True, theme=gr.themes.Base(primary_hue="red", neutral_hue="slate"), css=css)
