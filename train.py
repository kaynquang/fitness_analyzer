import os
import numpy as np
import pandas as pd
from utils import tinhgoc
from config import EXERCISE_CONFIGS, list_exercises
import glob


EXTRACTED_DIR = "data/extracted"
MODELS_DIR = "data/models"

# Create models directory
os.makedirs(MODELS_DIR, exist_ok=True)


def train_exercise_model(exercise_type, config):
    """Train reference model for a specific exercise type"""
    print(f"\n{'='*60}")
    print(f"Training model for: {config['name']}")
    print(f"Description: {config['description']}")
    print(f"{'='*60}")
    
    # Get landmarks config
    landmarks = config['landmarks']
    left = landmarks['left']
    right = landmarks['right']
    
    # Find all CSV files matching this exercise
    pattern = None
    if exercise_type == "squat":
        pattern = "squat*.csv"
    elif exercise_type == "pushup":
        pattern = "push-up_[1-6].csv"  # Regular pushup
    elif exercise_type == "hard-pushup":
        pattern = "push-up_[7-9].csv|push-up_10.csv"  # Hard pushup
    
    csv_files = []
    for fname in os.listdir(EXTRACTED_DIR):
        if not fname.endswith(".csv"):
            continue
        if exercise_type == "squat" and fname.startswith("squat"):
            csv_files.append(fname)
        elif exercise_type == "pushup" and fname.startswith("push-up_") and int(fname.split("_")[1].split(".")[0]) <= 6:
            csv_files.append(fname)
        elif exercise_type == "hard-pushup" and fname.startswith("push-up_") and int(fname.split("_")[1].split(".")[0]) >= 7:
            csv_files.append(fname)
    
    if not csv_files:
        print(f"Warning: No CSV files found for {exercise_type}")
        return None
    
    print(f"Found {len(csv_files)} files: {csv_files}")
    
    bottom_angles = []
    
    for fname in csv_files:
        path = os.path.join(EXTRACTED_DIR, fname)
        df = pd.read_csv(path)
        print(f"  Processing {fname} ({len(df)} frames)...")
        
        frame_angles = []
        for i in range(len(df)):
            p = df.iloc[i]
            
            # Calculate angles using landmarks from config
            left_keys = list(left.keys())
            right_keys = list(right.keys())
            
            left_angle = tinhgoc(
                (p[f"x_{left[left_keys[0]]}"], p[f"y_{left[left_keys[0]]}"]),
                (p[f"x_{left[left_keys[1]]}"], p[f"y_{left[left_keys[1]]}"]),
                (p[f"x_{left[left_keys[2]]}"], p[f"y_{left[left_keys[2]]}"])
            )
            right_angle = tinhgoc(
                (p[f"x_{right[right_keys[0]]}"], p[f"y_{right[right_keys[0]]}"]),
                (p[f"x_{right[right_keys[1]]}"], p[f"y_{right[right_keys[1]]}"]),
                (p[f"x_{right[right_keys[2]]}"], p[f"y_{right[right_keys[2]]}"])
            )
            avg_angle = (left_angle + right_angle) / 2
            frame_angles.append(avg_angle)
        
        # Find bottom angles (lowest 20% of angles)
        arr = np.array(frame_angles)
        mean_angle = np.mean(arr)
        threshold = mean_angle * 0.8
        bottoms = arr[arr < threshold]
        
        if len(bottoms) > 0:
            bottom_angles.extend(bottoms)
            print(f"    Found {len(bottoms)} bottom positions")
    
    if len(bottom_angles) == 0:
        print(f"Error: No bottom angles found for {exercise_type}")
        return None
    
    # Calculate statistics
    mean_bottom = np.mean(bottom_angles)
    std_bottom = np.std(bottom_angles)
    min_bottom = np.min(bottom_angles)
    max_bottom = np.max(bottom_angles)
    
    # Save model
    model_data = {
        "mean": mean_bottom,
        "std": std_bottom,
        "min": min_bottom,
        "max": max_bottom,
        "exercise_type": exercise_type,
        "config": config
    }
    
    output_path = config['model_path']
    np.save(output_path, model_data)
    
    print(f"\nModel saved to: {output_path}")
    print(f"   Mean: {mean_bottom:.2f}°")
    print(f"   Std:  {std_bottom:.2f}°")
    print(f"   Range: [{min_bottom:.2f}°, {max_bottom:.2f}°]")
    print(f"   Samples: {len(bottom_angles)}")
    
    return model_data


def main():
    print("\nTRAINING REFERENCE MODELS FOR ALL EXERCISES")
    print("="*60)
    
    exercises = list_exercises()
    print(f"Available exercises: {exercises}\n")
    
    results = {}
    for exercise_type in exercises:
        config = EXERCISE_CONFIGS[exercise_type]
        result = train_exercise_model(exercise_type, config)
        if result:
            results[exercise_type] = result
    
    print(f"\n{'='*60}")
    print(f"TRAINING COMPLETE!")
    print(f"Successfully trained {len(results)}/{len(exercises)} models")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
