# 🚀 Quick Start Guide - Desktop App

## Launch the App

```bash
# Activate virtual environment
source .venv/bin/activate

# Run the app
python app.py
```

## How to Use

### 1️⃣ Setup Screen

**Choose Exercise:**
- ✅ Squat - Measures hip-knee-ankle angle
- ✅ Push-up - Measures shoulder-elbow-wrist angle  
- ✅ Hard Push-up - Stricter push-up requirements

**Set Workout Parameters:**
- **Reps per Set**: How many reps in each set (e.g., 10)
- **Number of Sets**: How many sets total (e.g., 3)

**Choose Video Source:**
- 📷 **Use Webcam** - Real-time analysis with your camera
- 📁 **Upload Video** - Analyze a pre-recorded video file

### 2️⃣ Workout Screen

**What You'll See:**
- **Live video feed** with pose detection
- **Real-time angle** measurement
- **Rep counter** with set progress
- **Form quality** percentage (good vs bad reps)
- **Feedback banner** after each rep:
  - ✅ GOOD FORM
  - ⚠️ TOO DEEP
  - ⚠️ NOT DEEP ENOUGH

**Controls:**
- **⏸️ Take Rest** - Pause between sets
- **⏹️ Stop Workout** - End session early

**Auto-progression:**
- Completes set → Shows rest message → Starts next set
- Completes all sets → Shows results automatically

### 3️⃣ Results Screen

**Statistics Shown:**
- Total reps completed
- Good form percentage
- Sets completed
- Average time per rep
- Total workout duration

**Actions:**
- **💾 Save Session** - Save workout data to JSON file
- **🔄 New Workout** - Start a new session

## 📊 Session Files

Sessions are saved to: `data/sessions/session_YYYYMMDD_HHMMSS_<exercise>.json`

Contains:
- Full workout statistics
- Set-by-set breakdown
- Form feedback for each rep
- Timestamps and duration

## 💡 Tips

### For Best Results:

**Camera Setup:**
- Position camera to see your full body
- Good lighting
- Clear background
- Side angle works best for most exercises

**Squat:**
- Stand sideways to camera
- Keep feet shoulder-width apart
- Camera should see hip, knee, and ankle clearly

**Push-up:**
- Side view to camera
- Camera sees shoulder, elbow, and wrist

### Form Feedback:

- **✅ GOOD FORM**: Angle within reference range - Keep it up!
- **⚠️ TOO DEEP**: Going deeper than reference - Risk of injury
- **⚠️ NOT DEEP ENOUGH**: Not reaching proper depth - Won't count as good rep

### Accuracy Target:

- **80%+** = Excellent form consistency
- **60-80%** = Good, room for improvement  
- **<60%** = Focus on form over speed

## 🔧 Troubleshooting

### "Model Not Found" Error
```bash
python train.py
```
This creates reference models from your training videos.

### Camera Not Working
- Check camera permissions
- Try different camera index (edit `cv2.VideoCapture(0)` to `(1)` in code)
- Close other apps using camera

### App Freezes
- Make sure video file is valid format (.mp4, .avi, .mov)
- Check if models exist in `data/models/`

### Pose Not Detected
- Improve lighting
- Move closer/farther from camera
- Wear contrasting colors
- Ensure full body is visible

## 📱 Keyboard Shortcuts

- **Q** - Quit video window (if using old evaluate.py)
- **ESC** - Close app windows

## 🎯 Example Workout Flow

```
1. Open app → python app.py
2. Choose "Squat", 10 reps, 3 sets
3. Click "Use Webcam"
4. Position yourself sideways to camera
5. Wait for "Ready to start!"
6. Do 10 squats (watch form feedback)
7. Rest between sets (automatic)
8. Complete 3 sets
9. View results → Save session
10. Start new workout or quit
```

## 📈 Progressive Training

Track your improvement:
- Check saved sessions in `data/sessions/`
- Compare form accuracy over time
- Reduce average rep time as you get stronger
- Maintain 80%+ form quality as you increase reps

## 🆘 Need Help?

Check the main README.md for:
- Full project documentation
- Config system details
- Adding new exercises
- Training new models
