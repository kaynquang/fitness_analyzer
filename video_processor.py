"""
Video Processor for real-time exercise analysis
"""
import cv2
import numpy as np
from pose_estimator import PoseEstimator
from utils import tinhgoc
from tts_helper import get_tts


class VideoProcessor:
    def __init__(self, exercise_type, config, enable_tts=True):
        self.exercise_type = exercise_type
        self.config = config
        self.pose = PoseEstimator()
        
        # Get config
        self.landmarks_cfg = config['landmarks']
        self.thresholds = config['thresholds']
        self.left = self.landmarks_cfg['left']
        self.right = self.landmarks_cfg['right']
        
        # State
        self.stage = None
        self.bottom_angle = None
        self.max_angle = None
        self.form_display_timer = 0
        self.last_feedback = ""
        
        # TTS
        self.tts = get_tts() if enable_tts else None
        if self.tts:
            self.tts.set_enabled(enable_tts)
        
    def process_frame(self, frame, session):
        """
        Process a single frame and update session
        Returns: dict with frame, angle, feedback
        """
        result = {
            'frame': frame.copy(),
            'angle': None,
            'feedback': self.last_feedback
        }
        
        # Process pose
        res = self.pose.process_frame(frame)
        
        if res.pose_landmarks:
            landmarks = res.pose_landmarks.landmark
            h, w, _ = frame.shape
            
            # Calculate angles
            left_keys = list(self.left.keys())
            right_keys = list(self.right.keys())
            
            l_angle = tinhgoc(
                (landmarks[self.left[left_keys[0]]].x * w, landmarks[self.left[left_keys[0]]].y * h),
                (landmarks[self.left[left_keys[1]]].x * w, landmarks[self.left[left_keys[1]]].y * h),
                (landmarks[self.left[left_keys[2]]].x * w, landmarks[self.left[left_keys[2]]].y * h)
            )
            r_angle = tinhgoc(
                (landmarks[self.right[right_keys[0]]].x * w, landmarks[self.right[right_keys[0]]].y * h),
                (landmarks[self.right[right_keys[1]]].x * w, landmarks[self.right[right_keys[1]]].y * h),
                (landmarks[self.right[right_keys[2]]].x * w, landmarks[self.right[right_keys[2]]].y * h)
            )
            
            avg_angle = (l_angle + r_angle) / 2
            result['angle'] = avg_angle
            
            # Track max angle
            if self.max_angle is None or avg_angle > self.max_angle:
                self.max_angle = avg_angle
            
            # State machine for rep counting
            stand_threshold = self.thresholds['stand']
            bottom_threshold = self.thresholds['bottom']
            
            # Going UP (completing rep)
            if avg_angle > stand_threshold:
                if self.stage == "down":
                    # Rep completed!
                    form_eval = self._evaluate_form(self.bottom_angle)
                    feedback_text = self._get_feedback_text(form_eval)
                    session.complete_rep(feedback_text)
                    self.last_feedback = feedback_text
                    self.form_display_timer = 30  # Show for 30 frames
                    self.stage = "up"
                    self.bottom_angle = None
                    self.max_angle = None
                    
                    # Voice feedback
                    if self.tts:
                        self.tts.speak_feedback(form_eval)
            
            # Going DOWN
            elif avg_angle < bottom_threshold:
                if self.stage != "down":
                    session.start_rep()
                    self.stage = "down"
                    self.bottom_angle = avg_angle
                    self.last_feedback = "Going down..."
                    self.form_display_timer = 10
                else:
                    # Update bottom angle if going deeper
                    if avg_angle < self.bottom_angle:
                        self.bottom_angle = avg_angle
            
            # Feedback timer
            if self.form_display_timer > 0:
                self.form_display_timer -= 1
                result['feedback'] = self.last_feedback
            else:
                if self.stage == "up":
                    result['feedback'] = "Go Down"
                elif self.stage == "down":
                    result['feedback'] = "Go Up"
                else:
                    result['feedback'] = "Ready to start!"
                self.last_feedback = result['feedback']
            
            # Draw info on frame
            self._draw_info(result['frame'], avg_angle, result['feedback'], session)
        
        return result
    
    def _evaluate_form(self, bottom_angle):
        """Evaluate form quality based on bottom angle"""
        if bottom_angle is None:
            return "incomplete"
        
        try:
            ref_data = np.load(self.config['model_path'], allow_pickle=True).item()
            ref_mean = ref_data['mean']
            ref_std = ref_data['std']
            
            if abs(bottom_angle - ref_mean) <= ref_std:
                return "good"
            elif bottom_angle < ref_mean - ref_std:
                return "too_deep"
            else:
                return "not_deep_enough"
        except:
            return "unknown"
    
    def _get_feedback_text(self, form_eval):
        """Convert form evaluation to display text"""
        feedback_map = {
            "good": "GOOD FORM",
            "too_deep": "TOO DEEP",
            "not_deep_enough": "NOT DEEP ENOUGH",
            "incomplete": "INCOMPLETE REP",
            "unknown": "CHECK FORM"
        }
        return feedback_map.get(form_eval, "CHECK FORM")
    
    def _draw_info(self, frame, angle, feedback, session):
        """Draw information overlay on frame"""
        h, w, _ = frame.shape
        
        # Semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (350, 200), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Exercise name
        cv2.putText(frame, f"{self.config['name']}", (20, 40),
                    cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 2)
        
        # Angle
        if angle:
            color = (0, 255, 0) if self.stage == "down" else (100, 200, 255)
            cv2.putText(frame, f"Angle: {int(angle)}°", (20, 75),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # Reps/Sets
        cv2.putText(frame, f"Reps: {session.current_reps}/{session.target_reps}", (20, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 200, 255), 2)
        cv2.putText(frame, f"Sets: {session.current_set}/{session.target_sets}", (20, 145),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 200, 255), 2)
        
        # Form quality
        good_pct = (session.good_reps / max(session.total_reps, 1)) * 100
        form_color = (0, 255, 0) if good_pct >= 80 else (0, 165, 255) if good_pct >= 60 else (0, 0, 255)
        cv2.putText(frame, f"Form: {good_pct:.0f}%", (20, 180),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, form_color, 2)
        
        # Feedback banner
        if feedback and self.form_display_timer > 0:
            banner_y = h - 80
            
            # Determine color based on feedback
            if "GOOD" in feedback:
                banner_color = (0, 255, 0)
            elif "TOO" in feedback or "NOT" in feedback:
                banner_color = (0, 165, 255)
            else:
                banner_color = (255, 255, 255)
            
            # Draw banner
            cv2.rectangle(frame, (0, banner_y), (w, h - 20), (0, 0, 0), -1)
            
            # Center text
            text_size = cv2.getTextSize(feedback, cv2.FONT_HERSHEY_DUPLEX, 1.2, 3)[0]
            text_x = (w - text_size[0]) // 2
            
            cv2.putText(frame, feedback, (text_x, banner_y + 45),
                        cv2.FONT_HERSHEY_DUPLEX, 1.2, banner_color, 3)
