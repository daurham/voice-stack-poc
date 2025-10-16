from vosk import Model, KaldiRecognizer
import sys, os, wave, json

model = Model(lang="en-us")
rec = KaldiRecognizer(model, 16000)

# Record ~5 seconds after wake word
os.system("arecord -d 5 -r 16000 -f S16_LE command.wav")
wf = wave.open("command.wav", "rb")

while True:
    data = wf.readframes(4000)
    if len(data) == 0:
        break
    if rec.AcceptWaveform(data):
        result = json.loads(rec.Result())
        print("You said:", result.get("text", ""))
