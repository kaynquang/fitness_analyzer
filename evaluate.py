import cv2
import mediapipe as mp
import numpy as np
from pose_estimator import PoseEstimator
from utils import tinhgoc
from config import get_exercise_config
import sys

def main():
    # Select exercise type
    if len(sys.argv) > 1:
        exercise_type = sys.argv[1]
    else:
        print("Usage: python evaluate.py <exercise_type> [video_path]")
        print("Available exercises: squat, pushup, hard-pushup")
        exercise_type = "squat"  # Default
        print(f"Using default: {exercise_type}\n")
    
    # Get config for this exercise
    try:
        config = get_exercise_config(exercise_type)
    except ValueError as e:
        print(f"Error: {e}")
        return
    
    # Load reference model
    model_path = config['model_path']
    try:
        ref_data = np.load(model_path, allow_pickle=True).item()
        ref_mean = ref_data["mean"]
        ref_std = ref_data["std"]
        print(f"✅ Loaded model: {model_path}")
        print(f"   Exercise: {config['name']}")
        print(f"   Reference bottom: {ref_mean:.2f}° ± {ref_std:.2f}°\n")
    except FileNotFoundError:
        print(f"❌ Model not found: {model_path}")
        print("Run 'python train.py' first to create models.")
        return
    
    # Get video path
    if len(sys.argv) > 2:
        video_path = sys.argv[2]
    else:
        video_path = '/Users/kaynnguyen/Desktop/fitness_analyzer/data/test/squats1.mp4'
        print(f"Using default video: {video_path}\n")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Cannot open video: {video_path}")
        return
    
    pose = PoseEstimator()
    
    # Get landmarks from config
    landmarks_cfg = config['landmarks']
    left = landmarks_cfg['left']
    right = landmarks_cfg['right']
    thresholds = config['thresholds']

    reps = 0
    stage = None
    feedback = "Be Ready"
    form_display_timer = 0
    bottom_angle = None  

    # Use thresholds from config
    stand_threshold = thresholds['stand']
    bottom_threshold = thresholds['bottom']
    
    # Get landmark indices
    left_keys = list(left.keys())
    right_keys = list(right.keys())

    while True:
        success, frame = cap.read()
        if not success:
            break

        res = pose.process_frame(frame)
        if res.pose_landmarks:
            landmarks = res.pose_landmarks.landmark
            h, w, _ = frame.shape

            # Calculate angles using landmarks from config
            l_angle = tinhgoc(
                (landmarks[left[left_keys[0]]].x * w, landmarks[left[left_keys[0]]].y * h),
                (landmarks[left[left_keys[1]]].x * w, landmarks[left[left_keys[1]]].y * h),
                (landmarks[left[left_keys[2]]].x * w, landmarks[left[left_keys[2]]].y * h)
            )
            r_angle = tinhgoc(
                (landmarks[right[right_keys[0]]].x * w, landmarks[right[right_keys[0]]].y * h),
                (landmarks[right[right_keys[1]]].x * w, landmarks[right[right_keys[1]]].y * h),
                (landmarks[right[right_keys[2]]].x * w, landmarks[right[right_keys[2]]].y * h)
            )

            avg_angle = (l_angle + r_angle) / 2

            

            
            if avg_angle > stand_threshold:
                if stage == "down":
                    
                    reps += 1
                    stage = "up"

                    
                    if bottom_angle is not None:
                        if abs(bottom_angle - ref_mean) <= ref_std:
                            feedback = "GOOD FORM"
                        elif bottom_angle < ref_mean - ref_std:
                            feedback = "TOO DEEP"
                        else:
                            feedback = "NOT DEEP ENOUGH"
                        form_display_timer = 25 

                    bottom_angle = None

            elif avg_angle < bottom_threshold:
                if stage != "down":
                    stage = "down"
                    bottom_angle = avg_angle 
                    feedback = "Hold..."
                    form_display_timer = 10

           
            if form_display_timer > 0:
                form_display_timer -= 1
            else:
                if stage == "up":
                    feedback = "Go Down"
                elif stage == "down":
                    feedback = "Go Up"
                else:
                    feedback = "Be Ready"

       
            cv2.putText(frame, f"Angle: {int(avg_angle)}", (30, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            cv2.putText(frame, f"Reps: {reps}", (30, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            cv2.putText(frame, feedback, (30, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        cv2.imshow(f"{config['name']} Counter & Form Checker", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
