# Voice Stack Proof of Concept

A complete voice assistant system that combines wake word detection, speech recognition, and smart home control using Kasa smart plugs.

## 🎯 Overview

This proof of concept demonstrates a fully functional voice assistant that can:
- Listen for wake words ("computer")
- Process voice commands naturally
- Control Kasa smart plugs via voice
- Provide audio feedback
- Handle multiple speech recognition engines

## 🚀 Features

### Core Functionality
- **Wake Word Detection**: Listens for "computer" to activate
- **Natural Commands**: Single-phrase commands like "computer, turn on the light"
- **Smart Plug Control**: Controls Kasa smart plugs at specified IP addresses
- **Time Queries**: Ask for current time
- **Voice Feedback**: Text-to-speech responses
- **Exit Commands**: Voice-controlled shutdown

### Speech Recognition
- **Primary**: Vosk with Gigaspeech model (high accuracy, offline)
- **Fallback**: Google Speech Recognition (cloud-based)
- **Offline**: Sphinx recognition (basic, offline)
- **Fuzzy Matching**: Handles speech recognition errors gracefully

### Smart Home Integration
- **Kasa Protocol**: Direct communication with TP-Link Kasa devices
- **Encryption**: Proper Kasa encryption/decryption
- **Device Discovery**: Network scanning to find Kasa devices
- **Error Handling**: Robust connection management

## 📁 File Structure

```
voice-stack-poc/
├── README.md                           # This file
├── fast_voice_assistant.py             # ⭐ RECOMMENDED - Fast, optimized version
├── simple_voice_assistant.py           # Basic Vosk-only version
├── improved_voice_assistant.py         # Multi-engine recognition
├── voice_assistant.py                  # Original full-featured version
├── kasa_controller.py                   # Smart plug control module
├── test_kasa.py                        # Test Kasa device connection
├── find_kasa.py                        # Network discovery for Kasa devices
├── test_simple.py                      # Simple Kasa testing
├── requirements_improved.txt           # Dependencies for improved version
├── vosk-model-en-us-0.42-gigaspeech/  # High-quality Vosk model
└── vosk-model-small-en-us-0.15/       # Lightweight Vosk model
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Linux system with ALSA audio support
- Microphone and speakers
- Kasa smart plug on local network

### Installation Steps

1. **Clone and navigate to the project:**
   ```bash
   cd /path/to/voice-stack-poc
   ```

2. **Install core dependencies:**
   ```bash
   pip install vosk pyaudio TTS
   ```

3. **For improved version (optional):**
   ```bash
   pip install SpeechRecognition pocketsphinx
   ```

4. **Download Vosk models:**
   - Small model: [vosk-model-small-en-us-0.15](https://alphacephei.com/vosk/models)
   - Gigaspeech model: [vosk-model-en-us-0.42-gigaspeech](https://alphacephei.com/vosk/models)

5. **Extract models to project directory**

## 🎤 Usage

### Quick Start (Recommended)
```bash
python3 fast_voice_assistant.py
```

### Available Commands
- **"computer, turn on the light"** - Turn on smart plug
- **"computer, turn off the light"** - Turn off smart plug
- **"computer, what time is it"** - Get current time
- **"computer, exit software"** - Shutdown assistant

### Alternative Versions
```bash
# Basic version (Vosk only)
python3 simple_voice_assistant.py

# Multi-engine version (Vosk + Google + Sphinx)
python3 improved_voice_assistant.py

# Original full-featured version
python3 voice_assistant.py
```

## 🔧 Configuration

### Smart Plug Setup
1. **Find your Kasa device IP:**
   ```bash
   python3 find_kasa.py
   ```

2. **Test connection:**
   ```bash
   python3 test_kasa.py
   ```

3. **Update IP address in voice assistant files:**
   ```python
   self.kasa_ip = "192.168.0.250"  # Replace with your device IP
   ```

### Audio Configuration
- Ensure microphone is working: `arecord -l`
- Test audio playback: `aplay /usr/share/sounds/alsa/Front_Left.wav`
- Adjust microphone sensitivity if needed

## 🎯 Voice Assistant Versions

### Fast Voice Assistant (Recommended)
- **File**: `fast_voice_assistant.py`
- **Features**: Optimized for speed, minimal noise pickup
- **Recognition**: Vosk Gigaspeech model
- **Best for**: Daily use, responsive interaction

### Simple Voice Assistant
- **File**: `simple_voice_assistant.py`
- **Features**: Basic functionality, Vosk only
- **Recognition**: Vosk with fuzzy matching
- **Best for**: Learning, basic testing

### Improved Voice Assistant
- **File**: `improved_voice_assistant.py`
- **Features**: Multiple recognition engines, fallback systems
- **Recognition**: Vosk → Google → Sphinx
- **Best for**: Maximum accuracy, complex environments

## 🔍 Troubleshooting

### Common Issues

#### Audio Problems
```bash
# Check audio devices
arecord -l
aplay -l

# Test microphone
arecord -d 5 test.wav
aplay test.wav
```

#### Kasa Connection Issues
```bash
# Test Kasa connection
python3 test_kasa.py

# Find Kasa devices
python3 find_kasa.py

# Check network connectivity
ping 192.168.0.250
```

#### Speech Recognition Issues
- Speak clearly and at normal volume
- Reduce background noise
- Try different microphone positions
- Use the improved version for better accuracy

### Performance Optimization
- Use `fast_voice_assistant.py` for best performance
- Close unnecessary applications
- Ensure good internet connection (for Google fallback)
- Use wired microphone for better quality

## 🧪 Testing

### Test Smart Plug Control
```bash
python3 test_simple.py
```

### Test Network Discovery
```bash
python3 find_kasa.py
```

### Test Voice Recognition
```bash
python3 simple_voice_assistant.py
# Say "computer, turn on the light"
```

## 📊 Performance Comparison

| Version | Speed | Accuracy | Noise Handling | Complexity |
|---------|-------|----------|----------------|------------|
| Fast | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| Simple | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| Improved | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

## 🔮 Future Enhancements

- **Custom Wake Words**: Train personalized wake words
- **Multiple Devices**: Control multiple Kasa devices
- **Voice Profiles**: User-specific command recognition
- **Home Automation**: Integration with other smart home devices
- **Cloud Integration**: Weather, news, calendar queries
- **Mobile App**: Remote control and monitoring

## 📝 Technical Details

### Architecture
- **Wake Word Detection**: Continuous listening for activation
- **Command Processing**: Natural language understanding
- **Device Control**: Direct Kasa protocol communication
- **Audio Pipeline**: Real-time speech processing

### Dependencies
- **vosk**: Offline speech recognition
- **pyaudio**: Audio input/output
- **TTS**: Text-to-speech synthesis
- **SpeechRecognition**: Multi-engine speech recognition
- **socket**: Network communication with Kasa devices

### Security
- **Local Processing**: No cloud dependency for core functions
- **Encrypted Communication**: Secure Kasa protocol
- **No Data Collection**: All processing happens locally

## 🤝 Contributing

This is a proof of concept demonstrating voice assistant capabilities. Feel free to:
- Report issues and bugs
- Suggest improvements
- Add new features
- Optimize performance

## 📄 License

This project is for educational and proof-of-concept purposes.

---

**Note**: This voice assistant requires a Kasa smart plug and proper audio setup. Ensure your microphone and speakers are working correctly before use.