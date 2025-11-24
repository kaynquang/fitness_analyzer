import cv2
from pose_estimator import PoseEstimator
from utils import tinhgoc, danhgia_squat

def main():
    cap = cv2.VideoCapture('/Users/kaynnguyen/Desktop/fitness_analyzer/data/test/squats1.mp4')
    # cap = cv2.VideoCapture(0)  # 0 = default camera, change to 1 if needed
    pose = PoseEstimator()

    while True:
        success, frame = cap.read()
        if not success:
            break
        res = pose.process_frame(frame)
        if res.pose_landmarks:
            landmarks = res.pose_landmarks.landmark
            h, w, _ = frame.shape
            points = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]
            feedback = danhgia_squat(points)
            cv2.putText(frame, feedback, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Squat Assessment", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break   
    cap.release()
    cv2.destroyAllWindows()
if __name__ == "__main__":
    main()