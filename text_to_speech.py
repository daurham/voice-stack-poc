import os
from TTS.api import TTS
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False, gpu=False)
tts.tts_to_file(text="The light is on.", file_path="response.wav")
os.system("aplay response.wav")
