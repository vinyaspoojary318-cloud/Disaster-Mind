
# 🚨 DisasterMind — AI Emergency Triage Agent

> **"When networks fail and lives are at stake, DisasterMind reasons fast."**

[![Microsoft Foundry](https://img.shields.io/badge/Built%20with-Microsoft%20Foundry-0078D4?style=flat-square)](https://ai.azure.com)
[![Phi-4](https://img.shields.io/badge/Model-Phi--4-purple?style=flat-square)](https://azure.microsoft.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Hackathon](https://img.shields.io/badge/Microsoft-Agents%20League%20Hackathon-orange?style=flat-square)](https://innovationstudio.microsoft.com)

---

## 🌍 The Problem

Every year, millions of people are trapped in natural disasters — floods, earthquakes, wildfires. In those critical first minutes:

- **4G/5G networks collapse** under load
- **People panic** and can't think clearly
- **Emergency services are overwhelmed**
- **SMS still works** when everything else fails

There is no AI agent today that reasons step-by-step through a crisis and delivers life-saving instructions over SMS or voice — especially offline.

**DisasterMind solves this.**

---

## 💡 What is DisasterMind?

DisasterMind is a **multi-step reasoning emergency triage agent** built on **Microsoft Foundry + Phi-4**. 

A person in danger sends one SMS or speaks one sentence. DisasterMind:

1. Parses their location and disaster type
2. Classifies severity (CRITICAL / HIGH / MODERATE)
3. Identifies the top 2 immediate threats
4. Determines: shelter-in-place OR evacuate
5. Finds nearest emergency resource
6. Responds in **under 140 characters** with one clear action

**No app download. No internet required. Just one SMS.**

---

## 🏗️ Architecture

```
User SMS / Voice Input
        ↓
Azure Communication Services (SMS Gateway)
        ↓
Python FastAPI Backend
        ↓
Microsoft Foundry — Phi-4 Reasoning Agent
        ↓
6-Step Reasoning Chain (visible to judges)
        ↓
SMS Reply (≤140 chars) + Voice TTS Output
        ↓
Offline Fallback: ONNX Runtime + Cached Shelter Data
```

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🧠 **Multi-Step Reasoning** | Phi-4 reasons through 6 visible steps before responding |
| 📱 **SMS Triage** | Works on any phone, no internet, no app needed |
| 🎙️ **Voice Interface** | React frontend with Azure Speech SDK for hands-free use |
| ✈️ **Offline Mode** | ONNX Runtime runs Phi-4 locally when networks are down |
| 🌐 **Global Ready** | Works for floods, earthquakes, wildfires — any country |

---

## 🔧 Tech Stack

- **AI Model:** Microsoft Phi-4 via Microsoft Foundry
- **Backend:** Python + FastAPI
- **Frontend:** React + Azure AI Speech SDK
- **SMS Gateway:** Azure Communication Services
- **Offline Runtime:** ONNX Runtime Mobile
- **Voice Output:** Azure Text-to-Speech
- **Maps:** Bing Maps API (online) / Cached GeoJSON (offline)

---

## 🚀 Getting Started

### Prerequisites
```bash
Python 3.10+
Node.js 18+
Azure account (free tier works)
```

### Installation
```bash
# Clone the repo
git clone https://github.com/vinyaspoojary318-cloud/DisasterMind
cd DisasterMind

# Backend setup
cd backend
pip install -r requirements.txt
cp .env.example .env
# Add your Azure + Foundry keys to .env

# Start backend
uvicorn main:app --reload

# Frontend setup
cd ../frontend
npm install
npm start
```

---

## 🧠 The Reasoning Chain

Every response DisasterMind generates follows this visible chain:

```
[STEP 1 - PARSE]    → Extract location, disaster type, injuries, people count
[STEP 2 - CLASSIFY] → Severity: CRITICAL / HIGH / MODERATE
[STEP 3 - THREAT]   → Top 2 immediate physical dangers
[STEP 4 - ROUTE]    → Shelter-in-place OR evacuate (never both)
[STEP 5 - RESOURCE] → Nearest emergency resource type
[STEP 6 - RESPOND]  → SMS reply ≤140 characters, one action verb
```

**Example:**

Input SMS:
```
Flood water rising, stuck on roof at 12 Broad St, 2 people
```

Reasoning Chain:
```json
{
  "step1_parse": {
    "location": "12 Broad St",
    "disaster": "flood",
    "people": 2,
    "injuries": "none reported"
  },
  "step2_severity": "CRITICAL",
  "step3_threats": ["rising water", "electrical hazards"],
  "step4_action": "SHELTER",
  "step5_resource": "Coast Guard / Water Rescue",
  "sms_reply": "STAY ON ROOF. Away from power lines. Coast Guard dispatched to Broad St. Do NOT enter water.",
  "chars": 89
}
```

---

## 🎬 Demo

> 📹 *Demo video link will be added before June 14 deadline*

**The Airplane Mode Moment:** In our demo, we switch the phone to Airplane Mode mid-video. DisasterMind continues functioning using the offline Phi-4 ONNX model — no cloud, no internet, still saving lives.

---

## 🗺️ Dual Mode Operation

### 🟢 Online Mode
- Azure OpenAI Service
- Live Bing Maps for real-time shelter locations
- Azure Communication Services for SMS
- Azure Text-to-Speech for voice output

### 🔴 Offline Mode (The Differentiator)
- Phi-4 runs locally via **ONNX Runtime Mobile**
- Cached static shelter database (GeoJSON)
- Device speakers for audio output
- Zero cloud dependency

---

## 📁 Project Structure

```
DisasterMind/
├── backend/
│   ├── main.py              # FastAPI app + SMS webhook
│   ├── agent.py             # Phi-4 reasoning agent
│   ├── sms_handler.py       # Azure Communication Services
│   ├── offline_agent.py     # ONNX Runtime fallback
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main voice interface
│   │   ├── VoiceButton.jsx  # Tap to speak component
│   │   └── ReasoningPanel.jsx # Live reasoning chain display
│   └── package.json
├── data/
│   └── shelters.geojson     # Cached offline shelter data
└── README.md
```

---

## 🏆 Hackathon Track

**Microsoft Agents League Hackathon — Reasoning Agents Track**

This project demonstrates deep multi-step reasoning using Microsoft Foundry + Phi-4 to solve a real, global, life-critical problem. Every response is the result of a 6-step reasoning chain — not a simple lookup.

---

## 👤 Author

**Vinyas Poojary** — Solo indie founder, building AI products for real-world impact.

- GitHub: [@vinyaspoojary318-cloud](https://github.com/vinyaspoojary318-cloud)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
