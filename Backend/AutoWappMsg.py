import speech_recognition as sr
import pywhatkit as kit
import re
from datetime import datetime
import time

class WhatsAppVoiceAssistant:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        print("Calibrating for ambient noise... Please wait.")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=2)
        print("Calibration complete!")
        
    def listen_to_command(self):
        """Listen to voice command and convert to text"""
        try:
            with self.microphone as source:
                print("\n🎤 Listening... (Say: 'msg on whatsapp [contact name] [your message]')")
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=15)
                
            print("🔄 Processing your command...")
            command = self.recognizer.recognize_google(audio).lower()
            print(f"📝 You said: {command}")
            return command
            
        except sr.WaitTimeoutError:
            print("⏱️ No speech detected. Timeout.")
            return None
        except sr.UnknownValueError:
            print("❌ Could not understand audio. Please try again.")
            return None
        except sr.RequestError as e:
            print(f"❌ Could not request results from speech recognition service; {e}")
            return None
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    def parse_whatsapp_command(self, command):
        """Parse the voice command to extract contact name and message"""
        # Pattern: "msg on whatsapp [contact name] [message]"
        # Also accepts: "message on whatsapp", "send message on whatsapp", etc.
        
        patterns = [
            r"(?:msg|message|send message|send msg)\s+on\s+whatsapp\s+(.+)",
            r"(?:msg|message|send message|send msg)\s+(.+)\s+on\s+whatsapp",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                remaining_text = match.group(1).strip()
                
                # Try to split contact name and message
                # Common separators: "to", contact name followed by message
                parts = remaining_text.split(maxsplit=1)
                
                if len(parts) >= 2:
                    contact_name = parts[0]
                    message = parts[1]
                    return contact_name, message
                else:
                    print("❌ Could not parse contact name and message properly.")
                    return None, None
        
        return None, None
    
    def send_whatsapp_message(self, contact_name, message):
        """Send WhatsApp message using pywhatkit"""
        try:
            print(f"\n📱 Preparing to send message to: {contact_name}")
            print(f"💬 Message: {message}")
            
            # Get current time and add 2 minutes for sending
            now = datetime.now()
            hour = now.hour
            minute = now.minute + 2
            
            if minute >= 60:
                minute -= 60
                hour += 1
            
            print(f"⏰ Scheduling message for {hour:02d}:{minute:02d}")
            print("⚠️ WhatsApp Web will open in your browser. Please make sure you're logged in!")
            
            # Send message instantly (pywhatkit will open WhatsApp Web)
            kit.sendwhatmsg(contact_name, message, hour, minute, wait_time=15, tab_close=True)
            
            print("✅ Message sent successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Error sending message: {e}")
            return False
    
    def run(self):
        """Main loop to continuously listen for commands"""
        print("=" * 60)
        print("🤖 WhatsApp Voice Assistant Started!")
        print("=" * 60)
        print("\nCommands you can say:")
        print("  - 'msg on whatsapp John hello'")
        print("  - 'message on whatsapp Mom how are you'")
        print("  - 'send message on whatsapp Sarah see you soon'")
        print("\nSay 'exit' or 'quit' to stop the assistant.")
        print("=" * 60)
        
        while True:
            try:
                command = self.listen_to_command()
                
                if command is None:
                    continue
                
                # Check for exit commands
                if any(word in command for word in ['exit', 'quit', 'stop', 'bye']):
                    print("\n👋 Goodbye! Stopping WhatsApp Voice Assistant.")
                    break
                
                # Check if it's a WhatsApp command
                if 'whatsapp' in command:
                    contact_name, message = self.parse_whatsapp_command(command)
                    
                    if contact_name and message:
                        self.send_whatsapp_message(contact_name, message)
                    else:
                        print("❌ Invalid command format. Please try again.")
                        print("Example: 'msg on whatsapp John hello how are you'")
                else:
                    print("❌ Not a WhatsApp command. Please include 'whatsapp' in your command.")
                
                # Small delay before next listening
                time.sleep(1)
                
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted by user. Stopping WhatsApp Voice Assistant.")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                continue

def main():
    """Entry point of the application"""
    try:
        assistant = WhatsAppVoiceAssistant()
        assistant.run()
    except Exception as e:
        print(f"❌ Failed to start assistant: {e}")
        print("\nMake sure you have installed required packages:")
        print("  pip install SpeechRecognition pywhatkit pyaudio")

if __name__ == "__main__":
    main()
