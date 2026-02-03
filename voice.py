import pyttsx3

def speak(text):
    print(f"LILLY: {text}")
    try:
        engine = pyttsx3.init('sapi5')
        voices = engine.getProperty('voices')
        if len(voices) > 1:
            engine.setProperty('voice', voices[1].id) # Lilly's voice
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print(f"Voice Error: {e}")