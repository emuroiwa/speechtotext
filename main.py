#!/usr/bin/env python3
"""
Real-Time Call Transcription Application
Main application file with GUI and core functionality
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import queue
import json
import os
from datetime import datetime
import logging

try:
    from audio_capture import AudioCapture
except ImportError:
    from audio_capture_simple import AudioCapture

try:
    from system_audio_capture import SystemAudioCapture
except ImportError:
    SystemAudioCapture = None

from speech_recognition_module import SpeechRecognizer
from config import Config

class TranscriptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Real-Time Call Transcription")
        self.root.geometry("800x600")
        
        self.config = Config()
        self.audio_capture = None
        self.system_audio_capture = None
        self.speech_recognizer = None
        self.capture_mode = "microphone"  # "microphone" or "system"
        self.is_transcribing = False
        self.transcript_queue = queue.Queue()
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        self.setup_ui()
        self.setup_bindings()
        
    def setup_ui(self):
        self.create_menu()
        self.create_toolbar()
        self.create_main_area()
        self.create_status_bar()
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Save Transcript", command=self.save_transcript)
        file_menu.add_command(label="Clear Transcript", command=self.clear_transcript)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Settings", menu=settings_menu)
        settings_menu.add_command(label="Audio Settings", command=self.open_audio_settings)
        settings_menu.add_command(label="Recognition Settings", command=self.open_recognition_settings)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        
    def create_toolbar(self):
        toolbar_frame = ttk.Frame(self.root)
        toolbar_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.start_button = ttk.Button(toolbar_frame, text="Start Transcription", 
                                     command=self.start_transcription)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.pause_button = ttk.Button(toolbar_frame, text="Pause", 
                                     command=self.pause_transcription, state=tk.DISABLED)
        self.pause_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(toolbar_frame, text="Stop Transcription", 
                                    command=self.stop_transcription, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.audio_source_label = ttk.Label(toolbar_frame, text="Audio Source:")
        self.audio_source_label.pack(side=tk.LEFT, padx=(20, 5))
        
        self.audio_source_var = tk.StringVar()
        self.audio_source_combo = ttk.Combobox(toolbar_frame, textvariable=self.audio_source_var,
                                              state="readonly", width=25)
        self.audio_source_combo.pack(side=tk.LEFT, padx=5)
        
        # Audio mode selection
        self.mode_label = ttk.Label(toolbar_frame, text="Mode:")
        self.mode_label.pack(side=tk.LEFT, padx=(20, 5))
        
        self.mode_var = tk.StringVar(value="microphone")
        self.mode_combo = ttk.Combobox(toolbar_frame, textvariable=self.mode_var,
                                      values=["microphone", "system_audio"], 
                                      state="readonly", width=12)
        self.mode_combo.pack(side=tk.LEFT, padx=5)
        self.mode_combo.bind('<<ComboboxSelected>>', self.on_mode_change)
        
        self.confidence_label = ttk.Label(toolbar_frame, text="Confidence: N/A")
        self.confidence_label.pack(side=tk.RIGHT, padx=5)
        
    def create_main_area(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.transcript_text = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, 
                                                       height=20, font=("Consolas", 11))
        self.transcript_text.pack(fill=tk.BOTH, expand=True)
        
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.timestamps_var = tk.BooleanVar(value=True)
        timestamps_check = ttk.Checkbutton(control_frame, text="Show Timestamps", 
                                         variable=self.timestamps_var)
        timestamps_check.pack(side=tk.LEFT)
        
        self.speaker_id_var = tk.BooleanVar(value=False)
        speaker_check = ttk.Checkbutton(control_frame, text="Speaker Identification", 
                                      variable=self.speaker_id_var)
        speaker_check.pack(side=tk.LEFT, padx=(10, 0))
        
        export_button = ttk.Button(control_frame, text="Export Transcript", 
                                 command=self.export_transcript)
        export_button.pack(side=tk.RIGHT)
        
    def create_status_bar(self):
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(status_frame, textvariable=self.status_var)
        status_label.pack(side=tk.LEFT, padx=5, pady=2)
        
        self.audio_level_var = tk.StringVar(value="Audio: 0%")
        audio_label = ttk.Label(status_frame, textvariable=self.audio_level_var)
        audio_label.pack(side=tk.RIGHT, padx=5, pady=2)
        
    def setup_bindings(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.root.after(100, self.process_transcript_queue)
        
    def initialize_components(self):
        try:
            # Initialize speech recognizer
            self.speech_recognizer = SpeechRecognizer(self.config)
            
            # Initialize audio capture based on mode
            self.capture_mode = self.mode_var.get()
            
            if self.capture_mode == "system_audio":
                if SystemAudioCapture is None:
                    messagebox.showerror("System Audio Not Available", 
                                       "System audio capture is not available. Using microphone instead.")
                    self.mode_var.set("microphone")
                    self.capture_mode = "microphone"
                else:
                    self.system_audio_capture = SystemAudioCapture(self.config)
                    self.system_audio_capture.setup_system_audio()
                    devices = self.system_audio_capture.get_system_audio_devices()
                    if not devices:
                        messagebox.showwarning("No System Audio Devices", 
                                             "No system audio devices found. Try running:\npactl load-module module-loopback")
                        devices = ["No system audio devices found"]
                    self.audio_source_combo['values'] = devices
            
            if self.capture_mode == "microphone":
                self.audio_capture = AudioCapture(self.config)
                devices = self.audio_capture.get_available_devices()
                self.audio_source_combo['values'] = devices
            
            if self.audio_source_combo['values']:
                self.audio_source_combo.current(0)
                
            self.status_var.set("Components initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            messagebox.showerror("Initialization Error", 
                               f"Failed to initialize audio/speech components:\n{e}")
            return False
    
    def on_mode_change(self, event=None):
        """Handle mode change between microphone and system audio"""
        self.initialize_components()
    
    def start_transcription(self):
        # Reinitialize components to ensure we have the right mode
        if not self.initialize_components():
            return
        
        try:
            selected_device = self.audio_source_var.get()
            
            if self.capture_mode == "system_audio":
                if self.system_audio_capture:
                    self.system_audio_capture.start_capture(selected_device, self.audio_callback)
                    self.status_var.set("Transcribing system audio (speakers)...")
                else:
                    messagebox.showerror("Error", "System audio capture not available")
                    return
            else:
                if self.audio_capture:
                    self.audio_capture.start_capture(selected_device, self.audio_callback)
                    self.status_var.set("Transcribing microphone...")
                else:
                    messagebox.showerror("Error", "Microphone capture not available")
                    return
            
            self.is_transcribing = True
            self.start_button.config(state=tk.DISABLED)
            self.pause_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.NORMAL)
            
            # Add warning for system audio
            if self.capture_mode == "system_audio":
                messagebox.showinfo("System Audio Active", 
                                  "🔊 Now capturing ALL audio from speakers!\n\n" +
                                  "This includes calls, videos, music, notifications.\n" +
                                  "Ensure you have permission to record this content.")
            
            self.logger.info(f"Transcription started in {self.capture_mode} mode")
            
        except Exception as e:
            self.logger.error(f"Failed to start transcription: {e}")
            messagebox.showerror("Start Error", f"Failed to start transcription:\n{e}")
    
    def pause_transcription(self):
        if self.is_transcribing:
            if self.capture_mode == "system_audio" and self.system_audio_capture:
                self.system_audio_capture.pause_capture()
            elif self.audio_capture:
                self.audio_capture.pause_capture()
            self.is_transcribing = False
            self.pause_button.config(text="Resume")
            self.status_var.set("Paused")
        else:
            if self.capture_mode == "system_audio" and self.system_audio_capture:
                self.system_audio_capture.resume_capture()
            elif self.audio_capture:
                self.audio_capture.resume_capture()
            self.is_transcribing = True
            self.pause_button.config(text="Pause")
            self.status_var.set("Transcribing...")
    
    def stop_transcription(self):
        if self.capture_mode == "system_audio" and self.system_audio_capture:
            self.system_audio_capture.stop_capture()
        elif self.audio_capture:
            self.audio_capture.stop_capture()
        
        self.is_transcribing = False
        self.start_button.config(state=tk.NORMAL)
        self.pause_button.config(state=tk.DISABLED, text="Pause")
        self.stop_button.config(state=tk.DISABLED)
        self.status_var.set("Stopped")
        
        self.logger.info("Transcription stopped")
    
    def audio_callback(self, audio_data):
        if self.is_transcribing and self.speech_recognizer:
            threading.Thread(target=self.process_audio, args=(audio_data,), daemon=True).start()
    
    def process_audio(self, audio_data):
        try:
            result = self.speech_recognizer.recognize_audio(audio_data)
            if result:
                self.transcript_queue.put(result)
                
        except Exception as e:
            self.logger.error(f"Error processing audio: {e}")
    
    def process_transcript_queue(self):
        try:
            while not self.transcript_queue.empty():
                result = self.transcript_queue.get_nowait()
                self.add_transcript_text(result)
        except queue.Empty:
            pass
        
        self.root.after(100, self.process_transcript_queue)
    
    def add_transcript_text(self, result):
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if self.timestamps_var.get():
            text = f"[{timestamp}] {result['text']}\n"
        else:
            text = f"{result['text']}\n"
        
        self.transcript_text.insert(tk.END, text)
        self.transcript_text.see(tk.END)
        
        if 'confidence' in result:
            confidence_percent = int(result['confidence'] * 100)
            self.confidence_label.config(text=f"Confidence: {confidence_percent}%")
    
    def clear_transcript(self):
        self.transcript_text.delete(1.0, tk.END)
    
    def save_transcript(self):
        content = self.transcript_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("No Content", "No transcript to save")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"transcript_{timestamp}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            messagebox.showinfo("Saved", f"Transcript saved as {filename}")
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save transcript:\n{e}")
    
    def export_transcript(self):
        content = self.transcript_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("No Content", "No transcript to export")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("JSON files", "*.json"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            try:
                if filename.endswith('.json'):
                    data = {
                        'timestamp': datetime.now().isoformat(),
                        'transcript': content.split('\n'),
                        'metadata': {
                            'audio_source': self.audio_source_var.get(),
                            'timestamps_enabled': self.timestamps_var.get(),
                            'speaker_id_enabled': self.speaker_id_var.get()
                        }
                    }
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                else:
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(content)
                
                messagebox.showinfo("Exported", f"Transcript exported to {filename}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export transcript:\n{e}")
    
    def open_audio_settings(self):
        settings_window = AudioSettingsWindow(self.root, self.config)
        
    def open_recognition_settings(self):
        settings_window = RecognitionSettingsWindow(self.root, self.config)
        
    def show_about(self):
        about_text = """Real-Time Call Transcription v1.0

