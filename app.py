"""
Fitness Analyzer Desktop App
Clean, modern UI with CustomTkinter
"""
import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import threading
import os
from tkinter import filedialog, messagebox
from config import EXERCISE_CONFIGS, list_exercises
from session_tracker import SessionTracker
from video_processor import VideoProcessor


# Set theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class FitnessApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("💪 Fitness Analyzer")
        self.geometry("1200x800")
        self.resizable(True, True)
        
        # State
        self.current_screen = "setup"  # setup, workout, results
        self.video_source = None  # "webcam" or file path
        self.video_thread = None
        self.is_running = False
        self.session = None
        self.processor = None
        self.cap = None
        
        # UI Components
        self.setup_ui()
        
    def setup_ui(self):
        """Setup all UI components"""
        # Main container
        self.main_container = ctk.CTkFrame(self)
        self.main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Show setup screen
        self.show_setup_screen()
        
    def show_setup_screen(self):
        """Setup screen: choose exercise, reps, sets, video source"""
        self.clear_container()
        
        # Title
        title = ctk.CTkLabel(
            self.main_container,
            text="💪 Fitness Analyzer",
            font=ctk.CTkFont(size=36, weight="bold")
        )
        title.pack(pady=30)
        
        # Setup form frame
        form_frame = ctk.CTkFrame(self.main_container)
        form_frame.pack(pady=20, padx=100, fill="both", expand=True)
        
        # Exercise selection
        ctk.CTkLabel(
            form_frame,
            text="Choose Exercise:",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(30, 10))
        
        self.exercise_var = ctk.StringVar(value="squat")
        exercise_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        exercise_frame.pack(pady=10)
        
        exercises = list_exercises()
        for exercise in exercises:
            config = EXERCISE_CONFIGS[exercise]
            btn = ctk.CTkRadioButton(
                exercise_frame,
                text=f"{config['name']} - {config['description']}",
                variable=self.exercise_var,
                value=exercise,
                font=ctk.CTkFont(size=14)
            )
            btn.pack(pady=5, anchor="w", padx=20)
        
        # Reps & Sets
        input_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        input_frame.pack(pady=20)
        
        # Reps
        reps_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        reps_frame.grid(row=0, column=0, padx=20, pady=10)
        ctk.CTkLabel(
            reps_frame,
            text="Reps per Set:",
            font=ctk.CTkFont(size=16)
        ).pack()
        self.reps_entry = ctk.CTkEntry(
            reps_frame,
            width=100,
            font=ctk.CTkFont(size=24),
            justify="center"
        )
        self.reps_entry.insert(0, "10")
        self.reps_entry.pack(pady=5)
        
        # Sets
        sets_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        sets_frame.grid(row=0, column=1, padx=20, pady=10)
        ctk.CTkLabel(
            sets_frame,
            text="Number of Sets:",
            font=ctk.CTkFont(size=16)
        ).pack()
        self.sets_entry = ctk.CTkEntry(
            sets_frame,
            width=100,
            font=ctk.CTkFont(size=24),
            justify="center"
        )
        self.sets_entry.insert(0, "3")
        self.sets_entry.pack(pady=5)
        
        # Video source
        ctk.CTkLabel(
            form_frame,
            text="Video Source:",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(30, 10))
        
        source_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        source_frame.pack(pady=10)
        
        # Webcam button
        webcam_btn = ctk.CTkButton(
            source_frame,
            text="📷 Use Webcam",
            command=lambda: self.start_workout("webcam"),
            font=ctk.CTkFont(size=16),
            width=200,
            height=50
        )
        webcam_btn.grid(row=0, column=0, padx=20)
        
        # Upload button
        upload_btn = ctk.CTkButton(
            source_frame,
            text="📁 Upload Video",
            command=self.upload_video,
            font=ctk.CTkFont(size=16),
            width=200,
            height=50
        )
        upload_btn.grid(row=0, column=1, padx=20)
        
    def upload_video(self):
        """Handle video file upload"""
        file_path = filedialog.askopenfilename(
            title="Select Video File",
            filetypes=[("Video files", "*.mp4 *.avi *.mov"), ("All files", "*.*")]
        )
        if file_path:
            self.start_workout(file_path)
            
    def start_workout(self, video_source):
        """Start workout session"""
        try:
            # Validate inputs
            reps = int(self.reps_entry.get())
            sets = int(self.sets_entry.get())
            
            if reps <= 0 or sets <= 0:
                messagebox.showerror("Error", "Reps and Sets must be positive numbers!")
                return
                
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for Reps and Sets!")
            return
        
        # Get exercise config
        exercise_type = self.exercise_var.get()
        config = EXERCISE_CONFIGS[exercise_type]
        
        # Check if model exists
        if not os.path.exists(config['model_path']):
            response = messagebox.askyesno(
                "Model Not Found",
                f"Reference model for {config['name']} not found.\n"
                "Do you want to train it now?\n\n"
                "(This requires training videos in data/correct/)"
            )
            if response:
                self.train_model(exercise_type)
            return
        
        # Initialize session and processor
        self.session = SessionTracker(exercise_type, reps, sets)
        self.processor = VideoProcessor(exercise_type, config)
        self.video_source = video_source
        
        # Open video source
        if video_source == "webcam":
            self.cap = cv2.VideoCapture(0)
        else:
            self.cap = cv2.VideoCapture(video_source)
            
        if not self.cap.isOpened():
            messagebox.showerror("Error", "Cannot open video source!")
            return
        
        # Show workout screen
        self.show_workout_screen()
        
        # Start video processing thread
        self.is_running = True
        self.video_thread = threading.Thread(target=self.process_video, daemon=True)
        self.video_thread.start()
        
    def show_workout_screen(self):
        """Workout screen: show video feed and stats"""
        self.clear_container()
        self.current_screen = "workout"
        
        # Top bar with stats
        stats_frame = ctk.CTkFrame(self.main_container, height=100)
        stats_frame.pack(fill="x", padx=10, pady=(10, 5))
        stats_frame.pack_propagate(False)
        
        # Exercise name
        self.exercise_label = ctk.CTkLabel(
            stats_frame,
            text=EXERCISE_CONFIGS[self.session.exercise_type]['name'],
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.exercise_label.pack(side="left", padx=20)
        
        # Progress
        self.progress_label = ctk.CTkLabel(
            stats_frame,
            text="Set 1/3 | Rep 0/10",
            font=ctk.CTkFont(size=20)
        )
        self.progress_label.pack(side="left", padx=20)
        
        # Accuracy
        self.accuracy_label = ctk.CTkLabel(
            stats_frame,
            text="Form: 0%",
            font=ctk.CTkFont(size=20)
        )
        self.accuracy_label.pack(side="right", padx=20)
        
        # Video frame
        self.video_label = ctk.CTkLabel(self.main_container, text="")
        self.video_label.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Control buttons
        control_frame = ctk.CTkFrame(self.main_container, height=80)
        control_frame.pack(fill="x", padx=10, pady=(5, 10))
        control_frame.pack_propagate(False)
        
        # Stop button
        stop_btn = ctk.CTkButton(
            control_frame,
            text="⏹️ Stop Workout",
            command=self.stop_workout,
            font=ctk.CTkFont(size=16),
            width=200,
            height=50,
            fg_color="red",
            hover_color="darkred"
        )
        stop_btn.pack(side="right", padx=20, pady=15)
        
        # Rest timer button (for between sets)
        self.rest_btn = ctk.CTkButton(
            control_frame,
            text="⏸️ Take Rest",
            command=self.toggle_pause,
            font=ctk.CTkFont(size=16),
            width=200,
            height=50
        )
        self.rest_btn.pack(side="right", padx=10, pady=15)
        
    def process_video(self):
        """Process video frames in separate thread"""
        while self.is_running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                if self.video_source != "webcam":
                    # Video ended
                    self.after(0, self.stop_workout)
                break
            
            # Process frame
            result = self.processor.process_frame(frame, self.session)
            
            # Convert to PhotoImage
            frame_rgb = cv2.cvtColor(result['frame'], cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            
            # Resize to fit window
            img = img.resize((1160, 650), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image=img)
            
            # Update UI (must be done in main thread)
            self.after(0, self.update_video_frame, photo)
            self.after(0, self.update_stats)
            
            # Check if workout is complete
            if self.session.is_workout_complete():
                self.after(0, self.show_results_screen)
                break
                
        self.cap.release()
        
    def update_video_frame(self, photo):
        """Update video frame (called from main thread)"""
        self.video_label.configure(image=photo)
        self.video_label.image = photo  # Keep reference
        
    def update_stats(self):
        """Update statistics display"""
        stats = self.session.get_stats()
        
        # Progress
        self.progress_label.configure(
            text=f"Set {min(stats['current_set'], stats['total_sets'])}/{stats['total_sets']} | "
                 f"Rep {stats['current_reps']}/{stats['target_reps']}"
        )
        
        # Accuracy
        self.accuracy_label.configure(
            text=f"Form: {stats['accuracy']:.0f}%",
            text_color="green" if stats['accuracy'] >= 80 else "orange" if stats['accuracy'] >= 60 else "red"
        )
        
    def toggle_pause(self):
        """Toggle pause/resume"""
        # TODO: Implement pause functionality
        pass
        
    def stop_workout(self):
        """Stop workout and show results"""
        self.is_running = False
        if self.video_thread:
            self.video_thread.join(timeout=1)
        if self.cap:
            self.cap.release()
        self.show_results_screen()
        
    def show_results_screen(self):
        """Show workout results"""
        self.clear_container()
        self.current_screen = "results"
        
        if not self.session:
            self.show_setup_screen()
            return
        
        stats = self.session.get_stats()
        
        # Title
        title = ctk.CTkLabel(
            self.main_container,
            text="🎉 Workout Complete!",
            font=ctk.CTkFont(size=36, weight="bold")
        )
        title.pack(pady=30)
        
        # Stats frame
        stats_frame = ctk.CTkFrame(self.main_container)
        stats_frame.pack(pady=20, padx=100, fill="both", expand=True)
        
        # Exercise name
        ctk.CTkLabel(
            stats_frame,
            text=EXERCISE_CONFIGS[stats['exercise_type']]['name'],
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(pady=20)
        
        # Summary grid
        summary_frame = ctk.CTkFrame(stats_frame, fg_color="transparent")
        summary_frame.pack(pady=20)
        
        summary_data = [
            ("Total Reps:", str(stats['total_reps'])),
            ("Good Form:", f"{stats['good_reps']} ({stats['accuracy']:.1f}%)"),
            ("Sets Completed:", f"{stats['sets_completed']}/{stats['total_sets']}"),
            ("Avg Time/Rep:", f"{stats['avg_rep_time']:.1f}s"),
            ("Total Time:", f"{int(stats['elapsed_time'] // 60)}m {int(stats['elapsed_time'] % 60)}s")
        ]
        
        for i, (label, value) in enumerate(summary_data):
            row_frame = ctk.CTkFrame(summary_frame, fg_color="transparent")
            row_frame.grid(row=i, column=0, pady=10, sticky="ew")
            
            ctk.CTkLabel(
                row_frame,
                text=label,
                font=ctk.CTkFont(size=18),
                width=200,
                anchor="w"
            ).pack(side="left", padx=10)
            
            ctk.CTkLabel(
                row_frame,
                text=value,
                font=ctk.CTkFont(size=18, weight="bold"),
                width=150
            ).pack(side="left", padx=10)
        
        # Buttons
        btn_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        btn_frame.pack(pady=30)
        
        # Save session button
        save_btn = ctk.CTkButton(
            btn_frame,
            text="💾 Save Session",
            command=self.save_session,
            font=ctk.CTkFont(size=16),
            width=200,
            height=50
        )
        save_btn.grid(row=0, column=0, padx=10)
        
        # New workout button
        new_btn = ctk.CTkButton(
            btn_frame,
            text="🔄 New Workout",
            command=self.show_setup_screen,
            font=ctk.CTkFont(size=16),
            width=200,
            height=50
        )
        new_btn.grid(row=0, column=1, padx=10)
        
    def save_session(self):
        """Save workout session to file"""
        if self.session:
            filename = self.session.save_session()
            messagebox.showinfo("Saved", f"Session saved to:\n{filename}")
            
    def train_model(self, exercise_type):
        """Train model for exercise (placeholder)"""
        messagebox.showinfo(
            "Training Required",
            f"Please run: python train.py\n"
            f"This will train models for all exercises."
        )
        
    def clear_container(self):
        """Clear main container"""
        for widget in self.main_container.winfo_children():
            widget.destroy()
            
    def on_closing(self):
        """Handle window closing"""
        self.is_running = False
        if self.cap:
            self.cap.release()
        self.destroy()


def main():
    app = FitnessApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


if __name__ == "__main__":
    main()
