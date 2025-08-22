#!/usr/bin/env python3
"""
Simple Microphone Transcription using speech_recognition's built-in microphone support
No external audio libraries needed!
"""

import sys
import time
from datetime import datetime
import json

try:
    import speech_recognition as sr
except ImportError:
    print("❌ Please install: pip install SpeechRecognition")
    sys.exit(1)


class SimpleMicTranscriber:
    def __init__(self):
        print("🎙️  Simple Microphone Transcription")
        print("=" * 40)
        
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.transcript_lines = []
        
        # Configure recognizer for better performance
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        
    def setup_microphone(self):
        """Setup and test microphone"""
        print("🔍 Looking for microphone...")
        
        try:
            # List available microphones
            mic_list = sr.Microphone.list_microphone_names()
            if not mic_list:
                print("❌ No microphones found")
                return False
            
            print("📺 Available Microphones:")
            for i, name in enumerate(mic_list[:5]):  # Show first 5
                print(f"  {i}: {name}")
            
            # Use default microphone
            self.microphone = sr.Microphone()
            
            print("\n🔧 Adjusting for ambient noise... (please be quiet)")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
            
            print("✅ Microphone ready!")
            return True
            
        except Exception as e:
            print(f"❌ Microphone setup failed: {e}")
            return False
    
    def listen_and_transcribe(self):
        """Listen for speech and transcribe"""
        print("\n🎯 Instructions:")
        print("- Speak clearly into your microphone")
        print("- Pause between sentences for better accuracy")
        print("- Press Ctrl+C to stop and save")
        
        print("\n🎙️  LISTENING - Start speaking!")
        print("=" * 40)
        
        session_start = datetime.now()
        
        try:
            while True:
                try:
                    # Listen for audio
                    print("🔴 Listening...", end=" ", flush=True)
                    
                    with self.microphone as source:
                        # Listen with timeout and phrase time limit
                        audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                    
                    print("🔄 Processing...", end=" ", flush=True)
                    
                    # Recognize speech
                    try:
                        # Use Google's free speech recognition
                        text = self.recognizer.recognize_google(audio)
                        
                        if text.strip():
                            timestamp = datetime.now().strftime("%H:%M:%S")
                            line = f"[{timestamp}] {text}"
                            
                            print(f"\n✅ {line}")
                            self.transcript_lines.append(line)
                        else:
                            print("(empty)")
                    
                    except sr.UnknownValueError:
                        print("❓ (unclear)")
                    except sr.RequestError as e:
                        print(f"❌ API Error: {e}")
                        print("💡 Tip: Check internet connection")
                
                except sr.WaitTimeoutError:
                    print("⏰ (listening...)", end="\r", flush=True)
                    continue
                
        except KeyboardInterrupt:
            print(f"\n\n⏹️  Session ended after {datetime.now() - session_start}")
    
    def save_transcript(self):
        """Save transcript to file"""
        if not self.transcript_lines:
            print("No transcript to save")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"transcript_{timestamp}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Simple Microphone Transcription\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")
                
                for line in self.transcript_lines:
                    f.write(line + "\n")
            
            print(f"✅ Transcript saved as: {filename}")
            print(f"📝 {len(self.transcript_lines)} lines transcribed")
            
        except Exception as e:
            print(f"❌ Failed to save transcript: {e}")
    
    def run(self):
        """Main transcription process"""
        if not self.setup_microphone():
            print("❌ Cannot continue without microphone")
            return
        
        print("\nReady to start transcription!")
        input("Press Enter to begin...")
        
        try:
            self.listen_and_transcribe()
        finally:
            print("\n📝 Saving transcript...")
            self.save_transcript()
            print("\n✅ Transcription completed!")


def test_speech_recognition():
    """Quick test of speech recognition"""
    print("🧪 Testing Speech Recognition...")
    
    try:
        r = sr.Recognizer()
        m = sr.Microphone()
        
        print("📢 Say something!")
        with m as source:
            audio = r.listen(source, timeout=5, phrase_time_limit=3)
        
        print("🔄 Processing...")
        text = r.recognize_google(audio)
        print(f"✅ You said: '{text}'")
        return True
        
    except sr.UnknownValueError:
        print("❌ Could not understand audio")
        return False
    except sr.RequestError as e:
        print(f"❌ Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


def main():
    """Main function"""
    if len(sys.argv) > 1:
        if sys.argv[1] in ['--help', '-h']:
            print("Simple Microphone Transcription")
            print("\nUsage:")
            print("  python transcribe_mic.py        # Start transcription")
            print("  python transcribe_mic.py --test # Test microphone")
            return
        
        if sys.argv[1] == '--test':
            test_speech_recognition()
            return
    
    try:
        transcriber = SimpleMicTranscriber()
        transcriber.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()