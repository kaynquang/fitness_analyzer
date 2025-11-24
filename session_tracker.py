"""
Workout Session Tracker
Tracks workout sessions with detailed statistics
"""
import time
import json
import os
from datetime import datetime
from collections import defaultdict


class SessionTracker:
    def __init__(self, exercise_type, target_reps, target_sets):
        self.exercise_type = exercise_type
        self.target_reps = target_reps
        self.target_sets = target_sets
        self.start_time = time.time()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Current set/rep tracking
        self.current_set = 1
        self.current_reps = 0
        
        # Stats
        self.total_reps = 0
        self.good_reps = 0
        self.bad_reps = 0
        self.form_feedback_counts = defaultdict(int)
        
        # Tempo tracking
        self.rep_times = []
        self.current_rep_start = None
        self.last_rep_time = None
        
        # Set history
        self.sets_history = []  # [{reps, good_reps, avg_time, feedback}]
        self.current_set_data = {
            'reps': 0,
            'good_reps': 0,
            'times': [],
            'feedback': []
        }
        
    def start_rep(self):
        """Called when starting a new rep (going down)"""
        self.current_rep_start = time.time()
        
    def complete_rep(self, form_feedback):
        """Called when completing a rep"""
        if self.current_rep_start:
            rep_time = time.time() - self.current_rep_start
            self.rep_times.append(rep_time)
            self.current_set_data['times'].append(rep_time)
            self.last_rep_time = rep_time
            
        self.current_reps += 1
        self.total_reps += 1
        self.current_set_data['reps'] += 1
        self.current_set_data['feedback'].append(form_feedback)
        self.form_feedback_counts[form_feedback] += 1
        
        if form_feedback == "GOOD FORM":
            self.good_reps += 1
            self.current_set_data['good_reps'] += 1
        else:
            self.bad_reps += 1
            
        # Check if set is complete
        if self.current_reps >= self.target_reps:
            self.complete_set()
            
    def complete_set(self):
        """Mark current set as complete and move to next"""
        # Save set data
        avg_time = sum(self.current_set_data['times']) / len(self.current_set_data['times']) if self.current_set_data['times'] else 0
        self.sets_history.append({
            'set_number': self.current_set,
            'reps': self.current_set_data['reps'],
            'good_reps': self.current_set_data['good_reps'],
            'avg_time': avg_time,
            'feedback_summary': dict(defaultdict(int, 
                [(f, self.current_set_data['feedback'].count(f)) 
                 for f in set(self.current_set_data['feedback'])]))
        })
        
        # Reset for next set
        self.current_set += 1
        self.current_reps = 0
        self.current_set_data = {
            'reps': 0,
            'good_reps': 0,
            'times': [],
            'feedback': []
        }
        
    def get_stats(self):
        """Get current session statistics"""
        elapsed = time.time() - self.start_time
        avg_rep_time = sum(self.rep_times) / len(self.rep_times) if self.rep_times else 0
        
        return {
            'session_id': self.session_id,
            'exercise_type': self.exercise_type,
            'current_set': self.current_set,
            'total_sets': self.target_sets,
            'current_reps': self.current_reps,
            'target_reps': self.target_reps,
            'total_reps': self.total_reps,
            'good_reps': self.good_reps,
            'bad_reps': self.bad_reps,
            'accuracy': (self.good_reps / self.total_reps * 100) if self.total_reps > 0 else 0,
            'elapsed_time': elapsed,
            'avg_rep_time': avg_rep_time,
            'last_rep_time': self.last_rep_time,
            'form_feedback_counts': dict(self.form_feedback_counts),
            'sets_completed': len(self.sets_history),
            'sets_history': self.sets_history,
            'is_complete': self.current_set > self.target_sets
        }
        
    def save_session(self, filepath="data/sessions"):
        """Save session to JSON file"""
        os.makedirs(filepath, exist_ok=True)
        filename = f"{filepath}/session_{self.session_id}_{self.exercise_type}.json"
        
        stats = self.get_stats()
        stats['end_time'] = datetime.now().isoformat()
        
        with open(filename, 'w') as f:
            json.dump(stats, f, indent=2)
            
        return filename
        
    def is_set_complete(self):
        """Check if current set is complete"""
        return self.current_reps >= self.target_reps
        
    def is_workout_complete(self):
        """Check if entire workout is complete"""
        return self.current_set > self.target_sets
        
    def get_progress_text(self):
        """Get progress display text"""
        return f"Set {min(self.current_set, self.target_sets)}/{self.target_sets} | Rep {self.current_reps}/{self.target_reps}"
