#!/usr/bin/env python3
"""
Fast Voice Assistant - Redesigned for speed and accuracy
Uses continuous listening with wake word detection, then quick command processing
"""

import pyaudio
import json
import vosk
import os
import time
import socket
import struct
import threading
from datetime import datetime
from TTS.api import TTS

class FastVoiceAssistant:
    def __init__(self):
        # Initialize Vosk model
        self.model_path = "/home/daurham/ForgeWorld/voice-stack-poc/vosk-model-en-us-0.42-gigaspeech"
        self.model = vosk.Model(self.model_path)
        self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
        
        # Initialize TTS
        self.tts = TTS("tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False, gpu=False)
        
        # Audio settings
        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 16000
        
        # Kasa smart plug settings
        self.kasa_ip = "192.168.0.250"
        self.kasa_port = 9999
        
        # Initialize audio
        self.pa = pyaudio.PyAudio()
        self.stream = None
        
        # State management
        self.is_listening = False
        self.wake_word_detected = False
        self.command_buffer = ""
        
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
        """Control Kasa smart plug (on/off)"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)  # Shorter timeout
            sock.connect((self.kasa_ip, self.kasa_port))
            
            if action == "on":
                command = {"system": {"set_relay_state": {"state": 1}}}
            else:
                command = {"system": {"set_relay_state": {"state": 0}}}
            
            command_json = json.dumps(command)
            encrypted_command = self.kasa_encrypt(command_json)
            sock.send(encrypted_command)
            sock.close()
            
            print(f"✓ Sent {action} command to {self.kasa_ip}")
            return True
            
        except Exception as e:
            print(f"✗ Error controlling smart plug: {e}")
            return False
    
    def process_command(self, command):
        """Process voice command quickly"""
        command = command.lower().strip()
        
        # Quick keyword matching - no complex fuzzy logic
        if any(word in command for word in ["turn on", "light on", "on"]):
            if any(word in command for word in ["light", "lamp"]):
                if self.control_kasa_plug("on"):
                    self.speak("Light is on")
                return True
                
        elif any(word in command for word in ["turn off", "light off", "off"]):
            if any(word in command for word in ["light", "lamp"]):
                if self.control_kasa_plug("off"):
                    self.speak("Light is off")
                return True
                
        elif any(word in command for word in ["time", "clock"]):
            current_time = datetime.now().strftime("%I:%M %p")
            self.speak(f"It's {current_time}")
            return True
            
        elif any(word in command for word in ["exit", "quit", "stop", "shutdown"]):
            self.speak("Goodbye")
            return "exit"
            
        return False
    
    def listen_for_wake_word(self):
        """Fast wake word detection"""
        print("Listening for 'computer'...")
        
        # Short listening window - only 2 seconds
        start_time = time.time()
        while time.time() - start_time < 2.0:
            if self.stream:
                data = self.stream.read(self.CHUNK, exception_on_overflow=False)
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get('text', '').lower()
                    
                    if 'computer' in text:
                        print(f"Wake word detected: {text}")
                        return True
        return False
    
    def listen_for_command(self):
        """Quick command listening - 3 seconds max"""
        print("Listening for command...")
        
        start_time = time.time()
        command_text = ""
        
        while time.time() - start_time < 3.0:
            if self.stream:
                data = self.stream.read(self.CHUNK, exception_on_overflow=False)
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get('text', '').strip()
                    if text:
                        command_text += " " + text
                        print(f"Command: {command_text}")
                        
                        # Process immediately if we have a clear command
                        if self.process_command(command_text):
                            return True
        
        if command_text:
            print(f"Final command: {command_text}")
            return self.process_command(command_text)
        
        return False
    
    def start_listening(self):
        """Main loop - optimized for speed"""
        print("Fast Voice Assistant Started!")
        print("Say 'computer' then your command quickly")
        print("Commands: turn on/off light, time, exit")
        print("Press Ctrl+C to exit")
        
        try:
            while True:
                # Initialize audio stream
                self.stream = self.pa.open(format=self.FORMAT,
                                          channels=self.CHANNELS,
                                          rate=self.RATE,
                                          input=True,
                                          frames_per_buffer=self.CHUNK)
                
                # Step 1: Listen for wake word (2 seconds max)
                if self.listen_for_wake_word():
                    # Step 2: Quick command listening (3 seconds max)
                    result = self.listen_for_command()
                    if result == "exit":
                        break
                
                # Close stream and brief pause
                self.stream.stop_stream()
                self.stream.close()
                time.sleep(0.5)  # Short pause between cycles
                
        except KeyboardInterrupt:
            print("\nShutting down...")
        finally:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            self.pa.terminate()

def main():
    assistant = FastVoiceAssistant()
    assistant.start_listening()

if __name__ == "__main__":
    main()
