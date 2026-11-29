import hashlib
import os
import tempfile
import time
from pathlib import Path

import streamlit as st
from voice_engine import VoiceEngine
from language_router import detect_language, get_language_config, format_response
from medication_db import MedicationDB

from language_router import detect_language, get_language_config, format_response
from medication_db import MedicationDB

st.set_page_config(page_title="MediVoice", page_icon="💊", layout="wide")

if "db" not in st.session_state:
    st.session_state.db = MedicationDB(os.getenv("DB_PATH", "meds.db"))
if "voice" not in st.session_state:
    st.session_state.voice = VoiceEngine(model_size=os.getenv("WHISPER_MODEL_SIZE", "tiny"))
if "user_id" not in st.session_state:
    st.session_state.user_id = 1
if "history" not in st.session_state:
    st.session_state.history = []
if "voice_result" not in st.session_state:
    st.session_state.voice_result = None
if "voice_audio_hash" not in st.session_state:
    st.session_state.voice_audio_hash = None
if "action_completed" not in st.session_state:
    st.session_state.action_completed = False


def classify_command(text):
    normalized = text.lower().strip()
    negations = ("didn't take", "did not take", "not taken", "haven't taken", "have not taken")
    if any(phrase in normalized for phrase in negations):
        return None
    if any(phrase in normalized for phrase in ("took", "taken", "le liya", "kha liya", "mutiyile")):
        return "dose"
    if any(phrase in normalized for phrase in ("order", "buy", "kharido", "vaanga", "kinu")):
        return "refill"
    return None


st.title("💊 MediVoice")
st.caption("Voice-first medication assistant for Indian seniors")

with st.sidebar:
    st.header("User Profile")
    st.write("Name: Mr. Sharma")
    st.write("ID: #1 (Prototype)")
    st.write("Languages: Hindi, Tamil, Bengali, Marathi, English")
    st.divider()
    st.subheader("Quick Stats")
    dose_history = st.session_state.db.get_user_history(st.session_state.user_id)
    st.metric("Doses Logged", len(dose_history))
    st.metric("Last Dose", dose_history[0]["taken_at"][:16] if dose_history else "None")

col1, col2 = st.columns([2, 1])

from streamlit_webrtc import webrtc_streamer, AudioProcessorBase
import numpy as np
import av
import soundfile as sf

class MicRecorder(AudioProcessorBase):
    def __init__(self):
        self.frames = []
        self.resampler = av.AudioResampler(
            format="s16", layout="mono", rate=16000
        )

    async def recv_queued(self, frames):
        for frame in frames:
            converted_frames = self.resampler.resample(frame)
            self.frames.extend(
                converted.to_ndarray().reshape(-1)
                for converted in converted_frames
            )
        return frames
    
with col1:
    st.subheader("Speak to MediVoice")
    
    ctx = webrtc_streamer(
        key="voice-recorder",
        audio_processor_factory=MicRecorder,
        media_stream_constraints={"audio": True, "video": False},
        rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
    )  
    
    if ctx.state.playing:
        st.info("🔴 Recording active...")
        
        if st.button("🛑 Stop & Process"):
            if ctx.audio_processor and hasattr(ctx.audio_processor, 'frames') and ctx.audio_processor.frames:
                import numpy as np
        
                audio_data = np.concatenate(ctx.audio_processor.frames)
                audio_bytes = audio_data.tobytes()
                audio_hash = hashlib.sha256(audio_bytes).hexdigest()
                
                if audio_hash != st.session_state.voice_audio_hash:
                    st.session_state.voice_result = None
                    st.session_state.action_completed = False

                with st.spinner("Processing voice..."):
                    audio_path = None
                    try:
                        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                            audio_path = tmp.name
                        sf.write(audio_path, audio_data, 16000, subtype="PCM_16")
                        result = st.session_state.voice.process_voice_command(audio_path)
                        st.session_state.voice_result = result
                        st.session_state.voice_audio_hash = audio_hash
                        st.session_state.action_completed = False
                    except Exception as exc:
                        st.session_state.voice_result = {"status": "error", "error": str(exc)}
                    finally:
                        if audio_path and os.path.exists(audio_path):
                            os.unlink(audio_path)
            else:
                st.warning("No audio detected. Please speak first!")
    else:
        st.info("🎤 Click 'Start' above to record your voice.")
