import importlib
import os
from typing import Dict, Optional
import tempfile
import math

class VoiceEngine:
    def __init__(self, model_size: str = "tiny"):
        self.model_size = model_size
        self.model = None
        self._load_model()
    
    def _load_model(self):
        try:
            whisper = importlib.import_module("whisper")
            self.model = whisper.load_model(self.model_size)
            print(f" Loaded Whisper {self.model_size} model")
        except Exception as e:
            print(f" Failed to load Whisper: {e}")
            self.model = None
    
    def transcribe_audio(self, audio_path: str) -> Dict:
        """Transcribe audio file with language detection"""
        if not self.model:
            return {"error": "Model not loaded", "text": "", "language": None, "confidence": 0.0}
        
        try:
            result = self.model.transcribe(
                audio_path, 
                language=None,  
                fp16=False      
            )
            
            segments = result.get("segments", [])
            speech_segments = [
                segment for segment in segments
                if segment.get("no_speech_prob", 0.0) < 0.6
                and isinstance(segment.get("avg_logprob"), (int, float))
            ]
            if speech_segments:
                confidence = sum(
                    math.exp(min(0.0, segment["avg_logprob"]))
                    for segment in speech_segments
                ) / len(speech_segments)
            else:
                confidence = 0.0

            return {
                "text": result["text"].strip(),
                "language": result.get("language", "en"),
                "confidence": max(0.0, min(1.0, confidence)),
                "segments": segments
            }
        except Exception as e:
            return {"error": str(e), "text": "", "language": None, "confidence": 0.0}
    
    def generate_speech(self, text: str, language: str = "en") -> Optional[str]:
        try:
            gTTS = importlib.import_module("gtts").gTTS
            lang_map = {
                'hi': 'hi', 'ta': 'ta', 'bn': 'bn', 'mr': 'mr',
                'te': 'te', 'kn': 'kn', 'ml': 'ml', 'gu': 'gu',
                'pa': 'pa', 'en': 'en'
            }
            
            tts_lang = lang_map.get(language, 'en')
            tts = gTTS(text=text, lang=tts_lang, slow=False)
            
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                tts.save(tmp.name)
                return tmp.name
                
        except Exception as e:
            print(f"TTS Error: {e}")
            try:
                tts = gTTS(text=text, lang='en')
                with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                    tts.save(tmp.name)
                    return tmp.name
            except:
                return None
    
    def process_voice_command(self, audio_path: str) -> Dict:
        transcription = self.transcribe_audio(audio_path)
        
        if "error" in transcription:
            return transcription
        if transcription["confidence"] < 0.7:
            return {
                "status": "low_confidence",
                "message": f"I heard '{transcription['text']}' but wasn't sure. Please repeat.",
                "text": transcription["text"],
                "language": transcription["language"]
            }
        
        return {
            "status": "success",
            "text": transcription["text"],
            "language": transcription["language"],
            "confidence": transcription["confidence"]
        }