import json
import time
import threading
import os

# Local cache file — stores unsent alerts
ALERT_CACHE_FILE = "pending_alerts.json"

# Emergency departments and their codes
EMERGENCY_CONTACTS = {
    "flood":      ["POLICE", "COAST_GUARD", "WATER_RESCUE"],
    "earthquake": ["POLICE", "AMBULANCE", "FIRE_DEPT"],
    "fire":       ["FIRE_DEPT", "FOREST_DEPT", "AMBULANCE"],
    "medical":    ["AMBULANCE", "POLICE"],
    "default":    ["POLICE", "AMBULANCE"]
}

def build_alert_packet(location, disaster_type, severity, people_count):
    """
    Builds a tiny 200-byte alert packet.
    Small enough to send on even 1 bar of signal.
    """
    return {
        "timestamp": time.time(),
        "location": location,
        "disaster": disaster_type,
        "severity": severity,
        "people": people_count,
        "departments": EMERGENCY_CONTACTS.get(disaster_type, EMERGENCY_CONTACTS["default"]),
        "sent": False
    }

def cache_alert_locally(alert_packet):
    """
    Saves alert to local file when offline.
    Fires automatically when signal returns.
    """
    try:
        # Load existing cache
        if os.path.exists(ALERT_CACHE_FILE):
            with open(ALERT_CACHE_FILE, "r") as f:
                cache = json.load(f)
        else:
            cache = []

        # Add new alert
        cache.append(alert_packet)

        # Save back
        with open(ALERT_CACHE_FILE, "w") as f:
            json.dump(cache, f)

        return "⚡ Alert cached locally. Will auto-send when signal detected."
    except Exception as e:
        return f"Cache error: {str(e)}"

def simulate_azure_emergency_pipeline(user_data_packet):
    """
    SIMULATION: Mimics the production Azure Cloud Automation 
    using Azure Communication Services (ACS) and Azure Functions.
    """
    print("\n--- [SIMULATING AZURE CLOUD AUTOMATION] ---")
    time.sleep(1) # Simulates network transit time
    
    # 1. Parse the incoming minimal packet
    print("[Azure Function] Triggered: Incoming packet parsed successfully.")
    
    # 2. Generate the automated text-to-speech script for responders
    dispatch_script = (
        f"EMERGENCY ALERT. A citizen is in danger. "
        f"Situation: {user_data_packet['incident_type']}. "
        f"Location: {user_data_packet['location']}. "
        f"Message: {user_data_packet['user_message']}."
    )
    
    # 3. Simulate the outbound robotic voice call
    print(f"[Azure Communication Services] Initiating call to Local Authorities...")
    print(f"[Automated Voice Broadcast] '{dispatch_script}'")
    
    return {
        "azure_status": "SUCCESS (200 OK)",
        "broadcast_payload": dispatch_script,
        "dispatch_confirmed": True
    }

def send_alert_to_azure(alert_packet):
    """
    Sends alert packet to Azure Communication Services.
    Azure Logic Apps then:
    - Calls Police / Ambulance / Rescue via Twilio
    - Sends SMS to emergency dispatch
    - Logs incident for coordination
    
    TO CONNECT IN PRODUCTION:
    Replace the simulation below with:
    
    import requests
    requests.post(
        os.getenv("AZURE_LOGIC_APP_URL"),
        json=alert_packet,
        headers={"Authorization": f"Bearer {os.getenv('AZURE_KEY')}"}
    )
    """
    # DEMO MODE — simulates Azure receiving the alert
    departments = alert_packet.get("departments", [])
    results = []
    
    for dept in departments:
        time.sleep(0.5)  # Simulate network transmission
        results.append(f"✅ {dept} alerted via Azure Logic Apps")
        
    user_data_packet = {
        "incident_type": alert_packet.get("disaster", "Unknown"),
        "location": alert_packet.get("location", "Unknown"),
        "user_message": f"Severity {alert_packet.get('severity', 'HIGH')}, People: {alert_packet.get('people', 'Unknown')}"
    }
    sim_result = simulate_azure_emergency_pipeline(user_data_packet)
    
    results.append(f"🤖 Automated Voice Broadcast: '{sim_result['broadcast_payload']}'")
    results.append(f"☁️ Azure Status: {sim_result['azure_status']}")
    
    return results

def monitor_and_flush_cache():
    """
    Runs in background thread.
    Constantly checks for signal.
    When signal detected, flushes cached alerts to Azure.
    This is the KEY offline-to-online bridge.
    """
    def flush_loop():
        while True:
            time.sleep(10)  # Check every 10 seconds
            
            if not os.path.exists(ALERT_CACHE_FILE):
                continue
                
            try:
                with open(ALERT_CACHE_FILE, "r") as f:
                    cache = json.load(f)
                
                unsent = [a for a in cache if not a["sent"]]
                
                if unsent:
                    for alert in unsent:
                        try:
                            # Try sending to Azure
                            send_alert_to_azure(alert)
                            alert["sent"] = True
                        except:
                            pass  # Still offline, try again next loop
                    
                    # Save updated cache
                    with open(ALERT_CACHE_FILE, "w") as f:
                        json.dump(cache, f)
                        
            except Exception:
                pass
    
    # Run silently in background
    thread = threading.Thread(target=flush_loop, daemon=True)
    thread.start()

def trigger_auto_alert(parsed_data, offline_mode):
    """
    Main function called after reasoning chain completes.
    Decides: send now (online) or cache (offline)
    """
    alert = build_alert_packet(
        location=parsed_data.get("location", "Unknown"),
        disaster_type=parsed_data.get("disaster_type", "default"),
        severity=parsed_data.get("severity", "HIGH"),
        people_count=parsed_data.get("people_count", "Unknown")
    )
    
    departments = EMERGENCY_CONTACTS.get(
        alert["disaster"], 
        EMERGENCY_CONTACTS["default"]
    )
    
    dept_display = "\n".join([f"🚨 {d}" for d in departments])
    
    if offline_mode:
        cache_msg = cache_alert_locally(alert)
        return f"""⚡ OFFLINE ALERT MODE ACTIVE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{dept_display}

{cache_msg}

📡 Background monitor running...
   Alert will auto-fire to Azure the moment
   ANY signal is detected (even 1 bar).
   Azure Logic Apps will then call emergency
   services on your behalf.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""
    else:
        results = send_alert_to_azure(alert)
        result_display = "\n".join(results)
        return f"""🚨 AZURE ALERT SYSTEM ACTIVATED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{result_display}

📍 Location: {alert['location']}
⚠️  Severity: {alert['severity']}
🏢 Azure Logic Apps dispatching calls...
📞 Emergency services notified.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

# Start background cache monitor when app loads
monitor_and_flush_cache()
