#!/usr/bin/env python3
"""
Improved Voice Assistant with Better Speech Recognition
Uses multiple speech recognition options for better accuracy
"""

import pyaudio
import json
import vosk
import os
import wave
import time
import socket
import struct
import speech_recognition as sr
from TTS.api import TTS

class ImprovedVoiceAssistant:
    def __init__(self):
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
        
        # Initialize Vosk model for better accuracy
        self.model_path = "/home/daurham/ForgeWorld/voice-stack-poc/vosk-model-en-us-0.42-gigaspeech"
        self.model = vosk.Model(self.model_path)
        self.vosk_recognizer = vosk.KaldiRecognizer(self.model, 16000)
        
        # Initialize speech recognition as fallback
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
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
    
    def listen_for_command(self):
        """Listen for voice command using improved speech recognition"""
        print("Listening for command...")
        
        try:
            # Use Vosk model as primary recognition (better accuracy)
            with self.microphone as source:
                # Listen for audio with timeout
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            # Convert audio to format Vosk can use
            audio_data = audio.get_wav_data()
            
            # Try Vosk recognition first (best accuracy with your new model)
            try:
                if self.vosk_recognizer.AcceptWaveform(audio_data):
                    result = json.loads(self.vosk_recognizer.Result())
                    text = result.get('text', '').strip()
                    if text:
                        print(f"Vosk recognition: {text}")
                        return text.lower()
            except Exception as e:
                print(f"Vosk recognition error: {e}")
            
            # Fallback to Google Speech Recognition
            try:
                text = self.recognizer.recognize_google(audio)
                print(f"Google recognition: {text}")
                return text.lower() if text else ""
            except sr.UnknownValueError:
                print("Google couldn't understand audio")
            except sr.RequestError as e:
                print(f"Google recognition error: {e}")
            
            # Final fallback to Sphinx
            try:
                text = self.recognizer.recognize_sphinx(audio)
                print(f"Sphinx recognition: {text}")
                return text.lower() if text else ""
            except sr.UnknownValueError:
                print("Sphinx couldn't understand audio")
            except sr.RequestError as e:
                print(f"Sphinx recognition error: {e}")
            
            return ""
            
        except sr.WaitTimeoutError:
            print("No speech detected")
            return ""
        except Exception as e:
            print(f"Recognition error: {e}")
            return ""
    
    def fuzzy_match_command(self, command):
        """Use fuzzy matching to handle speech recognition errors"""
        if not command:
            return None
            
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
            "turn on", "turnon", "turnin", "turning on", "turning", "on", "activate", "enable",
            "turn up", "turnup", "light on", "lighton", "switch on", "switchon"
        ]
        off_variations = [
            "turn off", "turnoff", "turn of", "turning off", "turning", "off", "deactivate", "disable",
            "turn down", "turndown", "light off", "lightoff", "switch off", "switchoff"
        ]
        light_variations = [
            "light", "lights", "lamp", "lamps", "bulb", "bulbs", "switch", "switches",
            "lite", "lites", "lamp", "lamps"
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
        if not command:
            self.speak("I didn't hear anything. Try again.")
            return
            
        print(f"You said: {command}")
        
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
            self.speak("I didn't understand that command. Try saying 'turn on the light' or 'turn off the light'.")
    
    def start_listening(self):
        """Main loop - listen for wake word and command together"""
        print("Improved Voice Assistant Started!")
        print("Available commands:")
        print("  - 'computer, turn on the light'")
        print("  - 'computer, turn off the light'")
        print("  - 'computer, what time is it'")
        print("  - 'computer, exit software'")
        print("This version uses better speech recognition for more natural speech.")
        print("Press Ctrl+C to exit")
        
        try:
            while True:
                print("\nListening for commands...")
                
                # Listen for command
                command = self.listen_for_command()
                
                if command and 'computer' in command:
                    print(f"Detected: {command}")
                    result = self.process_command(command)
                    if result == "exit":
                        return  # Exit the main loop
                elif command:
                    print(f"Heard: {command} (no 'computer' wake word)")
                    # self.speak("Say 'computer' first, then your command.")
                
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
    assistant = ImprovedVoiceAssistant()
    assistant.start_listening()

if __name__ == "__main__":
    main()
