#!/usr/bin/env python3
"""
Simplified Voice Assistant - Bypasses complex JSON parsing
Uses basic socket communication for Kasa control
"""

import pyaudio
import json
import vosk
import os
import wave
import time
import socket
import struct
from TTS.api import TTS

class SimpleVoiceAssistant:
    def __init__(self):
        # Initialize Vosk model - using larger model for better accuracy
        self.model_path = "/home/daurham/ForgeWorld/voice-stack-poc/vosk-model-en-us-0.42-gigaspeech"
        self.model = vosk.Model(self.model_path)
        self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
        
        # Set partial results for better real-time recognition
        self.recognizer.SetWords(True)
        self.recognizer.SetPartialWords(True)
        
        # Initialize TTS
        self.tts = TTS("tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False, gpu=False)
        
        # Audio settings
        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 16000
        
        # Kasa smart plug settings
        self.kasa_ip = "192.168.0.250"  # East Lamp
        self.kasa_port = 9999
        
        # Initialize audio
        self.pa = pyaudio.PyAudio()
        self.stream = None
        
    def speak(self, text):
        """Convert text to speech and play it"""
        print(f"Assistant: {text}")
        self.tts.tts_to_file(text=text, file_path="response.wav")
        os.system("aplay response.wav")
        
    def kasa_encrypt(self, string):
        """Encrypt string using Kasa's encryption method"""
        key = 171
        result = struct.pack('>I', len(string))
        for i in string.encode('utf-8'):
            a = key ^ i
            key = a
            result += bytes([a])
        return result
    
    def control_kasa_plug(self, action):
        """Control Kasa smart plug (on/off) using simple socket communication"""
        try:
            # Create socket connection
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((self.kasa_ip, self.kasa_port))
            
            # Create command
            if action == "on":
                command = {"system": {"set_relay_state": {"state": 1}}}
            else:
                command = {"system": {"set_relay_state": {"state": 0}}}
            
            # Send command
            command_json = json.dumps(command)
            encrypted_command = self.kasa_encrypt(command_json)
            sock.send(encrypted_command)
            
            # Get response (we don't need to parse it for simple on/off)
            response = sock.recv(1024)
            sock.close()
            
            print(f"✓ Sent {action} command to {self.kasa_ip}")
            return True
            
        except Exception as e:
            print(f"✗ Error controlling smart plug: {e}")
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
    
    def fuzzy_match_command(self, command):
        """Use fuzzy matching to handle speech recognition errors"""
        command = command.lower()
        
        # Check for exit commands first
        exit_variations = [
            "exit software", "exit", "quit", "stop", "shutdown", "close", "end",
            "exit assistant", "quit assistant", "stop assistant", "shutdown assistant"
        ]
        
        if any(variation in command for variation in exit_variations):
            return "exit"
        
        # Check for time commands
        time_variations = [
            "what time", "current time", "time", "what's the time", "tell me the time",
            "time now", "what time is it", "clock"
        ]
        
        if any(variation in command for variation in time_variations):
            return "time"
        
        # Common variations and misrecognitions
        on_variations = [
            "turn on", "turnon", "turnin", "turning on", "turning", "on", "activate", "enable"
        ]
        off_variations = [
            "turn off", "turnoff", "turn of", "turning off", "turning", "off", "deactivate", "disable"
        ]
        light_variations = [
            "light", "lights", "lamp", "lamps", "bulb", "bulbs", "switch", "switches"
        ]
        
        # Check for ON commands
        has_on = any(variation in command for variation in on_variations)
        has_off = any(variation in command for variation in off_variations)
        has_light = any(variation in command for variation in light_variations)
        
        if has_on and has_light:
            return "on"
        elif has_off and has_light:
            return "off"
        elif "on" in command and has_light:
            return "on"
        elif "off" in command and has_light:
            return "off"
        
        return None
    
    def process_command(self, command):
        """Process voice command and execute appropriate action"""
        command = command.lower()
        
        # Remove "computer" from the command to focus on the action
        command = command.replace("computer", "").replace(",", "").strip()
        
        # Use fuzzy matching
        action = self.fuzzy_match_command(command)
        
        if action == "exit":
            self.speak("Goodbye! Shutting down the voice assistant.")
            return "exit"
        elif action == "time":
            from datetime import datetime
            current_time = datetime.now().strftime("%I:%M %p")
            self.speak(f"The current time is {current_time}")
        elif action == "on":
            if self.control_kasa_plug("on"):
                self.speak("The light is now on.")
            else:
                self.speak("Sorry, I couldn't turn on the light.")
        elif action == "off":
            if self.control_kasa_plug("off"):
                self.speak("The light is now off.")
            else:
                self.speak("Sorry, I couldn't turn off the light.")
        else:
            self.speak("I didn't understand that command. Try saying 'computer, turn on the light' or 'computer, turn off the light'.")
    
    def start_listening(self):
        """Main loop - listen for wake word and command together"""
        print("Simple Voice Assistant Started!")
        print("Available commands:")
        print("  - 'computer, turn on the light'")
        print("  - 'computer, turn off the light'") 
        print("  - 'computer, what time is it'")
        print("  - 'computer, exit software'")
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
                            result = self.process_command(text)
                            if result == "exit":
                                return  # Exit the main loop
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
    assistant = SimpleVoiceAssistant()
    assistant.start_listening()

if __name__ == "__main__":
    main()
