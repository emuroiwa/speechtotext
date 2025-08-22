# Real-Time Call Transcription Application

A comprehensive Python application for real-time speech-to-text transcription during video calls, meetings, and other audio sources. Features a modern GUI, multiple speech recognition engines, and advanced audio processing capabilities.

## 🚀 Features

### Core Functionality
- **Real-time audio capture** from microphone or system audio
- **High-accuracy speech recognition** using Google, Azure, or AWS APIs
- **Live transcription display** with real-time updates
- **Timestamped transcripts** for easy reference
- **Multiple export formats** (TXT, JSON)
- **Pause/Resume functionality** for flexible control

### Advanced Features
- **Speaker identification** (basic implementation)
- **Confidence scoring** for transcription quality assessment
- **Audio enhancement** with noise reduction and normalization
- **Multiple language support** for international use
- **Configurable audio sources** (microphone, system audio, specific devices)
- **Professional GUI** with modern interface design
- **Auto-save functionality** to prevent data loss

### Technical Features
- **Multi-threaded processing** for smooth real-time operation
- **Queue-based audio processing** for stable performance
- **Comprehensive error handling** with user-friendly messages
- **Flexible configuration system** with multiple profiles
- **Plugin architecture** for easy extension

## 📋 Requirements

### System Requirements
- **Python 3.7+**
- **Operating System**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **RAM**: 4GB minimum, 8GB recommended
- **Audio**: Working microphone or audio input device

### API Requirements (Optional)
- **Google Speech API**: For best accuracy (free tier available)
- **Azure Speech Services**: Alternative high-quality option
- **AWS Transcribe**: Enterprise-grade option

## 🛠 Installation

### 1. Clone or Download
```bash
git clone <repository-url>
cd speechtotext
```

### 2. Create Virtual Environment (Recommended)
```bash
python -m venv transcription_env

# On Windows:
transcription_env\\Scripts\\activate

# On macOS/Linux:
source transcription_env/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. System-Specific Setup

#### Windows
```bash
# Install additional Windows audio support
pip install pywin32
```

#### Linux (Ubuntu/Debian)
```bash
# Install system audio libraries
sudo apt update
sudo apt install portaudio19-dev python3-dev
sudo apt install pulseaudio pulseaudio-utils  # For system audio capture
```

#### macOS
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install PortAudio
brew install portaudio
```

### 5. Configuration Setup
```bash
# Run the application once to generate default config
python main.py

# Edit config.json with your API keys and preferences
```

## 🚦 Quick Start

### Basic Usage
1. **Launch the application**:
   ```bash
   python main.py
   ```

2. **Select audio source** from the dropdown menu

3. **Click "Start Transcription"** to begin

4. **Speak or play audio** - transcription appears in real-time

5. **Click "Stop Transcription"** when finished

6. **Export your transcript** using the Export button

### First-Time Setup
1. **Audio Source**: Select your preferred microphone or audio device
2. **API Configuration**: Add your speech recognition API key in Settings → Recognition Settings
3. **Test**: Use the built-in audio test to verify everything works

## ⚙️ Configuration

### Audio Settings
```json
{
    "sample_rate": 16000,        // Audio quality (8000-48000)
    "channels": 1,               // Mono (1) or Stereo (2)
    "chunk_size": 1024,          // Buffer size (512-8192)
    "enhance_audio": true        // Enable noise reduction
}
```

### Recognition Settings
```json
{
    "recognition_engine": "google",  // google, azure, aws
    "language": "en-US",            // Language code
    "api_key": "your-api-key-here", // API key for selected engine
    "filter_profanity": false,      // Content filtering
    "confidence_threshold": 0.5     // Minimum confidence for results
}
```

### API Key Setup

#### Google Speech Recognition
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable the Speech-to-Text API
3. Create credentials and download JSON key file
4. Set `api_key` to the path of your JSON file

#### Azure Speech Services
1. Create an Azure account and Speech resource
2. Get your subscription key from Azure portal
3. Set `api_key` to your subscription key
4. Set `recognition_engine` to "azure"

#### AWS Transcribe
1. Set up AWS credentials using AWS CLI
2. Ensure proper IAM permissions for Transcribe
3. Set `recognition_engine` to "aws"

## 📱 User Interface Guide

### Main Window
- **Toolbar**: Start/Stop/Pause buttons and audio source selection
- **Transcript Area**: Real-time text display with timestamps
- **Status Bar**: Shows current status and audio levels
- **Control Panel**: Options for timestamps, speaker ID, and export

### Menu Options
- **File Menu**: Save, export, clear transcript
- **Settings Menu**: Audio and recognition configuration
- **Help Menu**: About information and help

### Keyboard Shortcuts
- **Ctrl+S**: Save transcript
- **Ctrl+E**: Export transcript
- **Ctrl+L**: Clear transcript
- **F1**: Show help
- **Space**: Start/Stop transcription (when focused)

## 📊 Usage Examples

### Video Call Transcription
1. Join your video call (Zoom, Teams, etc.)
2. Set audio source to "System Audio" or "Loopback"
3. Start transcription before the meeting begins
4. The app captures all audio from your system
5. Export transcript after the call

