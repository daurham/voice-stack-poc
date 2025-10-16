import pyaudio
import json
import vosk
import sys

# Initialize Vosk model (you'll need to download a model first)
# Download a model from: https://alphacephei.com/vosk/models
# Unzip it and set the path below
model_path = "/home/daurham/ForgeWorld/voice-stack-poc/vosk-model-small-en-us-0.15"
model = vosk.Model(model_path)
recognizer = vosk.KaldiRecognizer(model, 16000)

# Audio settings
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000

pa = pyaudio.PyAudio()
stream = pa.open(format=FORMAT,
                channels=CHANNELS,
                rate=RATE,
                input=True,
                frames_per_buffer=CHUNK)

print("Listening for wake word...")
print("Say 'computer' to trigger the wake word detection")

while True:
    data = stream.read(CHUNK)
    if recognizer.AcceptWaveform(data):
        result = json.loads(recognizer.Result())
        text = result.get('text', '').lower()
        print(f"Recognized: {text}")
        
        # Check for wake word
        if 'computer' in text:
            print("Wake word detected!")
            break
