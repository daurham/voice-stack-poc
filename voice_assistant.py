#!/usr/bin/env python3
"""
Voice Assistant with Wake Word Detection and Smart Plug Control
Combines wake word detection, speech recognition, and Kasa smart plug control
"""

import pyaudio
import json
import vosk
import os
import wave
import time
from TTS.api import TTS
from kasa_controller import KasaController

class VoiceAssistant:
    def __init__(self):
        # Initialize Vosk model
        self.model_path = "/home/daurham/ForgeWorld/voice-stack-poc/vosk-model-small-en-us-0.15"
        self.model = vosk.Model(self.model_path)
        self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
        
        # Initialize TTS
        self.tts = TTS("tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False, gpu=False)
        
        # Audio settings
        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 16000
        
        # Initialize Kasa smart plug controller
        # Try the discovered devices first
        self.kasa_controller = KasaController("192.168.0.250")  # East Lamp
        
        # Initialize audio
        self.pa = pyaudio.PyAudio()
        self.stream = None
        
    def speak(self, text):
        """Convert text to speech and play it"""
        print(f"Assistant: {text}")
        self.tts.tts_to_file(text=text, file_path="response.wav")
        os.system("aplay response.wav")
        
    def control_kasa_plug(self, action):
        """Control Kasa smart plug (on/off)"""
        try:
            if action == "on":
                print(f"Turning ON smart plug at {self.kasa_controller.ip}")
                return self.kasa_controller.turn_on()
            elif action == "off":
                print(f"Turning OFF smart plug at {self.kasa_controller.ip}")
                return self.kasa_controller.turn_off()
            else:
                return False
        except Exception as e:
            print(f"Error controlling smart plug: {e}")
            return False
    
    def listen_for_command(self, duration=5):
        """Listen for voice command after wake word"""
        print("Listening for command...")
        
        # Record audio for specified duration
        os.system(f"arecord -d {duration} -r {self.RATE} -f S16_LE command.wav")
        
        # Process the recorded audio
        wf = wave.open("command.wav", "rb")
        command_text = ""
        
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            if self.recognizer.AcceptWaveform(data):
                result = json.loads(self.recognizer.Result())
                command_text = result.get("text", "").lower()
                print(f"You said: {command_text}")
        
        wf.close()
        return command_text
    
    def process_command(self, command):
        """Process voice command and execute appropriate action"""
        command = command.lower()
        
        # Remove "computer" from the command to focus on the action
        command = command.replace("computer", "").replace(",", "").strip()
        
        if "turn on" in command and ("light" in command or "lamp" in command):
            if self.control_kasa_plug("on"):
                self.speak("The light is now on.")
            else:
                self.speak("Sorry, I couldn't turn on the light.")
                
        elif "turn off" in command and ("light" in command or "lamp" in command):
            if self.control_kasa_plug("off"):
                self.speak("The light is now off.")
            else:
                self.speak("Sorry, I couldn't turn off the light.")
                
        elif "light on" in command or "lamp on" in command:
            if self.control_kasa_plug("on"):
                self.speak("The light is now on.")
            else:
                self.speak("Sorry, I couldn't turn on the light.")
                
        elif "light off" in command or "lamp off" in command:
            if self.control_kasa_plug("off"):
                self.speak("The light is now off.")
            else:
                self.speak("Sorry, I couldn't turn off the light.")
                
        else:
            self.speak("I didn't understand that command. Try saying 'computer, turn on the light' or 'computer, turn off the light'.")
    
    def start_listening(self):
        """Main loop - listen for wake word and command together"""
        print("Voice Assistant Started!")
        print("Say commands like: 'computer, turn on the light' or 'computer, turn off the light'")
        print("Press Ctrl+C to exit")
        
        try:
            while True:
                # Initialize audio stream for continuous listening
                self.stream = self.pa.open(format=self.FORMAT,
                                          channels=self.CHANNELS,
                                          rate=self.RATE,
                                          input=True,
                                          frames_per_buffer=self.CHUNK)
                
                print("\nListening for commands...")
                
                # Listen for wake word and command together
                command_detected = False
                while not command_detected:
                    data = self.stream.read(self.CHUNK)
                    if self.recognizer.AcceptWaveform(data):
                        result = json.loads(self.recognizer.Result())
                        text = result.get('text', '').lower()
                        
                        # Check if the phrase contains both wake word and command
                        if 'computer' in text:
                            print(f"Detected: {text}")
                            
                            # Process the command directly from the same phrase
                            self.process_command(text)
                            command_detected = True
                
                # Close stream
                self.stream.stop_stream()
                self.stream.close()
                
                # Small delay before listening again
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\nShutting down voice assistant...")
        finally:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            self.pa.terminate()

def main():
    assistant = VoiceAssistant()
    assistant.start_listening()

if __name__ == "__main__":
    main()
