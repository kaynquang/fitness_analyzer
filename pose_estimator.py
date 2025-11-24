import cv2
import mediapipe as mp

class PoseEstimator:
    def __init__(self, detect_con=0.6, track_con=0.6):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=detect_con,
            min_tracking_confidence=track_con
        )
        self.mp_draw = mp.solutions.drawing_utils

    def process_frame(self, frame, draw=True):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        res = self.pose.process(rgb)
        if draw and res.pose_landmarks:
            self.mp_draw.draw_landmarks(
                frame, res.pose_landmarks, self.mp_pose.POSE_CONNECTIONS
            )
        return res
