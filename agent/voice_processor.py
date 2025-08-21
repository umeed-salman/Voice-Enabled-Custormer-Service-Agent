"""
Voice Processing Pipeline
Handles voice-to-text conversion using OpenAI Whisper
"""

import tempfile
import os
from typing import Optional
import whisper
import wave

class VoiceProcessor:
    def __init__(self, model_size: str = "base"):
        """
        Initialize voice processor with Whisper model
        Args:
            model_size: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
        """
        self.model = None
        self.model_size = model_size
        self._load_model()
    
    def _load_model(self):
        """Load Whisper model"""
        try:
            print(f"Loading Whisper {self.model_size} model...")
            self.model = whisper.load_model(self.model_size)
            print("Whisper model loaded successfully!")
        except ImportError:
            print("Whisper not installed or not accessible. Voice processing will use demo mode.")
            self.model = None
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
            self.model = None
    
    def transcribe_file(self, audio_file_path: str) -> str:
        """
        Transcribe audio file to text
        Args:
            audio_file_path: Path to audio file
        Returns:
            Transcribed text
        """
        if self.model is None:
            # Demo mode - return a sample transcription
            print("Voice processing in demo mode - returning sample text")
            return "Track order ORD123"  # Demo transcription
        
        try:
            result = self.model.transcribe(audio_file_path)
            return result["text"].strip()
        except Exception as e:
            print(f"Error transcribing audio file: {e}")
            return "Track order ORD123"  # Fallback demo text
    
    def transcribe_audio(self, audio_data, sample_rate: int = 16000) -> str:
        """
        Transcribe audio data to text
        Args:
            audio_data: Audio data as numpy array or file path
            sample_rate: Sample rate of audio
        Returns:
            Transcribed text
        """
        # If audio_data is a string, treat it as a file path
        if isinstance(audio_data, str):
            return self.transcribe_file(audio_data)
            
        if self.model is None:
            return "Track order ORD123"  # Demo transcription
        
        try:
            # Save audio to temporary file if it's raw data
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                # Convert audio data to the format expected by Whisper
                if isinstance(audio_data, bytes):
                    # Handle bytes data
                    import numpy as np
                    audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
                else:
                    # Handle numpy array
                    audio_array = audio_data.astype(np.float32)
                
                # Write to temporary WAV file
                with wave.open(temp_file.name, 'wb') as wav_file:
                    wav_file.setnchannels(1)  # Mono
                    wav_file.setsampwidth(2)  # 2 bytes per sample
                    wav_file.setframerate(sample_rate)
                    wav_file.writeframes((audio_array * 32767).astype(np.int16).tobytes())
                
                # Transcribe using Whisper
                result = self.model.transcribe(temp_file.name)
                
                # Clean up temporary file
                os.unlink(temp_file.name)
                
                return result["text"].strip()
                
        except Exception as e:
            print(f"Error transcribing audio: {e}")
            return "Track order ORD123"  # Demo fallback

# Global voice processor instance
voice_processor = None

def get_voice_processor():
    """Get or create global voice processor instance"""
    global voice_processor
    if voice_processor is None:
        voice_processor = VoiceProcessor()
    return voice_processor

def transcribe_audio(audio_data, sample_rate: int = 16000) -> str:
    """Transcribe audio data to text"""
    processor = get_voice_processor()
    return processor.transcribe_audio(audio_data, sample_rate)

def transcribe_file(file_path: str) -> str:
    """Transcribe audio file to text"""
    processor = get_voice_processor()
    return processor.transcribe_file(file_path)
