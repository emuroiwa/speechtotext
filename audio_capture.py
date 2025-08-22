"""
Audio Capture Module
Handles real-time audio capture from various sources
"""

import pyaudio
import numpy as np
import threading
import queue
import time
import logging
from typing import Callable, Optional, List


class AudioCapture:
    def __init__(self, config):
        self.config = config
        self.pyaudio_instance = None
        self.stream = None
        self.is_capturing = False
        self.is_paused = False
        self.audio_queue = queue.Queue(maxsize=100)
        self.callback_function = None
        self.capture_thread = None
        
        self.sample_rate = config.get('sample_rate', 16000)
        self.channels = config.get('channels', 1)
        self.chunk_size = config.get('chunk_size', 1024)
        self.format = pyaudio.paInt16
        
        self.logger = logging.getLogger(__name__)
        
        self.initialize_pyaudio()
        
    def initialize_pyaudio(self):
        """Initialize PyAudio instance"""
        try:
            self.pyaudio_instance = pyaudio.PyAudio()
            self.logger.info("PyAudio initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize PyAudio: {e}")
            raise
    
    def get_available_devices(self) -> List[str]:
        """Get list of available audio input devices"""
        if not self.pyaudio_instance:
            return []
        
        devices = []
        device_count = self.pyaudio_instance.get_device_count()
        
        for i in range(device_count):
            try:
                device_info = self.pyaudio_instance.get_device_info_by_index(i)
                if device_info['maxInputChannels'] > 0:
                    devices.append(f"{i}: {device_info['name']}")
            except Exception as e:
                self.logger.warning(f"Error getting device {i}: {e}")
                continue
                
        return devices
    
    def get_default_device(self) -> Optional[int]:
        """Get default input device index"""
        try:
            default_device = self.pyaudio_instance.get_default_input_device_info()
            return default_device['index']
        except Exception as e:
            self.logger.error(f"Failed to get default device: {e}")
            return None
    
    def start_capture(self, device_name: str, callback: Callable):
        """Start audio capture from specified device"""
        if self.is_capturing:
            self.logger.warning("Audio capture already active")
            return
        
        self.callback_function = callback
        device_index = self._parse_device_index(device_name)
        
        try:
            self.stream = self.pyaudio_instance.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )
            
            self.is_capturing = True
            self.is_paused = False
            self.stream.start_stream()
            
            self.capture_thread = threading.Thread(target=self._process_audio_queue, daemon=True)
            self.capture_thread.start()
            
            self.logger.info(f"Started audio capture from device: {device_name}")
            
        except Exception as e:
            self.logger.error(f"Failed to start audio capture: {e}")
            raise
    
    def _parse_device_index(self, device_name: str) -> Optional[int]:
        """Parse device index from device name string"""
        try:
            if device_name and ':' in device_name:
                return int(device_name.split(':')[0])
            return self.get_default_device()
        except (ValueError, IndexError):
            return self.get_default_device()
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """PyAudio callback function for real-time audio capture"""
        if status:
            self.logger.warning(f"Audio callback status: {status}")
        
        if not self.is_paused and self.is_capturing:
            try:
                audio_data = np.frombuffer(in_data, dtype=np.int16)
                
                if not self.audio_queue.full():
                    self.audio_queue.put(audio_data.copy())
                else:
                    self.logger.warning("Audio queue full, dropping frame")
                    
            except Exception as e:
                self.logger.error(f"Error in audio callback: {e}")
        
        return (in_data, pyaudio.paContinue)
    
    def _process_audio_queue(self):
        """Process audio data from queue in separate thread"""
        while self.is_capturing:
            try:
                if not self.audio_queue.empty():
                    audio_data = self.audio_queue.get(timeout=0.1)
                    
                    if self.callback_function and not self.is_paused:
                        enhanced_audio = self._enhance_audio(audio_data)
                        self.callback_function(enhanced_audio)
                        
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Error processing audio queue: {e}")
    
    def _enhance_audio(self, audio_data: np.ndarray) -> np.ndarray:
        """Apply audio enhancement if enabled"""
        if not self.config.get('enhance_audio', True):
            return audio_data
        
        try:
            enhanced = self._apply_noise_reduction(audio_data)
            enhanced = self._normalize_audio(enhanced)
            return enhanced
            
        except Exception as e:
            self.logger.error(f"Audio enhancement failed: {e}")
            return audio_data
    
    def _apply_noise_reduction(self, audio_data: np.ndarray) -> np.ndarray:
        """Simple noise reduction using spectral gating"""
        try:
            noise_floor = np.percentile(np.abs(audio_data), 20)
            
            mask = np.abs(audio_data) > (noise_floor * 1.5)
            enhanced = audio_data * mask
            
            return enhanced.astype(np.int16)
            
        except Exception as e:
            self.logger.error(f"Noise reduction failed: {e}")
            return audio_data
    
    def _normalize_audio(self, audio_data: np.ndarray) -> np.ndarray:
        """Normalize audio amplitude"""
        try:
            if np.max(np.abs(audio_data)) > 0:
                normalized = audio_data.astype(np.float32)
                normalized = normalized / np.max(np.abs(normalized))
                normalized = normalized * 0.8  # Prevent clipping
                return (normalized * 32767).astype(np.int16)
            return audio_data
            
        except Exception as e:
            self.logger.error(f"Audio normalization failed: {e}")
            return audio_data
    
    def pause_capture(self):
        """Pause audio capture"""
        self.is_paused = True
        self.logger.info("Audio capture paused")
    
    def resume_capture(self):
        """Resume audio capture"""
        self.is_paused = False
        self.logger.info("Audio capture resumed")
    
    def stop_capture(self):
        """Stop audio capture and cleanup resources"""
        self.is_capturing = False
        
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
                self.stream = None
                self.logger.info("Audio stream stopped")
            except Exception as e:
                self.logger.error(f"Error stopping stream: {e}")
        
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
        
        self.callback_function = None
        self.logger.info("Audio capture stopped")
    
    def get_audio_level(self) -> float:
        """Get current audio input level (0.0 to 1.0)"""
        if not self.audio_queue.empty():
            try:
                recent_data = []
                temp_queue = queue.Queue()
                
                while not self.audio_queue.empty() and len(recent_data) < 5:
                    data = self.audio_queue.get_nowait()
                    recent_data.append(data)
                    temp_queue.put(data)
                
                while not temp_queue.empty():
                    self.audio_queue.put(temp_queue.get_nowait())
                
                if recent_data:
                    combined = np.concatenate(recent_data)
                    rms = np.sqrt(np.mean(combined.astype(float) ** 2))
                    return min(rms / 32767.0, 1.0)
                    
            except (queue.Empty, Exception) as e:
                pass
        
        return 0.0
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.stop_capture()
        if self.pyaudio_instance:
            try:
                self.pyaudio_instance.terminate()
            except:
                pass


