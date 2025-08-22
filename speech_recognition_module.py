"""
Speech Recognition Module
Handles real-time speech-to-text conversion using various APIs
"""

import speech_recognition as sr
import io
import wave
import numpy as np
import threading
import queue
import time
import logging
from typing import Dict, Optional, Any
import json
import requests


class SpeechRecognizer:
    def __init__(self, config):
        self.config = config
        self.recognizer = sr.Recognizer()
        self.logger = logging.getLogger(__name__)
        
        self.engine = config.get('recognition_engine', 'google')
        self.language = config.get('language', 'en-US')
        self.api_key = config.get('api_key', '')
        self.enhance_audio = config.get('enhance_audio', True)
        self.filter_profanity = config.get('filter_profanity', False)
        
        self.setup_recognizer()
    
    def setup_recognizer(self):
        """Configure the speech recognizer with optimal settings"""
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.pause_threshold = 0.8
        self.recognizer.operation_timeout = None
        self.recognizer.phrase_threshold = 0.3
        self.recognizer.non_speaking_duration = 0.8
        
        self.logger.info(f"Speech recognizer configured for {self.engine} engine")
    
    def recognize_audio(self, audio_data: np.ndarray) -> Optional[Dict[str, Any]]:
        """Convert audio data to text using selected recognition engine"""
        try:
            audio_source = self._numpy_to_audio_data(audio_data)
            
            if self.engine == 'google':
                return self._recognize_google(audio_source)
            elif self.engine == 'azure':
                return self._recognize_azure(audio_source)
            elif self.engine == 'aws':
                return self._recognize_aws(audio_source)
            else:
                return self._recognize_google(audio_source)
                
        except Exception as e:
            self.logger.error(f"Recognition error: {e}")
            return None
    
    def _numpy_to_audio_data(self, audio_data: np.ndarray) -> sr.AudioData:
        """Convert numpy array to speech_recognition AudioData"""
        sample_rate = self.config.get('sample_rate', 16000)
        
        audio_bytes = io.BytesIO()
        with wave.open(audio_bytes, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(sample_rate)
            wf.writeframes(audio_data.tobytes())
        
        audio_bytes.seek(0)
        
        return sr.AudioData(audio_bytes.read(), sample_rate, 2)
    
    def _recognize_google(self, audio_data: sr.AudioData) -> Optional[Dict[str, Any]]:
        """Use Google Speech Recognition API"""
        try:
            if self.api_key:
                result = self.recognizer.recognize_google_cloud(
                    audio_data, 
                    credentials_json=self.api_key,
                    language=self.language,
                    show_all=True
                )
            else:
                result = self.recognizer.recognize_google(
                    audio_data, 
                    language=self.language,
                    show_all=True
                )
            
            return self._process_google_result(result)
            
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            self.logger.error(f"Google API error: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Google recognition error: {e}")
            return None
    
    def _process_google_result(self, result) -> Optional[Dict[str, Any]]:
        """Process Google API response"""
        if not result or 'alternative' not in result:
            return None
        
        alternatives = result['alternative']
        if not alternatives:
            return None
        
        best_alternative = alternatives[0]
        text = best_alternative.get('transcript', '').strip()
        
        if not text:
            return None
        
        confidence = best_alternative.get('confidence', 0.0)
        
        if self.filter_profanity:
            text = self._filter_profanity(text)
        
        return {
            'text': text,
            'confidence': confidence,
            'engine': 'google',
            'timestamp': time.time(),
            'alternatives': [alt.get('transcript', '') for alt in alternatives[:3]]
        }
    
    def _recognize_azure(self, audio_data: sr.AudioData) -> Optional[Dict[str, Any]]:
        """Use Azure Speech Services"""
        if not self.api_key:
            self.logger.error("Azure API key not configured")
            return None
        
        try:
            result = self.recognizer.recognize_azure(
                audio_data,
                key=self.api_key,
                language=self.language
            )
            
            return {
                'text': result,
                'confidence': 0.8,  # Azure doesn't provide confidence in basic API
                'engine': 'azure',
                'timestamp': time.time()
            }
            
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            self.logger.error(f"Azure API error: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Azure recognition error: {e}")
            return None
    
    def _recognize_aws(self, audio_data: sr.AudioData) -> Optional[Dict[str, Any]]:
        """Use Amazon Transcribe"""
        # This is a placeholder for AWS integration
        # Full implementation would require boto3 and AWS credentials
        self.logger.warning("AWS recognition not fully implemented")
        return None
    
    def _filter_profanity(self, text: str) -> str:
        """Basic profanity filter"""
        profanity_words = [
            'damn', 'hell', 'shit', 'fuck', 'bitch', 'ass', 'crap'
        ]
        
        filtered_text = text
        for word in profanity_words:
            filtered_text = filtered_text.replace(word.lower(), '*' * len(word))
            filtered_text = filtered_text.replace(word.upper(), '*' * len(word))
            filtered_text = filtered_text.replace(word.capitalize(), '*' * len(word))
        
        return filtered_text
    
    def test_recognition(self, duration: int = 5) -> bool:
        """Test speech recognition with microphone input"""
        try:
            with sr.Microphone() as source:
                self.logger.info("Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source)
                
                self.logger.info(f"Listening for {duration} seconds...")
                audio = self.recognizer.listen(source, timeout=duration)
                
                result = self.recognize_audio(np.frombuffer(audio.frame_data, dtype=np.int16))
                
                if result:
                    self.logger.info(f"Recognition successful: {result['text']}")
                    return True
                else:
                    self.logger.info("No speech detected")
                    return False
                    
        except Exception as e:
            self.logger.error(f"Test failed: {e}")
            return False


class StreamingSpeechRecognizer:
    """Advanced streaming speech recognizer for real-time processing"""
    
    def __init__(self, config):
        self.config = config
        self.base_recognizer = SpeechRecognizer(config)
        self.logger = logging.getLogger(__name__)
        
        self.audio_buffer = queue.Queue(maxsize=50)
        self.is_processing = False
        self.processing_thread = None
        self.result_callback = None
        
        self.silence_threshold = 0.01
        self.min_audio_length = 1.0  # seconds
        self.max_audio_length = 10.0  # seconds
        
    def start_streaming(self, result_callback):
        """Start streaming recognition"""
        self.result_callback = result_callback
        self.is_processing = True
        
        self.processing_thread = threading.Thread(target=self._process_stream, daemon=True)
        self.processing_thread.start()
        
        self.logger.info("Streaming recognition started")
    
    def add_audio(self, audio_data: np.ndarray):
        """Add audio data to processing buffer"""
        if self.is_processing and not self.audio_buffer.full():
            self.audio_buffer.put(audio_data)
    
    def _process_stream(self):
        """Process audio stream in chunks"""
        audio_accumulator = []
        silence_counter = 0
        sample_rate = self.config.get('sample_rate', 16000)
        chunk_size = self.config.get('chunk_size', 1024)
        
        while self.is_processing:
            try:
                if not self.audio_buffer.empty():
                    audio_chunk = self.audio_buffer.get(timeout=0.1)
                    
                    # Check if chunk contains speech
                    audio_level = np.sqrt(np.mean(audio_chunk.astype(float) ** 2)) / 32767.0
                    
                    if audio_level > self.silence_threshold:
                        audio_accumulator.append(audio_chunk)
                        silence_counter = 0
                    else:
                        silence_counter += 1
                    
                    # Process accumulated audio if we have enough data or detected silence
                    if audio_accumulator:
                        accumulated_duration = len(audio_accumulator) * chunk_size / sample_rate
                        
                        should_process = (
                            accumulated_duration >= self.min_audio_length and 
                            (silence_counter > 5 or accumulated_duration >= self.max_audio_length)
                        )
                        
                        if should_process:
                            combined_audio = np.concatenate(audio_accumulator)
                            self._recognize_accumulated_audio(combined_audio)
                            audio_accumulator = []
                            silence_counter = 0
                
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Stream processing error: {e}")
    
    def _recognize_accumulated_audio(self, audio_data: np.ndarray):
        """Recognize accumulated audio data"""
        try:
            result = self.base_recognizer.recognize_audio(audio_data)
            if result and self.result_callback:
                self.result_callback(result)
                
        except Exception as e:
            self.logger.error(f"Recognition error in streaming: {e}")
    
    def stop_streaming(self):
        """Stop streaming recognition"""
        self.is_processing = False
        
        # Clear buffer
        while not self.audio_buffer.empty():
            try:
                self.audio_buffer.get_nowait()
            except queue.Empty:
                break
        
        self.logger.info("Streaming recognition stopped")


class MultiEngineRecognizer:
    """Use multiple recognition engines for improved accuracy"""
    
    def __init__(self, config):
        self.config = config
        self.engines = []
        self.logger = logging.getLogger(__name__)
        
        # Initialize available engines
        if config.get('google_enabled', True):
            self.engines.append(SpeechRecognizer({**config._config, 'recognition_engine': 'google'}))
        
        if config.get('azure_enabled', False) and config.get('azure_key'):
            self.engines.append(SpeechRecognizer({**config._config, 'recognition_engine': 'azure'}))
    
    def recognize_with_consensus(self, audio_data: np.ndarray) -> Optional[Dict[str, Any]]:
        """Get recognition results from multiple engines and find consensus"""
        results = []
        
        for engine in self.engines:
            try:
                result = engine.recognize_audio(audio_data)
                if result:
                    results.append(result)
            except Exception as e:
                self.logger.error(f"Engine error: {e}")
                continue
        
        if not results:
            return None
        
        # Simple consensus: return result with highest confidence
        best_result = max(results, key=lambda x: x.get('confidence', 0))
        
        # Add consensus information
        best_result['consensus_count'] = len(results)
        best_result['all_results'] = results
        
        return best_result


def test_speech_recognition():
    """Test function for speech recognition"""
    from config import Config
    
    config = Config()
    recognizer = SpeechRecognizer(config)
    
    print("Testing speech recognition...")
    print("Available engines: google, azure (requires API key)")
    
    success = recognizer.test_recognition(duration=5)
    print(f"Test {'passed' if success else 'failed'}")


if __name__ == "__main__":
    test_speech_recognition()