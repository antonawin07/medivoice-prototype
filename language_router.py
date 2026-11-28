import importlib
from typing import Dict, Optional

try:
    langdetect = importlib.import_module('langdetect')
except ImportError:
    langdetect = None

SUPPORTED_LANGUAGES = {
    'hi': {'name': 'Hindi', 'tts_model': 'gtts', 'stt_confidence': 0.85},
    'ta': {'name': 'Tamil', 'tts_model': 'coqui_xtts', 'stt_confidence': 0.80},
    'bn': {'name': 'Bengali', 'tts_model': 'indic_tts', 'stt_confidence': 0.80},
    'mr': {'name': 'Marathi', 'tts_model': 'indic_tts', 'stt_confidence': 0.80},
    'te': {'name': 'Telugu', 'tts_model': 'coqui_xtts', 'stt_confidence': 0.80},
    'kn': {'name': 'Kannada', 'tts_model': 'coqui_xtts', 'stt_confidence': 0.80},
    'ml': {'name': 'Malayalam', 'tts_model': 'coqui_xtts', 'stt_confidence': 0.80},
    'gu': {'name': 'Gujarati', 'tts_model': 'gtts', 'stt_confidence': 0.80},
    'pa': {'name': 'Punjabi', 'tts_model': 'gtts', 'stt_confidence': 0.80},
    'en': {'name': 'English', 'tts_model': 'gtts', 'stt_confidence': 0.90},
}

def detect_language(text: str) -> Optional[str]:
    if not text or not text.strip():
        return None

    if langdetect is not None:
        try:
            detected = langdetect.detect(text)
            return detected if detected in SUPPORTED_LANGUAGES else None
        except langdetect.lang_detect_exception.LangDetectException:
            return None

    script_languages = {
        'hi': (0x0900, 0x097F),
        'bn': (0x0980, 0x09FF),
        'pa': (0x0A00, 0x0A7F),
        'gu': (0x0A80, 0x0AFF),
        'ta': (0x0B80, 0x0BFF),
        'te': (0x0C00, 0x0C7F),
        'kn': (0x0C80, 0x0CFF),
        'ml': (0x0D00, 0x0D7F),
    }
    counts = {
        code: sum(start <= ord(char) <= end for char in text)
        for code, (start, end) in script_languages.items()
    }
    detected = max(counts, key=counts.get)
    if counts[detected]:
        return detected
    if any(char.isalpha() and ord(char) < 0x0250 for char in text):
        return 'en'
    return None

def get_language_config(lang_code: str) -> Optional[Dict]:
    return SUPPORTED_LANGUAGES.get(lang_code)

def get_supported_languages() -> list:
    return list(SUPPORTED_LANGUAGES.keys())

def validate_input_confidence(confidence: float, lang_code: str) -> bool:
    config = get_language_config(lang_code)
    if not config:
        return False
    return confidence >= config['stt_confidence']

def format_response(text: str, lang_code: str) -> str:
    if lang_code in ['hi', 'bn', 'mr', 'ta', 'te', 'kn', 'ml']:
        return f"{text}।"
    return f"{text}."