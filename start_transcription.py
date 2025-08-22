#!/usr/bin/env python3
"""
Simple launcher for transcription apps
Choose between microphone or system audio transcription
"""

import sys
import os

def main():
    print("🎙️  Real-Time Call Transcription")
    print("=" * 40)
    print("Choose your transcription mode:")
    print()
    print("1. 🎤 Microphone Mode - Transcribe YOUR voice only")
    print("2. 🔊 System Audio Mode - Transcribe ALL speaker audio")
    print("   (Perfect for calls, videos, meetings)")
    print("3. 🖥️  GUI Mode - Full featured interface")
    print("4. ❓ Help")
    print()
    
    while True:
        try:
            choice = input("Select mode (1-4): ").strip()
            
            if choice == "1":
                print("\n🎤 Starting Microphone Transcription...")
                print("This will transcribe what YOU say into your microphone.")
                os.system("python3 transcribe_mic.py")
                break
                
            elif choice == "2":
                print("\n🔊 Starting System Audio Transcription...")
                print("⚠️  This will transcribe ALL audio from your speakers!")
                print("Perfect for transcribing calls, videos, meetings.")
                confirm = input("Continue? (y/N): ").lower()
                if confirm in ['y', 'yes']:
                    os.system("python3 transcribe_system_audio.py")
                break
                
            elif choice == "3":
                print("\n🖥️  Starting GUI Application...")
                os.system("python3 main.py")
                break
                
            elif choice == "4":
                show_help()
                
            else:
                print("Please enter 1, 2, 3, or 4")
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break


def show_help():
    print("\n" + "=" * 50)
    print("📚 TRANSCRIPTION MODES EXPLAINED")
    print("=" * 50)
    
    print("\n🎤 MICROPHONE MODE:")
    print("- Captures YOUR voice through microphone")
    print("- Perfect for: dictation, voice notes, your side of calls")
    print("- Privacy: Only records what you say")
    print("- File: transcribe_mic.py")
    
    print("\n🔊 SYSTEM AUDIO MODE:")
    print("- Captures ALL audio from speakers")
    print("- Perfect for: video calls, YouTube, meetings, interviews")
    print("- Transcribes: Everyone on calls, videos, music, notifications")
    print("- Privacy: Records ALL computer audio")
    print("- File: transcribe_system_audio.py")
    
    print("\n🖥️  GUI MODE:")
    print("- Full-featured graphical interface")
    print("- Switch between microphone and system audio")
    print("- Real-time display, export options")
    print("- File: main.py")
    
    print("\n💡 TIPS:")
    print("- System audio requires loopback: pactl load-module module-loopback")
    print("- Always get consent before recording calls")
    print("- Internet required for Google Speech Recognition")
    print("- Press Ctrl+C to stop transcription")
    
    print("\n📋 REQUIREMENTS:")
    print("- pip install SpeechRecognition PyAudio")
    print("- Working microphone")
    print("- Internet connection")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()