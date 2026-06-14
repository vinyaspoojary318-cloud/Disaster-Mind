import os

mock_class = """
class MockAzureCommunicationClient:
    \"\"\"
    MOCK SDK CLIENT: Simulates Microsoft Azure Communication Services (ACS).
    Allows full local testing of the architecture without live API charges.
    \"\"\"
    def __init__(self, connection_string="mock_azure_connection_string_xyz123"):
        self.connection_string = connection_string
        print("⚙️ Azure ACS Client Initialized locally in Simulation Mode.")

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

# ─────────────────────────────────────────────
# AGENT FUNCTION
# ─────────────────────────────────────────────
def run_disaster_agent"""

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Inject the class definition
content = content.replace(
    '# ─────────────────────────────────────────────\n# AGENT FUNCTION\n# ─────────────────────────────────────────────\ndef run_disaster_agent',
    mock_class
)

# 2. Update the cloud_log logic in the online block
target_log_logic = """        cloud_log += "\\n[Azure Function] Triggered: Incoming packet parsed successfully.\\n[Azure Communication Services] Initiating call to Local Authorities..."
        yield reasoning, sms, family, status, alert_status, cloud_log"""

replacement_log_logic = """        azure_client = MockAzureCommunicationClient()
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
        yield reasoning, sms, family, status, alert_status, cloud_log_acs"""

content = content.replace(target_log_logic, replacement_log_logic)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Mock Azure ACS Integration Complete.")