class SystemAudioCapture(AudioCapture):
    """Extended class for system audio capture (loopback)"""
    
    def __init__(self, config):
        super().__init__(config)
    
    def get_system_audio_devices(self) -> List[str]:
        """Get system audio output devices for loopback recording"""
        if not self.pyaudio_instance:
            return []
        
        devices = []
        device_count = self.pyaudio_instance.get_device_count()
        
        for i in range(device_count):
            try:
                device_info = self.pyaudio_instance.get_device_info_by_index(i)
                name = device_info['name'].lower()
                
                if ('speaker' in name or 'output' in name or 
                    'headphone' in name or 'loopback' in name):
                    devices.append(f"{i}: {device_info['name']} (System Audio)")
                    
            except Exception as e:
                self.logger.warning(f"Error checking device {i}: {e}")
                continue
                
        return devices


def test_audio_capture():
    """Test function for audio capture functionality"""
    from config import Config
    
    config = Config()
    capture = AudioCapture(config)
    
    print("Available audio devices:")
    devices = capture.get_available_devices()
    for device in devices:
        print(f"  {device}")
    
    if devices:
        print(f"\nTesting with device: {devices[0]}")
        
        def audio_callback(data):
            level = np.sqrt(np.mean(data.astype(float) ** 2)) / 32767.0
            print(f"Audio level: {level:.3f}", end='\r')
        
        try:
            capture.start_capture(devices[0], audio_callback)
            print("Recording for 5 seconds...")
            time.sleep(5)
            capture.stop_capture()
            print("\nTest completed")
            
        except KeyboardInterrupt:
            capture.stop_capture()
            print("\nTest interrupted")


if __name__ == "__main__":
    test_audio_capture()