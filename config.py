"""
Configuration for different exercise types
Each exercise has:
- landmarks: which body points to use for angle calculation
- thresholds: angle values for different states
- data_folder: subfolder in data/correct/
- model_path: where to save the reference model
"""

EXERCISE_CONFIGS = {
    "squat": {
        "name": "Squat",
        "landmarks": {
            "left": {
                "hip": 23,
                "knee": 25,
                "ankle": 27
            },
            "right": {
                "hip": 24,
                "knee": 26,
                "ankle": 28
            }
        },
        "thresholds": {
            "stand": 150,      # angle > 150 = standing
            "bottom": 110,     # angle < 110 = bottom position
            "good_min": 80,    # good squat range
            "good_max": 120
        },
        "data_folder": "Squat",
        "model_path": "data/models/squat_model.npy",
        "description": "Measures hip-knee-ankle angle"
    },
    
    "pushup": {
        "name": "Push-up",
        "landmarks": {
            "left": {
                "shoulder": 11,
                "elbow": 13,
                "wrist": 15
            },
            "right": {
                "shoulder": 12,
                "elbow": 14,
                "wrist": 16
            }
        },
        "thresholds": {
            "stand": 160,      # arm extended
            "bottom": 90,      # arm bent at bottom
            "good_min": 70,    # good pushup range
            "good_max": 100
        },
        "data_folder": "pushup",
        "model_path": "data/models/pushup_model.npy",
        "description": "Measures shoulder-elbow-wrist angle"
    },
    
    "hard-pushup": {
        "name": "Hard Push-up",
        "landmarks": {
            "left": {
                "shoulder": 11,
                "elbow": 13,
                "wrist": 15
            },
            "right": {
                "shoulder": 12,
                "elbow": 14,
                "wrist": 16
            }
        },
        "thresholds": {
            "stand": 160,
            "bottom": 80,      # deeper than regular pushup
            "good_min": 60,
            "good_max": 90
        },
        "data_folder": "hard-pushup",
        "model_path": "data/models/hard_pushup_model.npy",
        "description": "Measures shoulder-elbow-wrist angle (stricter)"
    }
}

def get_exercise_config(exercise_type):
    """Get configuration for a specific exercise type"""
    if exercise_type not in EXERCISE_CONFIGS:
        raise ValueError(f"Unknown exercise type: {exercise_type}. Available: {list(EXERCISE_CONFIGS.keys())}")
    return EXERCISE_CONFIGS[exercise_type]

def list_exercises():
    """List all available exercise types"""
    return list(EXERCISE_CONFIGS.keys())