### Interview Recording
1. Connect external microphone for better quality
2. Set sample rate to 44100 for high quality
3. Enable audio enhancement for noise reduction
4. Use timestamps for easy reference
5. Export as JSON to preserve metadata

### Language Learning
1. Set language to target language (e.g., "es-ES" for Spanish)
2. Practice speaking and see real-time feedback
3. Use confidence scores to gauge pronunciation quality
4. Save transcripts to track progress

## 🔧 Troubleshooting

### Common Issues

#### "No Audio Devices Found"
- **Solution**: Check microphone connections and permissions
- **Windows**: Go to Settings → Privacy → Microphone
- **macOS**: System Preferences → Security & Privacy → Microphone
- **Linux**: Check PulseAudio configuration

#### "Recognition API Error"
- **Check API key**: Ensure key is valid and properly configured
- **Check quota**: Verify you haven't exceeded API limits
- **Check network**: Ensure internet connectivity

#### Poor Audio Quality
- **Adjust sample rate**: Try 44100 Hz for better quality
- **Enable audio enhancement**: Turn on noise reduction
- **Check microphone**: Use external mic for better results
- **Reduce background noise**: Find quieter environment

#### High CPU Usage
- **Reduce chunk size**: Lower from 1024 to 512
- **Disable audio enhancement**: Turn off if not needed
- **Close other applications**: Free up system resources

### Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| "PyAudio initialization failed" | Missing audio drivers | Install PortAudio system package |
| "API key not found" | Missing or invalid API key | Configure API key in settings |
| "Audio device busy" | Device in use by another app | Close other audio applications |
| "Network timeout" | Poor internet connection | Check connectivity and retry |

## 🧪 Testing

### Run Built-in Tests
```bash
# Test audio capture
python audio_capture.py

# Test speech recognition
python speech_recognition_module.py

# Test configuration
python config.py
```

### Manual Testing
1. **Audio Test**: Verify microphone input levels
2. **Recognition Test**: Test with known phrases
3. **Export Test**: Verify file saving works
4. **Performance Test**: Run for extended periods

## 🔒 Privacy and Security

### Data Handling
- **Local Processing**: Audio stays on your machine until sent to API
- **API Privacy**: Review terms of service for your chosen API provider
- **No Storage**: Application doesn't permanently store audio data
- **Secure Transfer**: All API communications use HTTPS

### Best Practices
- **Consent**: Always inform participants about recording
- **Compliance**: Follow local laws regarding call recording
- **API Keys**: Keep API keys secure and never share them
- **Updates**: Keep the application updated for security patches

### Call Recording Legal Notice
⚠️ **Important**: Recording calls may require consent from all parties. Check your local laws and company policies before recording any calls or meetings.

## 🚀 Advanced Usage

### Multiple Recognition Engines
```python
# Use consensus from multiple engines for better accuracy
from speech_recognition_module import MultiEngineRecognizer
from config import Config

config = Config()
recognizer = MultiEngineRecognizer(config)
```

### Custom Audio Processing
```python
# Add custom audio filters
def custom_audio_filter(audio_data):
    # Your custom processing here
    return processed_audio

# Integrate with AudioCapture
capture = AudioCapture(config)
capture.add_custom_filter(custom_audio_filter)
```

### Streaming Recognition
```python
# Use streaming for lower latency
from speech_recognition_module import StreamingSpeechRecognizer

streaming = StreamingSpeechRecognizer(config)
streaming.start_streaming(result_callback)
```

## 📈 Performance Optimization

### For Low-End Systems
- Set `sample_rate` to 16000
- Set `chunk_size` to 512
- Disable `enhance_audio`
- Use local recognition engine if available

### For High-Quality Recording
- Set `sample_rate` to 48000
- Set `chunk_size` to 2048
- Enable `enhance_audio`
- Use external microphone

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create feature branch
3. Install development dependencies: `pip install -r requirements-dev.txt`
4. Run tests: `pytest`
5. Submit pull request

### Code Style
- Follow PEP 8 guidelines
- Add docstrings to all functions
- Include type hints where possible
- Write tests for new features

## 📄 License

This project is licensed under the MIT License. See LICENSE file for details.

## 🆘 Support

### Getting Help
- **Issues**: Report bugs on GitHub Issues
- **Discussions**: Ask questions in GitHub Discussions
- **Documentation**: Check this README and code comments

### Contact
- **Email**: [your-email@example.com]
- **GitHub**: [your-github-username]

## 🎯 Roadmap

### Planned Features
- [ ] Real-time translation capabilities
- [ ] Advanced speaker diarization
- [ ] Meeting summary generation
- [ ] Integration with calendar applications
- [ ] Mobile app companion
- [ ] Cloud synchronization
- [ ] Advanced analytics dashboard

### Version History
- **v1.0.0**: Initial release with core functionality
- **v1.1.0**: Added Azure and AWS support
- **v1.2.0**: Improved audio processing and GUI
- **v1.3.0**: Added configuration profiles and streaming

---

## 🙏 Acknowledgments

- **PyAudio**: Cross-platform audio I/O
- **SpeechRecognition**: Python speech recognition library
- **Tkinter**: Built-in Python GUI framework
- **NumPy**: Numerical computing library
- **Various APIs**: Google, Azure, AWS for speech recognition services

---

*Built with ❤️ for seamless call transcription*