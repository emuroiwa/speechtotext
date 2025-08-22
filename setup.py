#!/usr/bin/env python3
"""
Setup script for Real-Time Call Transcription Application
Handles installation, configuration, and system-specific setup
"""

import os
import sys
import subprocess
import platform
import json
from pathlib import Path


class TranscriptionSetup:
    def __init__(self):
        self.system = platform.system().lower()
        self.python_version = sys.version_info
        self.base_dir = Path(__file__).parent.absolute()
        
    def check_python_version(self):
        """Check if Python version is compatible"""
        print("Checking Python version...")
        if self.python_version < (3, 7):
            print(f"❌ Python 3.7+ required. You have {sys.version}")
            return False
        print(f"✅ Python {sys.version} is compatible")
        return True
    
    def install_system_dependencies(self):
        """Install system-specific audio dependencies"""
        print(f"Installing system dependencies for {self.system}...")
        
        try:
            if self.system == "linux":
                self._install_linux_deps()
            elif self.system == "darwin":  # macOS
                self._install_macos_deps()
            elif self.system == "windows":
                self._install_windows_deps()
            
            print("✅ System dependencies installed successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to install system dependencies: {e}")
            return False
    
    def _install_linux_deps(self):
        """Install Linux-specific dependencies"""
        commands = [
            ["sudo", "apt", "update"],
            ["sudo", "apt", "install", "-y", "portaudio19-dev", "python3-dev"],
            ["sudo", "apt", "install", "-y", "pulseaudio", "pulseaudio-utils"]
        ]
        
        for cmd in commands:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"Warning: Command failed: {' '.join(cmd)}")
                print(f"Error: {result.stderr}")
    
    def _install_macos_deps(self):
        """Install macOS-specific dependencies"""
        # Check if Homebrew is installed
        try:
            subprocess.run(["brew", "--version"], capture_output=True, check=True)
            print("✅ Homebrew found")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Homebrew not found. Please install Homebrew first:")
            print('Run: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"')
            return
        
        # Install PortAudio
        subprocess.run(["brew", "install", "portaudio"], capture_output=True)
    
    def _install_windows_deps(self):
        """Install Windows-specific dependencies"""
        print("Windows audio drivers should be installed automatically with PyAudio")
        print("If you encounter issues, install Visual Studio Build Tools")
    
    def install_python_dependencies(self):
        """Install Python package dependencies"""
        print("Installing Python dependencies...")
        
        try:
            # Upgrade pip first
            subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                         check=True)
            
            # Install requirements
            requirements_file = self.base_dir / "requirements.txt"
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], 
                         check=True)
            
            print("✅ Python dependencies installed successfully")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install Python dependencies: {e}")
            return False
    
    def create_default_config(self):
        """Create default configuration file"""
        print("Creating default configuration...")
        
        try:
            from config import Config
            config = Config()
            config.save()
            print("✅ Default configuration created")
            return True
            
        except Exception as e:
            print(f"❌ Failed to create configuration: {e}")
            return False
    
    def test_audio_system(self):
        """Test if audio system is working"""
        print("Testing audio system...")
        
        try:
            import pyaudio
            pa = pyaudio.PyAudio()
            
            # Check for input devices
            input_devices = []
            for i in range(pa.get_device_count()):
                device_info = pa.get_device_info_by_index(i)
                if device_info['maxInputChannels'] > 0:
                    input_devices.append(device_info['name'])
            
            pa.terminate()
            
            if input_devices:
                print(f"✅ Found {len(input_devices)} audio input devices")
                for i, device in enumerate(input_devices[:3]):  # Show first 3
                    print(f"   {i+1}. {device}")
                return True
            else:
                print("❌ No audio input devices found")
                return False
                
        except ImportError:
            print("❌ PyAudio not installed correctly")
            return False
        except Exception as e:
            print(f"❌ Audio system test failed: {e}")
            return False
    
    def test_speech_recognition(self):
        """Test speech recognition without API key"""
        print("Testing speech recognition...")
        
        try:
            import speech_recognition as sr
            r = sr.Recognizer()
            print("✅ SpeechRecognition library loaded successfully")
            
            # Test with a sample audio file (if available)
            print("Note: Add your API keys to config.json for full functionality")
            return True
            
        except ImportError:
            print("❌ SpeechRecognition library not installed")
            return False
        except Exception as e:
            print(f"❌ Speech recognition test failed: {e}")
            return False
    
    def create_desktop_shortcut(self):
        """Create desktop shortcut (Linux/Windows)"""
        try:
            if self.system == "linux":
                self._create_linux_shortcut()
            elif self.system == "windows":
                self._create_windows_shortcut()
            
            print("✅ Desktop shortcut created")
            return True
            
        except Exception as e:
            print(f"❌ Failed to create desktop shortcut: {e}")
            return False
    
    def _create_linux_shortcut(self):
        """Create Linux desktop shortcut"""
        desktop_path = Path.home() / "Desktop" / "Transcription.desktop"
        
        shortcut_content = f"""[Desktop Entry]
Name=Real-Time Transcription
Comment=Speech-to-text transcription application
Exec=python3 {self.base_dir}/main.py
Icon={self.base_dir}/icon.png
Terminal=false
Type=Application
Categories=Audio;Office;Utility;
"""
        
        with open(desktop_path, 'w') as f:
            f.write(shortcut_content)
        
        # Make executable
        os.chmod(desktop_path, 0o755)
    
    def _create_windows_shortcut(self):
        """Create Windows desktop shortcut"""
        try:
            import winshell
            from win32com.client import Dispatch
            
            desktop = winshell.desktop()
            shortcut_path = os.path.join(desktop, "Real-Time Transcription.lnk")
            
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = str(self.base_dir / "main.py")
            shortcut.WorkingDirectory = str(self.base_dir)
            shortcut.IconLocation = str(self.base_dir / "icon.ico")
            shortcut.save()
            
        except ImportError:
            print("Note: Install pywin32 for Windows shortcut creation")
    
    def setup_logging_directory(self):
        """Create logging directory"""
        try:
            log_dir = self.base_dir / "logs"
            log_dir.mkdir(exist_ok=True)
            print("✅ Logging directory created")
            return True
        except Exception as e:
            print(f"❌ Failed to create logging directory: {e}")
            return False
    
    def run_full_setup(self):
        """Run complete setup process"""
        print("🚀 Starting Real-Time Transcription Application Setup")
        print("=" * 60)
        
        setup_steps = [
            ("Python Version Check", self.check_python_version),
            ("System Dependencies", self.install_system_dependencies),
            ("Python Dependencies", self.install_python_dependencies),
            ("Default Configuration", self.create_default_config),
            ("Logging Directory", self.setup_logging_directory),
            ("Audio System Test", self.test_audio_system),
            ("Speech Recognition Test", self.test_speech_recognition),
            ("Desktop Shortcut", self.create_desktop_shortcut),
        ]
        
        results = {}
        for step_name, step_func in setup_steps:
            print(f"\n📋 {step_name}...")
            results[step_name] = step_func()
        
        # Summary
        print("\n" + "=" * 60)
        print("🎯 SETUP SUMMARY")
        print("=" * 60)
        
        for step_name, success in results.items():
            status = "✅ PASSED" if success else "❌ FAILED"
            print(f"{step_name:.<40} {status}")
        
        all_passed = all(results.values())
        
        if all_passed:
            print("\n🎉 Setup completed successfully!")
            print("You can now run the application with: python main.py")
        else:
            print("\n⚠️  Setup completed with some issues.")
            print("Check the failed steps above and resolve them before running the application.")
        
        print("\n📚 Next Steps:")
        print("1. Edit config.json to add your API keys")
        print("2. Run 'python main.py' to start the application")
        print("3. Test with a short recording to verify everything works")
        
        return all_passed


def main():
    """Main setup function"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--help":
            print("Real-Time Transcription Setup Script")
            print("Usage: python setup.py [options]")
            print("Options:")
            print("  --help          Show this help message")
            print("  --quick         Skip system dependencies")
            print("  --test-only     Only run tests")
            return
        
        if sys.argv[1] == "--test-only":
            setup = TranscriptionSetup()
            setup.test_audio_system()
            setup.test_speech_recognition()
            return
        
        if sys.argv[1] == "--quick":
            setup = TranscriptionSetup()
            setup.install_python_dependencies()
            setup.create_default_config()
            setup.test_audio_system()
            return
    
    setup = TranscriptionSetup()
    setup.run_full_setup()


if __name__ == "__main__":
    main()