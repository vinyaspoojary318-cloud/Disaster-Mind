import sys

target_logic = """        azure_client = MockAzureCommunicationClient()
        acs_response = azure_client.start_text_to_speech_call(
            to_phone_number="112", # National Emergency Number India
            dispatch_script=f"Emergency Alert! Citizen reports: {user_input}"
        )
        cloud_log_acs = (
            "📡 Signal Found! Syncing packet with cloud...\\n"
            f"📥 [AZURE AUTH] Connection authenticated via: {azure_client.connection_string[:15]}...\\n"
            f"📞 [AZURE ACS] Initiating programmatic TTS call to emergency services...\\n"
            f"✅ [SUCCESS] Call ID {acs_response['call_id']} confirmed. Responders dispatched."
        )
        yield reasoning, sms, family, status, alert_status, cloud_log_acs
        return"""

replacement_logic = """        log_accumulator = "⏳ [LOCAL] Initiating DisasterMind crisis protocol...\\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator
        time.sleep(1.0)
        
        log_accumulator += "📦 [LOCAL] Emergency payload compressed into low-bandwidth JSON packet.\\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator
        time.sleep(0.8)
        
        log_accumulator += f"📡 [TRANSIT] Scanning for cellular signal... [{signal_bars} Bar{'s' if signal_bars != 1 else ''} Detected]\\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator
        time.sleep(1.2)
        
        log_accumulator += "🚀 [TRANSIT] Sending alert packet to cloud gateway...\\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator
        time.sleep(1.5) # Simulates network upload delay
        
        log_accumulator += "📥 [AZURE] Cloud Function triggered: Minimal data packet parsed.\\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator
        time.sleep(0.8)
        
        log_accumulator += "📞 [AZURE ACS] Initiating programmatic TTS voice call to authorities...\\n"
        yield reasoning, sms, family, status, alert_status, log_accumulator
        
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
        
        log_accumulator += f"\\n🤖 AUTOMATED VOICE BROADCAST SENT TO DISPATCH:\\n\\"{dispatch_script}\\"\\n\\n"
        log_accumulator += f"✅ SUCCESS: Call ID {acs_response['call_id']} confirmed. Emergency services dispatched successfully."
        yield reasoning, sms, family, status, alert_status, log_accumulator
        return"""

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(target_logic, replacement_logic)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Animation logic injected successfully.")
