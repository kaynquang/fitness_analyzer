"""
Text-to-Speech Helper Module
Provides voice feedback for workout app
"""
import pyttsx3
import threading
from queue import Queue

class TTSHelper:
    """Thread-safe TTS helper for non-blocking voice feedback"""
    
    def __init__(self, rate=150, volume=0.9):
        """
        Initialize TTS engine
        
        Args:
            rate: Speech rate (words per minute)
            volume: Volume level (0.0 to 1.0)
        """
        self.enabled = True
        self.rate = rate
        self.volume = volume
        self.speech_queue = Queue()
        self.engine = None
        self._init_engine()
        
        # Start worker thread
        self.worker_thread = threading.Thread(target=self._process_queue, daemon=True)
        self.worker_thread.start()
    
    def _init_engine(self):
        """Initialize pyttsx3 engine"""
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', self.rate)
            self.engine.setProperty('volume', self.volume)
        except Exception as e:
            print(f"TTS Engine initialization failed: {e}")
            self.enabled = False
    
    def _process_queue(self):
        """Process speech queue in background thread"""
        while True:
            text = self.speech_queue.get()
            if text is None:  # Shutdown signal
                break
            
            if self.enabled and self.engine:
                try:
                    self.engine.say(text)
                    self.engine.runAndWait()
                except Exception as e:
                    print(f"TTS Error: {e}")
            
            self.speech_queue.task_done()
    
    def speak(self, text, force=False):
        """
        Queue text for speech (non-blocking)
        
        Args:
            text: Text to speak
            force: If True, clear queue and speak immediately
        """
        if not self.enabled:
            return
        
        # Clear queue if force
        if force:
            while not self.speech_queue.empty():
                try:
                    self.speech_queue.get_nowait()
                except:
                    break
        
        # Add to queue
        self.speech_queue.put(text)
    
    def speak_feedback(self, feedback_type):
        """
        Speak feedback based on type
        
        Args:
            feedback_type: Type of feedback (good, too_deep, not_deep_enough, etc.)
        """
        feedback_messages = {
            "good": "Good form",
            "too_deep": "Too deep",
            "not_deep_enough": "Not deep enough",
            "incomplete": "Incomplete rep",
            "rep_complete": "Rep complete",
            "set_complete": "Set complete",
            "workout_complete": "Workout complete"
        }
        
        message = feedback_messages.get(feedback_type, "")
        if message:
            self.speak(message)
    
    def speak_count(self, current, total):
        """
        Speak rep count
        
        Args:
            current: Current rep number
            total: Total target reps
        """
        self.speak(f"{current} of {total}")
    
    def toggle(self):
        """Toggle TTS on/off"""
        self.enabled = not self.enabled
        return self.enabled
    
    def set_enabled(self, enabled):
        """Enable or disable TTS"""
        self.enabled = enabled
    
    def is_enabled(self):
        """Check if TTS is enabled"""
        return self.enabled
    
    def shutdown(self):
        """Shutdown TTS engine gracefully"""
        self.speech_queue.put(None)  # Signal shutdown
        self.worker_thread.join(timeout=2)
        if self.engine:
            try:
                self.engine.stop()
            except:
                pass

# Global TTS instance
_tts_instance = None

def get_tts():
    """Get or create global TTS instance"""
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = TTSHelper()
    return _tts_instance

def speak(text):
    """Quick speak function"""
    tts = get_tts()
    tts.speak(text)

def speak_feedback(feedback_type):
    """Quick feedback speak function"""
    tts = get_tts()
    tts.speak_feedback(feedback_type)
