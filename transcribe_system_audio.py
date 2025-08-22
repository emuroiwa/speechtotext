#!/usr/bin/env python3
"""
System Audio Transcription - Captures ALL audio from speakers
Perfect for transcribing video calls, meetings, videos, etc.
"""

import sys
import time
import threading
import queue
import subprocess
from datetime import datetime
import json

try:
    from system_audio_capture import SystemAudioCapture
    from speech_recognition_module import SpeechRecognizer
    from config import Config
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure all modules are available")
    sys.exit(1)


class SystemAudioTranscriber:
    def __init__(self):
        print("🔊 System Audio Transcription - Captures ALL Speaker Audio")
        print("=" * 60)
        print("⚠️  IMPORTANT: This will transcribe ALL audio from your speakers")
        print("   Including calls, videos, music, notifications, etc.")
        print("   Always get consent before recording calls!")
        print("=" * 60)
        
        self.config = Config()
        self.system_capture = None
        self.speech_recognizer = None
        self.is_running = False
        self.transcript_queue = queue.Queue()
        self.transcript_lines = []
        
    def initialize(self):
        """Initialize system audio capture and speech recognition"""
        try:
            print("\n🔧 Initializing components...")
            self.system_capture = SystemAudioCapture(self.config)
            self.speech_recognizer = SpeechRecognizer(self.config)
            
            # Try to setup system audio capture
            print("🔊 Setting up system audio capture...")
            self.system_capture.setup_system_audio()
            
            print("✅ Components initialized")
            return True
            
        except Exception as e:
            print(f"❌ Initialization failed: {e}")
            print("\n💡 Troubleshooting:")
            print("1. Ensure PulseAudio is running: pulseaudio --start")
            print("2. Try: pactl load-module module-loopback")
            print("3. Check audio permissions")
            return False
    
    def list_system_audio_devices(self):
        """List available system audio devices"""
        if not self.system_capture:
            return []
        
        devices = self.system_capture.get_system_audio_devices()
        print("\n🔊 Available System Audio Devices:")
        print("(These capture what your speakers are playing)")
        for i, device in enumerate(devices):
            print(f"  {i+1}. {device}")
            
        if not devices:
            print("❌ No system audio devices found!")
            print("\n🔧 Try these solutions:")
            print("1. Enable loopback: pactl load-module module-loopback")
            print("2. Install pavucontrol: sudo apt install pavucontrol")
            print("3. Check PulseAudio: pulseaudio --check")
            
        return devices
    
    def select_system_device(self, devices):
        """Let user select system audio device"""
        if not devices:
            print("❌ No system audio devices available")
            return None
        
        if len(devices) == 1:
            print(f"Using only available device: {devices[0]}")
            return devices[0]
        
        while True:
            try:
                choice = input(f"\nSelect device (1-{len(devices)}) or Enter for first: ").strip()
                if not choice:
                    return devices[0]
                
                index = int(choice) - 1
                if 0 <= index < len(devices):
                    return devices[index]
                else:
                    print(f"Please enter a number between 1 and {len(devices)}")
            except ValueError:
                print("Please enter a valid number")
            except KeyboardInterrupt:
                print("\nExiting...")
                return None
    
    def audio_callback(self, audio_data):
        """Handle incoming system audio data"""
        if self.is_running and audio_data is not None:
            threading.Thread(target=self.process_audio, args=(audio_data,), daemon=True).start()
    
    def process_audio(self, audio_data):
        """Process system audio through speech recognition"""
        try:
            result = self.speech_recognizer.recognize_audio(audio_data)
            if result and result.get('text', '').strip():
                self.transcript_queue.put(result)
        except Exception as e:
            # Don't spam errors, just log occasionally
            if hasattr(self, '_error_count'):
                self._error_count += 1
                if self._error_count % 10 == 0:  # Log every 10th error
                    print(f"\n⚠️  Audio processing issues (network/quality)")
            else:
                self._error_count = 1
    
    def display_transcript(self):
        """Display transcription results in real-time"""
        print("\n🎯 Transcription Output:")
        print("=" * 50)
        
        while self.is_running:
            try:
                if not self.transcript_queue.empty():
                    result = self.transcript_queue.get(timeout=0.1)
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    text = result['text'].strip()
                    confidence = result.get('confidence', 0.0)
                    
                    # Format and display
                    if confidence > 0.5:  # Only show decent confidence
                        line = f"[{timestamp}] {text}"
                        if confidence > 0:
                            line += f" ({confidence:.0%})"
                        
                        print(line)
                        self.transcript_lines.append(line)
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ Display error: {e}")
            
            time.sleep(0.1)
    
    def save_transcript(self):
        """Save system audio transcript to file"""
        if not self.transcript_lines:
            print("\n📝 No transcript to save (no clear speech detected)")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"system_audio_transcript_{timestamp}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"System Audio Transcription Session\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Source: System Audio (Speaker Output)\n")
                f.write("=" * 60 + "\n\n")
                
                f.write("⚠️  PRIVACY NOTICE:\n")
                f.write("This transcript contains audio from system speakers.\n")
                f.write("Ensure you have permission to record this content.\n")
                f.write("=" * 60 + "\n\n")
                
                for line in self.transcript_lines:
                    f.write(line + "\n")
            
            print(f"✅ System audio transcript saved: {filename}")
            print(f"📝 {len(self.transcript_lines)} lines transcribed")
            
        except Exception as e:
            print(f"❌ Failed to save transcript: {e}")
    
    def run(self):
        """Main system audio transcription loop"""
        if not self.initialize():
            return
        
        # List and select system audio device
        devices = self.list_system_audio_devices()
        selected_device = self.select_system_device(devices)
        if not selected_device:
            return
        
        print(f"\n🎯 Selected: {selected_device}")
        print("\n📋 Instructions:")
        print("1. Press Enter to start capturing system audio")
        print("2. Play audio (join call, play video, etc.)")
        print("3. Watch for transcribed text below")
        print("4. Press Ctrl+C to stop and save transcript")
        print("\n⚠️  Make sure audio is playing through your speakers!")
        
        input("\nPress Enter to start system audio transcription...")
        
        try:
            # Start system audio capture
            self.system_capture.start_capture(selected_device, self.audio_callback)
            self.is_running = True
            
            # Start display thread
            display_thread = threading.Thread(target=self.display_transcript, daemon=True)
            display_thread.start()
            
            print("\n🔊 SYSTEM AUDIO TRANSCRIPTION ACTIVE")
            print("Now capturing ALL audio from your speakers...")
            print("=" * 50)
            
            # Monitor audio levels
            while self.is_running:
                try:
                    level = self.system_capture.get_audio_level()
                    if level > 0.01:  # Show when audio is detected
                        print(f"🔊 Audio detected: {level:.1%}", end='\r')
                    time.sleep(0.5)
                except:
                    time.sleep(0.5)
                    continue
                
        except KeyboardInterrupt:
            print(f"\n\n⏹️  Stopping system audio transcription...")
            
        finally:
            self.is_running = False
            if self.system_capture:
                self.system_capture.stop_capture()
            
            print("\n📝 Saving transcript...")
            self.save_transcript()
            print("\n✅ System audio transcription completed!")


