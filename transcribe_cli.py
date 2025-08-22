#!/usr/bin/env python3
"""
Command Line Real-Time Transcription
Simple version without GUI dependencies
"""

import sys
import time
import threading
import queue
from datetime import datetime
import json

try:
    from audio_capture_simple import AudioCapture
    from speech_recognition_module import SpeechRecognizer
    from config import Config
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please install dependencies: pip install -r requirements_simple.txt")
    sys.exit(1)


class CLITranscriber:
    def __init__(self):
        print("🎙️  Real-Time Call Transcription (CLI Version)")
        print("=" * 50)
        
        self.config = Config()
        self.audio_capture = None
        self.speech_recognizer = None
        self.is_running = False
        self.transcript_queue = queue.Queue()
        self.transcript_lines = []
        
    def initialize(self):
        """Initialize audio and speech components"""
        try:
            print("Initializing components...")
            self.audio_capture = AudioCapture(self.config)
            self.speech_recognizer = SpeechRecognizer(self.config)
            print("✅ Components initialized")
            return True
        except Exception as e:
            print(f"❌ Initialization failed: {e}")
            return False
    
    def list_audio_devices(self):
        """List available audio devices"""
        if not self.audio_capture:
            return []
        
        devices = self.audio_capture.get_available_devices()
        print("\n📺 Available Audio Devices:")
        for i, device in enumerate(devices):
            print(f"  {i+1}. {device}")
        return devices
    
    def select_device(self, devices):
        """Let user select audio device"""
        if not devices:
            print("❌ No audio devices found")
            return None
        
        if len(devices) == 1:
            print(f"Using only available device: {devices[0]}")
            return devices[0]
        
        while True:
            try:
                choice = input(f"\nSelect device (1-{len(devices)}) or Enter for default: ").strip()
                if not choice:
                    return devices[0]  # Use first device as default
                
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
        """Handle incoming audio data"""
        if self.is_running:
            threading.Thread(target=self.process_audio, args=(audio_data,), daemon=True).start()
    
    def process_audio(self, audio_data):
        """Process audio data through speech recognition"""
        try:
            result = self.speech_recognizer.recognize_audio(audio_data)
            if result and result.get('text', '').strip():
                self.transcript_queue.put(result)
        except Exception as e:
            print(f"❌ Audio processing error: {e}")
    
    def display_transcript(self):
        """Display transcription results in real-time"""
        while self.is_running:
            try:
                if not self.transcript_queue.empty():
                    result = self.transcript_queue.get(timeout=0.1)
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    text = result['text'].strip()
                    confidence = result.get('confidence', 0.0)
                    
                    # Format and display the transcription
                    line = f"[{timestamp}] {text}"
                    if confidence > 0:
                        line += f" (confidence: {confidence:.0%})"
                    
                    print(line)
                    self.transcript_lines.append(line)
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ Display error: {e}")
            
            time.sleep(0.1)
    
    def save_transcript(self):
        """Save transcript to file"""
        if not self.transcript_lines:
            print("No transcript to save")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"transcript_{timestamp}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Real-Time Transcription Session\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")
                
                for line in self.transcript_lines:
                    f.write(line + "\n")
            
            print(f"✅ Transcript saved as: {filename}")
        except Exception as e:
            print(f"❌ Failed to save transcript: {e}")
    
    def run(self):
        """Main transcription loop"""
        if not self.initialize():
            return
        
        # List and select audio device
        devices = self.list_audio_devices()
        selected_device = self.select_device(devices)
        if not selected_device:
            return
        
        print(f"\nUsing device: {selected_device}")
        print("\n🎯 Instructions:")
        print("- Press Enter to start transcription")
        print("- Press Ctrl+C to stop and save")
        print("- Speak clearly into your microphone")
        
        input("\nPress Enter to start...")
        
        try:
            # Start audio capture
            self.audio_capture.start_capture(selected_device, self.audio_callback)
            self.is_running = True
            
            # Start display thread
            display_thread = threading.Thread(target=self.display_transcript, daemon=True)
            display_thread.start()
            
            print("\n🎙️  TRANSCRIPTION STARTED - Speak now!")
            print("=" * 50)
            
            # Keep running until interrupted
            while self.is_running:
                time.sleep(0.5)
                
        except KeyboardInterrupt:
            print("\n\n⏹️  Stopping transcription...")
            
        finally:
            self.is_running = False
            if self.audio_capture:
                self.audio_capture.stop_capture()
            
            # Save transcript
            print("\n📝 Saving transcript...")
            self.save_transcript()
            
            print("\n✅ Transcription session completed!")


def main():
    """Main function"""
    if len(sys.argv) > 1 and sys.argv[1] in ['--help', '-h']:
        print("Real-Time Call Transcription - CLI Version")
        print("\nUsage: python transcribe_cli.py")
        print("\nThis will:")
        print("1. Show available audio devices")
        print("2. Let you select one")
        print("3. Start real-time transcription")
        print("4. Save transcript when you stop (Ctrl+C)")
        print("\nRequires: pip install -r requirements_simple.txt")
        return
    
    try:
        transcriber = CLITranscriber()
        transcriber.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()