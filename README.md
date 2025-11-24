# Fitness Analyzer - Multi-Exercise Form Checker

Hệ thống phân tích tư thế tập luyện với Computer Vision, hỗ trợ nhiều động tác khác nhau.

## 🎯 Tính Năng

- ✅ **Desktop App với GUI đẹp**: Modern UI với CustomTkinter
- ✅ **Multi-exercise support**: Squat, Push-up, Hard Push-up (có thể mở rộng)
- ✅ **Pose detection**: Sử dụng MediaPipe Pose (33 landmarks)
- ✅ **Rep counting**: Đếm số lần tự động với state machine
- ✅ **Form evaluation**: So sánh với reference models
- ✅ **Real-time feedback**: Phản hồi tức thì về form tập
- ✅ **Session tracking**: Lưu lại workout sessions với statistics
- ✅ **Webcam & Video support**: Chọn camera hoặc upload video

## 📁 Cấu Trúc Project

```
fitness_analyzer/
├── app.py                 # 🆕 Desktop App (GUI chính)
├── config.py              # Configs cho từng động tác
├── session_tracker.py     # 🆕 Session & statistics tracking
├── video_processor.py     # 🆕 Video processing logic
├── extract.py             # Trích xuất landmarks từ video
├── train.py               # Tạo reference models
├── evaluate.py            # Đánh giá real-time (CLI)
├── main.py                # Demo đơn giản
├── pose_estimator.py      # MediaPipe wrapper
├── utils.py               # Helper functions
├── requirements.txt       # Dependencies
├── README.md              # Documentation chính
├── QUICK_START.md         # 🆕 Hướng dẫn sử dụng app
│
├── data/
│   ├── correct/           # Videos chuẩn (để training)
│   │   ├── Squat/
│   │   ├── pushup/
│   │   └── hard-pushup/
│   ├── extracted/         # CSV landmarks
│   ├── models/            # Reference models (.npy)
│   ├── sessions/          # 🆕 Saved workout sessions
│   └── test/              # Videos test
```

## 🚀 Quick Start

### Chạy Web App (Streamlit) - Khuyên dùng! ✨

```bash
# 1. Activate environment
source .venv/bin/activate

# 2. Chạy app
streamlit run streamlit_app.py
```

App sẽ tự động mở tại: **http://localhost:8501**

**✅ Đã chạy thành công!** - Xem [RUN_APP.md](RUN_APP.md) để biết thêm chi tiết

---

### Alternative: Desktop App (CustomTkinter)

```bash
python app.py  # Cần Python có tkinter support
```

**Xem hướng dẫn chi tiết:** [QUICK_START.md](QUICK_START.md)

---

## 🛠️ Advanced Setup

### 1. Cài đặt dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
```

### 2. Chuẩn bị data

Đặt videos chuẩn vào các thư mục:
- `data/correct/Squat/` - Videos squat đúng form
- `data/correct/pushup/` - Videos push-up thường
- `data/correct/hard-pushup/` - Videos push-up khó

## 📊 Training Pipeline (Chỉ cần 1 lần)

### Bước 1: Extract Landmarks

```bash
python extract.py
```

- Quét tất cả videos trong `data/correct/`
- Trích xuất 33 landmarks mỗi frame
- Lưu vào `data/extracted/*.csv`

### Bước 2: Train Models

```bash
python train.py
```

- Tạo reference model cho từng động tác
- Phân tích góc bottom positions
- Lưu models vào `data/models/`:
  - `squat_model.npy`
  - `pushup_model.npy`
  - `hard_pushup_model.npy`

### Bước 3: Evaluate

```bash
# Squat
python evaluate.py squat [video_path]

# Push-up
python evaluate.py pushup [video_path]

# Hard push-up
python evaluate.py hard-pushup [video_path]
```

Ví dụ:
```bash
python evaluate.py squat data/test/squats1.mp4
```

## ⚙️ Config System

Mỗi động tác có config riêng trong `config.py`:

```python
EXERCISE_CONFIGS = {
    "squat": {
        "landmarks": {
            "left": {"hip": 23, "knee": 25, "ankle": 27},
            "right": {"hip": 24, "knee": 26, "ankle": 28}
        },
        "thresholds": {
            "stand": 150,
            "bottom": 110,
            "good_min": 80,
            "good_max": 120
        },
        "data_folder": "Squat",
        "model_path": "data/models/squat_model.npy"
    },
    # ... pushup, hard-pushup
}
```

## 🔧 Thêm Động Tác Mới

1. **Thêm videos** vào `data/correct/<exercise_name>/`

2. **Thêm config** trong `config.py`:
```python
"<exercise_name>": {
    "landmarks": {...},  # Landmarks để tính góc
    "thresholds": {...}, # Ngưỡng đánh giá
    "data_folder": "<folder_name>",
    "model_path": "data/models/<exercise>_model.npy"
}
```

3. **Update logic** trong `train.py` (phần filter CSV files)

4. **Chạy lại pipeline**: extract → train → evaluate

## 📈 Models Hiện Tại

| Exercise | Mean Angle | Std Dev | Samples |
|----------|------------|---------|---------|
| Squat | 84.83° | 20.37° | 242 |
| Push-up | 76.71° | 15.14° | 216 |
| Hard Push-up | 80.94° | 27.89° | 168 |

## 🎮 Controls

- **Q**: Quit
- **SPACE**: Restart (trong squat_app.py)

## 📝 Notes

- **Camera**: Uncomment `cv2.VideoCapture(0)` trong `main.py` để dùng webcam
- **Thresholds**: Điều chỉnh trong `config.py` nếu feedback không chính xác
- **Models**: Chạy lại `train.py` mỗi khi thêm videos mới

## 🐛 Troubleshooting

**Lỗi "Model not found"**
```bash
python train.py
```

**Lỗi "No CSV files found"**
```bash
python extract.py
```

**Video không mở được**
- Check đường dẫn file
- Đảm bảo format video hợp lệ (.mp4)

## 📚 Dependencies

- opencv-python - Video processing
- mediapipe - Pose detection
- numpy - Numerical operations
- pandas - Data analysis
- customtkinter - Modern GUI
- pillow - Image processing
