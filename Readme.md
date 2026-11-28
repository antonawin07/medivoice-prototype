# 💊 MediVoice: Voice First Medication Assistant for Indian Seniors

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://medivoice-prototype-007.streamlit.app)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-yellow?logo=python)](https://www.python.org/)

MediVoice is an AI-powered, voice first medication assistant designed specifically for the 31 million elderly Indians who struggle with literacy, vision impairment, or complex digital interfaces. It enables seniors to log doses, request refills, and receive health reminders using natural speech in Hindi, Tamil, Bengali, Marathi, and English.

#Quick Start 

You can run this prototype locally with a single command. No Python installation or API keys required.

Option 1: Docker (Recommended)
This method ensures a consistent environment identical to our production build.

```bash
# 1. Clone the repository
git clone https://github.com/antonawin07/medivoice-prototype.git
cd medivoice-prototype

# 2. Build and run the container
docker compose up --build

# 3. Open your browser
# The app will be available at: http://localhost:8501
```

Option 2: Local Python Environment
If you prefer running natively without Docker:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the Streamlit app
streamlit run app.py
```

# Live Demo
Try the live prototype hosted on Streamlit Cloud:
   https://medivoice-prototype-007.streamlit.app/

> Note: The live demo uses CPU only inference. Processing may take 5-10 seconds depending on server load.

#Tech Stack & Architecture

| Component | Technology | Purpose |
| Frontend | Streamlit | Rapid UI development with native audio support |
| Speech-to-Text | OpenAI Whisper (Tiny) | Offline capable multilingual transcription |
| Text-to-Speech | gTTS | Natural sounding voice responses in 5+ languages |
| Language Detection | langdetect | Autodetects user's spoken language |
| Database | SQLite (via Python) | Lightweight, persistent local storage for dose logs |
| Containerization | Docker + Compose | Reproducible builds across Windows/Mac/Linux |
| Audio Processing | streamlit-webrtc | Browser-based microphone access for cloud deployment |

#Key Architectural Decisions
-   CPU Only Inference: Optimized for low-resource environments and cost-effective cloud hosting.
-   Confidence Thresholding: Commands below 70% confidence trigger a "Please repeat" safety mechanism to prevent incorrect medication logging.
-   Stateless Design: All user state is managed via Streamlit session state, enabling easy scaling.
-   
#Problem & Solution

#The Problem
-   31 Million elderly Indians miss 40% of their medication doses daily.
-   Existing apps require high literacy, small text interaction, and complex navigation.
-   Language barriers prevent adoption of English-centric health tools.

#The MediVoice Solution
-   Zero Touch Interface: Speak naturally; no typing or tapping required.
-   Multilingual Core: Supports Hindi, Tamil, Bengali, Marathi, and English out-of-the-box.
-   Safety First: Confidence scoring prevents accidental dose logging from background noise.
-   Offline Capable: Whisper Tiny model runs locally without internet after initial download.

#Manual Testing Checklist
- [x] Voice recording works in Chrome/Edge/Firefox
- [x] Transcription accuracy >85% for clear speech in all 5 supported languages
- [x] Dose logging persists across page refreshes
- [x] Refill requests generate correct confirmation messages
- [x] Low confidence inputs trigger appropriate retry prompts
- [x] Docker build completes successfully on Windows WSL2
- [x] Streamlit Cloud deployment renders correctly

#Known Limitations
-   Whisper Tiny model may struggle with heavy regional accents or background noise.
-   streamlit-webrtc requires HTTPS in production (handled automatically by Streamlit Cloud).
-   Audio processing latency is ~3-5 seconds on free-tier cloud instances.

---

## 📄 License
This project is licensed under the MIT License for educational and hackathon purposes.

---

## 👥 Team
**Antonawin07** - Full Stack Developer & AI Engineer

*Built for Round 2 Hackathon Submission - November 2026*