result = st.session_state.voice_result

if result:
    if result.get("status") == "success":
        text = result.get("text", "")
        lang = result.get("language")
        if not lang or lang == "unknown":
            lang = detect_language(text) or "en"

        command = classify_command(text)
        lang_config = get_language_config(lang)
        lang_name = lang_config["name"] if lang_config else lang.upper()
        st.success(f"Detected: {lang_name}")
        st.write(f"You said: {text}")
        speech_text = ""

        if command and not st.session_state.action_completed:
            med_name = (
                "Metformin"
                if command == "dose" and any(
                    word in text.lower() for word in ("sugar", "diabetes")
                )
                else ("Amlong" if command == "dose" else "Amlong 5mg")
            )
            action_label = (
                "Log this dose"
                if command == "dose"
                else "Create this refill request"
            )
            speech_text = (
                f"Please verify before proceeding: {action_label} for {med_name}."
            )
            st.warning(speech_text)

            if st.button(
                action_label,
                key=f"confirm_{st.session_state.voice_audio_hash}",
            ):
                if command == "dose":
                    action_result = st.session_state.db.log_dose(
                        st.session_state.user_id,
                        med_name,
                        result.get("confidence", 0.0),
                    )
                    response_text = format_response(
                        f"Logged {med_name} at {action_result['timestamp']}", lang
                    )
                    action_taken = "dose_logged"
                else:
                    action_result = st.session_state.db.create_refill_order(
                        st.session_state.user_id, med_name
                    )
                    response_text = format_response(
                        f"Refill request recorded for {med_name}. This is not a real order.",
                        lang,
                    )
                    action_taken = "refill_request_recorded"

                st.session_state.action_completed = True
                st.session_state.history.insert(0, {
                    "time": time.strftime("%H:%M"),
                    "input": text,
                    "response": response_text,
                    "action": action_taken,
                })
                st.rerun()

        elif not command:
            speech_text = format_response(
                "I can help with medicines. Say that you took a dose, or request a refill.",
                lang,
            )
            st.write(f"Response: {speech_text}")

        if st.session_state.action_completed:
            last_item = st.session_state.history[0]
            st.write(f"Response: {last_item['response']}")
            speech_text = last_item["response"]

        if speech_text:
            audio_file = st.session_state.voice.generate_speech(speech_text, lang)
            if audio_file:
                try:
                    st.audio(
                        Path(audio_file).read_bytes(),
                        format="audio/mp3",
                        autoplay=True,
                    )
                finally:
                    if os.path.exists(audio_file):
                        os.unlink(audio_file)

    elif result.get("status") == "low_confidence":
        message = result.get(
            "message", "The recording was unclear. Please try again."
        )
        st.warning(message)
        st.write(f"Heard: '{result.get('text', '')}'")

        audio_file = st.session_state.voice.generate_speech(
            message, result.get("language") or "en"
        )
        if audio_file:
            try:
                st.audio(
                    Path(audio_file).read_bytes(),
                    format="audio/mp3",
                    autoplay=True,
                )
            finally:
                if os.path.exists(audio_file):
                    os.unlink(audio_file)

    else:
        st.error(f"Error: {result.get('error', 'Unknown error')}")
else:
    st.info("Click above to record. Speak clearly in Hindi, Tamil, Bengali, Marathi, or English.")

with col2:
    st.subheader("Recent Activity")
    if st.session_state.history:
        for item in st.session_state.history[:5]:
            with st.expander(f"{item['time']} - {item['action'].replace('_', ' ').title()}"):
                st.write(f"Input: {item['input']}")
                st.write(f"Response: {item['response']}")
    else:
        st.write("No activity yet. Start speaking!")
    st.divider()
    st.subheader("Tips")
    st.write("- Speak clearly and slowly")
    st.write("- Use simple phrases like 'took tablet' or 'order medicine'")
    st.write("- Works best in quiet environments")

st.divider()
st.caption("MediVoice Prototype")
