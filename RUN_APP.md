# 🚀 How to Run the App

## ✅ ĐANG CHẠY! 

App đã được start tại: **http://localhost:8501**

Mở browser và truy cập link trên để sử dụng app!

---

## 📱 Web App (Streamlit) - RECOMMENDED

**Chạy lần đầu:**
```bash
source .venv/bin/activate
streamlit run streamlit_app.py
```

**App sẽ tự động mở trong browser** tại http://localhost:8501

### Features:
- ✅ **Không cần tkinter** - Chạy trên web browser
- ✅ **Modern UI** - Clean, responsive design
- ✅ **Real-time updates** - Stats update live
- ✅ **Webcam & Upload** - Hỗ trợ cả 2 nguồn
- ✅ **Session tracking** - Lưu workout sessions
- ✅ **Easy to use** - Giao diện trực quan

---

## 🖥️ Desktop App (CustomTkinter) - Alternative

**Chỉ dùng nếu Python có tkinter support:**

```bash
source .venv/bin/activate
python app.py
```

**Lưu ý:** Nếu gặp lỗi `_tkinter` thì dùng **Streamlit app** (ở trên)

---

## 🎯 Usage Flow

### 1️⃣ Setup Screen
- Chọn exercise (Squat/Push-up/Hard Push-up)
- Set reps và sets
- Chọn Webcam hoặc Upload video

### 2️⃣ Workout Screen  
- Real-time video với pose detection
- Rep counter & form feedback
- Progress tracking

### 3️⃣ Results Screen
- Statistics summary
- Save session
- Start new workout

---

## 🔧 Troubleshooting

### App không mở?
```bash
# Check if running
lsof -i :8501

# Kill existing process
pkill -f streamlit

# Restart
streamlit run streamlit_app.py
```

### Port đã được dùng?
```bash
# Chạy trên port khác
streamlit run streamlit_app.py --server.port 8502
```

### Camera không hoạt động?
- Kiểm tra quyền camera trong System Preferences
- Thử đóng các app khác dùng camera
- Reload trang web

### Model not found?
```bash
# Train models trước
python train.py
```

---

## 📊 Keyboard Shortcuts (trong Streamlit)

- **Ctrl/Cmd + R** - Reload app
- **M** - Collapse/expand menu
- **?** - Show keyboard shortcuts

---

## 🆘 Need Help?

1. Check console output for errors
2. Verify models exist in `data/models/`
3. Check `QUICK_START.md` for detailed guide
4. Restart app nếu gặp lỗi

---

## 💡 Pro Tips

**Tối ưu performance:**
- Đóng các tabs browser khác
- Dùng webcam resolution vừa phải
- Đảm bảo ánh sáng tốt

**Best camera position:**
- Side angle cho squat
- Side angle cho push-up  
- Full body visible
- Clean background

---

## 🎉 You're All Set!

App đang chạy tại: http://localhost:8501

Happy training! 💪