A comprehensive application for real-time speech-to-text transcription
during video calls and meetings.

Features:
- Real-time audio capture
- High-accuracy speech recognition
- Timestamped transcripts
- Multiple export formats
- Configurable audio sources

Built with Python and Tkinter"""
        
        messagebox.showinfo("About", about_text)
    
    def on_closing(self):
        if self.is_transcribing:
            if messagebox.askokcancel("Quit", "Transcription is active. Stop and quit?"):
                self.stop_transcription()
                self.root.destroy()
        else:
            self.root.destroy()


class AudioSettingsWindow:
    def __init__(self, parent, config):
        self.config = config
        self.window = tk.Toplevel(parent)
        self.window.title("Audio Settings")
        self.window.geometry("400x300")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Sample Rate:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.sample_rate_var = tk.StringVar(value=str(self.config.get('sample_rate', 16000)))
        sample_rate_combo = ttk.Combobox(main_frame, textvariable=self.sample_rate_var,
                                       values=['8000', '16000', '22050', '44100', '48000'])
        sample_rate_combo.grid(row=0, column=1, sticky=tk.EW, padx=(10, 0), pady=5)
        
        ttk.Label(main_frame, text="Channels:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.channels_var = tk.StringVar(value=str(self.config.get('channels', 1)))
        channels_combo = ttk.Combobox(main_frame, textvariable=self.channels_var,
                                    values=['1', '2'])
        channels_combo.grid(row=1, column=1, sticky=tk.EW, padx=(10, 0), pady=5)
        
        ttk.Label(main_frame, text="Chunk Size:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.chunk_var = tk.StringVar(value=str(self.config.get('chunk_size', 1024)))
        chunk_entry = ttk.Entry(main_frame, textvariable=self.chunk_var)
        chunk_entry.grid(row=2, column=1, sticky=tk.EW, padx=(10, 0), pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Save", command=self.save_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.window.destroy).pack(side=tk.LEFT, padx=5)
        
        main_frame.columnconfigure(1, weight=1)
        
    def save_settings(self):
        try:
            self.config.set('sample_rate', int(self.sample_rate_var.get()))
            self.config.set('channels', int(self.channels_var.get()))
            self.config.set('chunk_size', int(self.chunk_var.get()))
            self.config.save()
            messagebox.showinfo("Settings", "Audio settings saved successfully")
            self.window.destroy()
        except ValueError as e:
            messagebox.showerror("Invalid Input", "Please enter valid numeric values")


class RecognitionSettingsWindow:
    def __init__(self, parent, config):
        self.config = config
        self.window = tk.Toplevel(parent)
        self.window.title("Recognition Settings")
        self.window.geometry("400x350")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Recognition Engine:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.engine_var = tk.StringVar(value=self.config.get('recognition_engine', 'google'))
        engine_combo = ttk.Combobox(main_frame, textvariable=self.engine_var,
                                  values=['google', 'azure', 'aws'])
        engine_combo.grid(row=0, column=1, sticky=tk.EW, padx=(10, 0), pady=5)
        
        ttk.Label(main_frame, text="Language:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.language_var = tk.StringVar(value=self.config.get('language', 'en-US'))
        language_combo = ttk.Combobox(main_frame, textvariable=self.language_var,
                                    values=['en-US', 'en-GB', 'es-ES', 'fr-FR', 'de-DE', 'it-IT'])
        language_combo.grid(row=1, column=1, sticky=tk.EW, padx=(10, 0), pady=5)
        
        ttk.Label(main_frame, text="API Key:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.api_key_var = tk.StringVar(value=self.config.get('api_key', ''))
        api_key_entry = ttk.Entry(main_frame, textvariable=self.api_key_var, show="*")
        api_key_entry.grid(row=2, column=1, sticky=tk.EW, padx=(10, 0), pady=5)
        
        self.enhance_var = tk.BooleanVar(value=self.config.get('enhance_audio', True))
        enhance_check = ttk.Checkbutton(main_frame, text="Audio Enhancement", 
                                      variable=self.enhance_var)
        enhance_check.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=10)
        
        self.profanity_var = tk.BooleanVar(value=self.config.get('filter_profanity', False))
        profanity_check = ttk.Checkbutton(main_frame, text="Filter Profanity", 
                                        variable=self.profanity_var)
        profanity_check.grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Save", command=self.save_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.window.destroy).pack(side=tk.LEFT, padx=5)
        
        main_frame.columnconfigure(1, weight=1)
        
    def save_settings(self):
        self.config.set('recognition_engine', self.engine_var.get())
        self.config.set('language', self.language_var.get())
        self.config.set('api_key', self.api_key_var.get())
        self.config.set('enhance_audio', self.enhance_var.get())
        self.config.set('filter_profanity', self.profanity_var.get())
        self.config.save()
        messagebox.showinfo("Settings", "Recognition settings saved successfully")
        self.window.destroy()


def main():
    root = tk.Tk()
    app = TranscriptionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()