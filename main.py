import os
import sys
import argparse
import threading 
import time
from dotenv import load_dotenv
from core.voice import speak, listen
from core.registry import SkillRegistry
from core.engine import JarvisEngine
from gui.app import run_gui as run_gui_app

load_dotenv()

if not os.environ.get("GROQ_API_KEY"):
    print("Error: GROQ_API_KEY not found in .env file.")
    sys.exit(1)

def lilly_loop(pause_event, registry, args):
    """Main loop for Lilly. Recognizes 'Lilly' as the wake word."""
    engine_brain = JarvisEngine(registry)

    speak("Lilly Online. Ready for command.")

    while True:
        if pause_event.is_set():
            time.sleep(0.5)
            continue

        user_query = listen()
            
        if user_query == "none" or not user_query:
            continue

        if "quit" in user_query or "exit" in user_query: 
            speak("Goodbye!")
            break
        
        # Direct commands or 'Lilly' wake word
        direct_commands = ["open", "search", "who", "what", "time", "how"]
        is_direct = any(cmd in user_query for cmd in direct_commands)
        
        if "lilly" not in user_query and not is_direct:
            continue
            
        # Clean query to prevent Lilly from getting confused by her own name
        clean_query = user_query.replace("lilly", "").strip()
        
        try:
            print(f"Thinking: {clean_query}")
            response = engine_brain.run_conversation(clean_query)
            
            if response and not pause_event.is_set():
                speak(response)
        except Exception as e:
            print(f"Loop Error: {e}")
            speak("I encountered a system error.")

def main():
    parser = argparse.ArgumentParser(description="LILLY AI Assistant")
    parser.add_argument("--text", action="store_true", help="Run in text mode")
    args = parser.parse_args()

    registry = SkillRegistry()
    # Create the skills directory if it doesn't exist to stop the error message
    skills_dir = os.path.join(os.path.dirname(__file__), "skills")
    if not os.path.exists(skills_dir):
        os.makedirs(skills_dir)
        
    registry.load_skills(skills_dir)
    
    pause_event = threading.Event()
    t = threading.Thread(target=lilly_loop, args=(pause_event, registry, args), daemon=True)
    t.start()
    
    # GUI runs in the main thread
    run_gui_app(pause_event)

if __name__ == "__main__":
    main()