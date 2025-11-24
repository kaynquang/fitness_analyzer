import math

def tinhgoc(a, b, c):
    """Calculate angle between 3 points (a, b, c) where b is the vertex"""
    a, b, c = map(lambda x: (x[0], x[1]), [a, b, c])
    ba = (a[0] - b[0], a[1] - b[1])
    bc = (c[0] - b[0], c[1] - b[1])
    cosine_angle = (ba[0]*bc[0] + ba[1]*bc[1]) / (
        math.sqrt(ba[0]**2 + ba[1]**2) * math.sqrt(bc[0]**2 + bc[1]**2)
    )
    angle = math.degrees(math.acos(cosine_angle))
    return round(angle, 2)

def danhgia_squat(landmarks):
    """Legacy function for squat evaluation (simple version)"""
    hip = landmarks[23]
    knee = landmarks[25]
    ankle = landmarks[27]
    angle = tinhgoc(hip, knee, ankle)
    if angle > 160:
        return "Stand straight"
    elif 120 < angle <= 160:
        return "Lower down "
    elif 80 <= angle <= 120:
        return "Good squat"
    elif angle < 80:
        return "Too low"
    else:
        return "Unknown posture"

def danhgia_exercise(angle, config):
    """
    Generic exercise evaluation based on config thresholds
    Args:
        angle: current angle in degrees
        config: exercise config dict with 'thresholds' key
    Returns:
        feedback string
    """
    thresholds = config['thresholds']
    
    if angle > thresholds['stand']:
        return "Stand/Ready"
    elif thresholds['bottom'] < angle <= thresholds['stand']:
        return "Lower down"
    elif thresholds['good_min'] <= angle <= thresholds['good_max']:
        return f"Good {config['name']}!"
    elif angle < thresholds['good_min']:
        return "Too low/deep"
    else:
        return "Check form"