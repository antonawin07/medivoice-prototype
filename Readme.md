#💊 MediVoice: Voice-First Medication Assistant

A hackathon prototype built for Scaler x Wispr Flow Round 2. MediVoice helps elderly Indians manage medications using voice commands in 10+ regional languages, with zero screen interaction required.

#Problem
31 million elderly Indians miss ~40% of daily medication doses due to poor eyesight, arthritis, and low digital literacy. Existing apps require typing and navigation—barriers that exclude the very people who need them most.

#Key Features
- Multi-Language Support: Hindi, Tamil, Bengali, Marathi, Telugu, Kannada, Malayalam, Gujarati, Punjabi, English
- Language Mirroring: Responds in the SAME language spoken by user
- Safety-First Logging: 90% confidence threshold prevents wrong medication logging
- Offline-Capable: Uses local Whisper + gTTS models (no API costs)
- Dockerized: One-command setup for judges/testers

#Quick Start (For Judges)

#Prerequisites
- Docker Desktop installed and running
- Git

#Run Locally
```bash
git clone https://github.com/YOUR_USERNAME/medivoice-prototype.git
cd medivoice-prototype
docker compose up --build
```

Open http://localhost:8501 in your browser.

#Test Without Docker
```bash
pip install -r requirements.txt
streamlit run app.py
```

#Tech Stack
| Component | Tool | Why |
| STT | Whisper (tiny model) | Free, offline, supports Indian accents |
| TTS | gTTS + IndicTTS | Multi-language, no API cost |
| Backend | Python FastAPI | Lightweight, Docker-friendly |
| Frontend | Streamlit | Zero HTML/CSS, rapid prototyping |
| Database | SQLite | Persistent, no server needed |
| Deployment | Streamlit Cloud | Free hosting for live demo |

#Known Limitations (Prototype Scope)
- Response latency: 5-15s on free-tier hosting (model loading time)
- Pharmacy integration: Mocked (prints "Order Confirmed" instead of real API call)
- User auth: Hardcoded single user for demo simplicity
- Low-resource languages (Odia, Assamese): STT works but TTS quality varies

