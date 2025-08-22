"""
System Audio Capture Module
Captures ALL audio playing through speakers (including calls)
"""

import pyaudio
import numpy as np
import threading
import queue
import time
import logging
import subprocess
import os
from typing import Callable, Optional, List


class SystemAudioCapture:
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
            self.logger.info("PyAudio initialized for system audio capture")
        except Exception as e:
            self.logger.error(f"Failed to initialize PyAudio: {e}")
            raise
    
    def get_system_audio_devices(self) -> List[str]:
        """Get system audio devices for capturing speaker output"""
        if not self.pyaudio_instance:
            return []
        
        devices = []
        device_count = self.pyaudio_instance.get_device_count()
        
        # First, try to find pulse/loopback devices
        for i in range(device_count):
            try:
                device_info = self.pyaudio_instance.get_device_info_by_index(i)
                name = device_info['name'].lower()
                
                # Look for system audio devices
                if ('pulse' in name or 'loopback' in name or 
                    'monitor' in name or 'what u hear' in name or
                    'stereo mix' in name):
                    devices.append(f"{i}: {device_info['name']} (System Audio)")
                    
            except Exception as e:
                self.logger.warning(f"Error checking device {i}: {e}")
                continue
        
        # If no specific system audio devices found, show all input devices
        if not devices:
            self.logger.warning("No system audio devices found, showing all input devices")
            for i in range(device_count):
                try:
                    device_info = self.pyaudio_instance.get_device_info_by_index(i)
                    if device_info['maxInputChannels'] > 0:
                        devices.append(f"{i}: {device_info['name']}")
                except:
                    continue
                    
        return devices
    
    def setup_system_audio(self):
        """Try to enable system audio capture on Linux"""
        try:
            # Try to load PulseAudio loopback module
            result = subprocess.run([
                'pactl', 'load-module', 'module-loopback', 
                'source=auto_null.monitor', 'sink=auto_null'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                self.logger.info("PulseAudio loopback enabled")
                return True
            else:
                self.logger.warning("Could not enable PulseAudio loopback")
                
        except FileNotFoundError:
            self.logger.warning("PulseAudio not available")
        except Exception as e:
            self.logger.error(f"Error setting up system audio: {e}")
            
        return False
    
    def start_capture(self, device_name: str, callback: Callable):
        """Start capturing system audio"""
        if self.is_capturing:
            self.logger.warning("System audio capture already active")
            return
        
        self.callback_function = callback
        device_index = self._parse_device_index(device_name)
        
        try:
            # Try multiple configurations for system audio
            configs = [
                # High quality stereo
                {'channels': 2, 'rate': 44100},
                # Standard quality stereo  
                {'channels': 2, 'rate': 16000},
                # Mono fallback
                {'channels': 1, 'rate': 16000},
            ]
            
            stream_started = False
            for config in configs:
                try:
                    self.stream = self.pyaudio_instance.open(
                        format=self.format,
                        channels=config['channels'],
                        rate=config['rate'],
                        input=True,
                        input_device_index=device_index,
                        frames_per_buffer=self.chunk_size,
                        stream_callback=self._audio_callback
                    )
                    
                    self.channels = config['channels']
                    self.sample_rate = config['rate']
                    stream_started = True
                    break
                    
                except Exception as e:
                    self.logger.warning(f"Config {config} failed: {e}")
                    continue
            
            if not stream_started:
                raise Exception("Could not start system audio capture with any configuration")
            
            self.is_capturing = True
            self.is_paused = False
            self.stream.start_stream()
            
            self.capture_thread = threading.Thread(target=self._process_audio_queue, daemon=True)
            self.capture_thread.start()
            
            self.logger.info(f"Started system audio capture from device: {device_name}")
            self.logger.info(f"Audio config: {self.channels} channels, {self.sample_rate}Hz")
            
        except Exception as e:
            self.logger.error(f"Failed to start system audio capture: {e}")
            raise
    
    def _parse_device_index(self, device_name: str) -> Optional[int]:
        """Parse device index from device name string"""
        try:
            if device_name and ':' in device_name:
                return int(device_name.split(':')[0])
            return None
        except (ValueError, IndexError):
            return None
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """PyAudio callback for system audio capture"""
        if status:
            self.logger.warning(f"System audio callback status: {status}")
        
        if not self.is_paused and self.is_capturing:
            try:
                audio_data = np.frombuffer(in_data, dtype=np.int16)
                
                # Convert stereo to mono if needed
                if self.channels == 2 and len(audio_data) > 0:
                    # Take average of left and right channels
                    audio_data = audio_data.reshape(-1, 2)
                    audio_data = np.mean(audio_data, axis=1).astype(np.int16)
                
                if not self.audio_queue.full():
                    self.audio_queue.put(audio_data.copy())
                else:
                    self.logger.warning("System audio queue full, dropping frame")
                    
            except Exception as e:
                self.logger.error(f"Error in system audio callback: {e}")
        
        return (in_data, pyaudio.paContinue)
    
    def _process_audio_queue(self):
        """Process system audio data from queue"""
        while self.is_capturing:
            try:
                if not self.audio_queue.empty():
                    audio_data = self.audio_queue.get(timeout=0.1)
                    
                    if self.callback_function and not self.is_paused:
                        # Apply basic audio processing
                        processed_audio = self._process_system_audio(audio_data)
                        if processed_audio is not None:
                            self.callback_function(processed_audio)
                        
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Error processing system audio queue: {e}")
    
    def _process_system_audio(self, audio_data: np.ndarray) -> Optional[np.ndarray]:
        """Process system audio data"""
        try:
            # Check if there's actually audio content
            rms = np.sqrt(np.mean(audio_data.astype(float) ** 2))
            if rms < 100:  # Very quiet audio threshold
                return None
            
            # Basic noise reduction
            if self.config.get('enhance_audio', True):
                audio_data = self._enhance_system_audio(audio_data)
            
            return audio_data
            
        except Exception as e:
            self.logger.error(f"System audio processing failed: {e}")
            return audio_data
    
    def _enhance_system_audio(self, audio_data: np.ndarray) -> np.ndarray:
        """Apply enhancement to system audio"""
        try:
            # Normalize audio levels
            if np.max(np.abs(audio_data)) > 0:
                normalized = audio_data.astype(np.float32)
                normalized = normalized / np.max(np.abs(normalized))
                normalized = normalized * 0.7  # Slightly lower to prevent clipping
                audio_data = (normalized * 32767).astype(np.int16)
            
            return audio_data
            
        except Exception as e:
            self.logger.error(f"System audio enhancement failed: {e}")
            return audio_data
    
    def pause_capture(self):
        """Pause system audio capture"""
        self.is_paused = True
        self.logger.info("System audio capture paused")
    
    def resume_capture(self):
        """Resume system audio capture"""
        self.is_paused = False
        self.logger.info("System audio capture resumed")
    
    def stop_capture(self):
        """Stop system audio capture and cleanup"""
        self.is_capturing = False
        
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
                self.stream = None
                self.logger.info("System audio stream stopped")
            except Exception as e:
                self.logger.error(f"Error stopping system audio stream: {e}")
        
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
        
        self.callback_function = None
        self.logger.info("System audio capture stopped")
    
    def get_audio_level(self) -> float:
        """Get current system audio level"""
        if not self.audio_queue.empty():
            try:
                recent_data = []
                temp_queue = queue.Queue()
                
                while not self.audio_queue.empty() and len(recent_data) < 3:
                    data = self.audio_queue.get_nowait()
                    recent_data.append(data)
                    temp_queue.put(data)
                
                while not temp_queue.empty():
                    self.audio_queue.put(temp_queue.get_nowait())
                
                if recent_data:
                    combined = np.concatenate(recent_data)
                    rms = np.sqrt(np.mean(combined.astype(float) ** 2))
                    return min(rms / 32767.0, 1.0)
                    
            except (queue.Empty, Exception):
                pass
        
        return 0.0


def test_system_audio():
    """Test system audio capture"""
    from config import Config
    
    config = Config()
    capture = SystemAudioCapture(config)
    
    print("🔊 System Audio Capture Test")
    print("=" * 40)
    
    # Setup system audio if possible
    capture.setup_system_audio()
    
    # Get available system audio devices
    devices = capture.get_system_audio_devices()
    print("Available system audio devices:")
    for device in devices:
        print(f"  {device}")
    
    if devices:
        print(f"\n🎯 Testing with: {devices[0]}")
        print("Play some audio (music, video, call) and watch the levels...")
        
        def audio_callback(data):
            if data is not None:
                level = np.sqrt(np.mean(data.astype(float) ** 2)) / 32767.0
                print(f"System audio level: {level:.3f}", end='\r')
        
        try:
            capture.start_capture(devices[0], audio_callback)
            print("Monitoring system audio for 10 seconds...")
            time.sleep(10)
            capture.stop_capture()
            print("\nSystem audio test completed")
            
        except KeyboardInterrupt:
            capture.stop_capture()
            print("\nTest interrupted")
        except Exception as e:
            print(f"Test failed: {e}")
    else:
        print("❌ No system audio devices found")
        print("💡 Try: pactl load-module module-loopback")


if __name__ == "__main__":
    test_system_audio()