def setup_system_audio():
    """Helper function to setup system audio on Linux"""
    print("🔧 Setting up system audio capture...")
    
    commands = [
        # Enable PulseAudio loopback
        ['pactl', 'load-module', 'module-loopback'],
        # List available modules
        ['pactl', 'list', 'modules', 'short']
    ]
    
    for cmd in commands:
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Command successful: {' '.join(cmd)}")
            else:
                print(f"⚠️  Command failed: {' '.join(cmd)}")
        except FileNotFoundError:
            print(f"❌ Command not found: {cmd[0]}")
            print("   Install with: sudo apt install pulseaudio-utils")


def main():
    """Main function"""
    if len(sys.argv) > 1:
        if sys.argv[1] in ['--help', '-h']:
            print("System Audio Transcription")
            print("\nCaptures and transcribes ALL audio from your speakers")
            print("Perfect for:")
            print("- Video call transcription (Zoom, Teams, Meet)")
            print("- YouTube/video transcription")
            print("- Meeting recordings")
            print("- Any audio playing on your computer")
            print("\nUsage:")
            print("  python transcribe_system_audio.py        # Start transcription")
            print("  python transcribe_system_audio.py --setup # Setup system audio")
            print("\n⚠️  Privacy Warning:")
            print("Always get consent before recording calls or meetings!")
            return
        
        if sys.argv[1] == '--setup':
            setup_system_audio()
            return
    
    try:
        transcriber = SystemAudioTranscriber()
        transcriber.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()