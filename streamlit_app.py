"""
Fitness Analyzer - Streamlit Web App
Run: streamlit run streamlit_app.py
"""
import streamlit as st
import cv2
import numpy as np
from PIL import Image
import tempfile
import os
from config import EXERCISE_CONFIGS, list_exercises
from session_tracker import SessionTracker
from video_processor import VideoProcessor

# Page config
st.set_page_config(
    page_title="Fitness Analyzer",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-title {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #1E1E1E;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .stProgress > div > div > div > div {
        background: linear-gradient(to right, #00ff00, #ffaa00);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'session' not in st.session_state:
    st.session_state.session = None
if 'processor' not in st.session_state:
    st.session_state.processor = None
if 'workout_active' not in st.session_state:
    st.session_state.workout_active = False

def main():
    st.markdown('<h1 class="main-title">Fitness Analyzer</h1>', unsafe_allow_html=True)
    
    # Sidebar - Configuration
    with st.sidebar:
        st.header("Workout Setup")
        
        # Exercise selection
        st.subheader("Choose Exercise")
        exercises = list_exercises()
        exercise_options = {EXERCISE_CONFIGS[ex]['name']: ex for ex in exercises}
        selected_name = st.selectbox(
            "Exercise Type",
            options=list(exercise_options.keys()),
            help="Select the exercise you want to perform"
        )
        exercise_type = exercise_options[selected_name]
        config = EXERCISE_CONFIGS[exercise_type]
        
        st.info(f"{config['description']}")
        
        # Reps and Sets
        st.subheader("Workout Parameters")
        col1, col2 = st.columns(2)
        with col1:
            reps = st.number_input("Reps/Set", min_value=1, max_value=50, value=10)
        with col2:
            sets = st.number_input("Sets", min_value=1, max_value=10, value=3)
        
        # Check model
        model_exists = os.path.exists(config['model_path'])
        if model_exists:
            st.success("Model ready")
        else:
            st.error("Model not found")
            if st.button("Train Model"):
                st.info("Run: `python train.py`")
        
        st.divider()
        
        # Video source
        st.subheader("Video Source")
        source_type = st.radio(
            "Select source",
            ["Webcam", "Upload Video"],
            help="Choose between live webcam or pre-recorded video"
        )
        
        st.divider()
        
        # TTS Settings
        st.subheader("Voice Feedback")
        enable_tts = st.checkbox("Enable voice feedback", value=True, help="Speak feedback after each rep")
    
    # Main area
    if not st.session_state.workout_active:
        # Setup screen
        st.markdown("### Ready to Start?")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Exercise", config['name'])
        with col2:
            st.metric("Reps × Sets", f"{reps} × {sets}")
        with col3:
            st.metric("Total Reps", reps * sets)
        
        st.divider()
        
        if source_type == "Webcam":
            st.info("Webcam will start when you click 'Start Workout'")
            if st.button("Start Workout with Webcam", type="primary", use_container_width=True):
                if model_exists:
                    start_workout(exercise_type, config, reps, sets, "webcam", enable_tts)
                else:
                    st.error("Please train the model first!")
        
        else:  # Upload Video
            uploaded_file = st.file_uploader(
                "Choose a video file",
                type=['mp4', 'avi', 'mov'],
                help="Upload a video to analyze"
            )
            
            if uploaded_file and st.button("Start Workout with Video", type="primary", use_container_width=True):
                if model_exists:
                    # Save uploaded file temporarily
                    tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                    tfile.write(uploaded_file.read())
                    start_workout(exercise_type, config, reps, sets, tfile.name, enable_tts)
                else:
                    st.error("Please train the model first!")
    
    else:
        # Workout in progress
        show_workout_screen()

def start_workout(exercise_type, config, reps, sets, video_source, enable_tts=True):
    """Initialize workout session"""
    st.session_state.session = SessionTracker(exercise_type, reps, sets)
    st.session_state.processor = VideoProcessor(exercise_type, config, enable_tts=enable_tts)
    st.session_state.video_source = video_source
    st.session_state.workout_active = True
    st.rerun()

def show_workout_screen():
    """Display workout in progress"""
    session = st.session_state.session
    processor = st.session_state.processor
    video_source = st.session_state.video_source
    
    # Top metrics
    col1, col2, col3, col4 = st.columns(4)
    
    # Placeholders for real-time updates
    progress_placeholder = col1.empty()
    reps_placeholder = col2.empty()
    accuracy_placeholder = col3.empty()
    feedback_placeholder = col4.empty()
    
    # Video placeholder
    video_placeholder = st.empty()
    
    # Control buttons
    col1, col2, col3 = st.columns([1, 1, 3])
    with col1:
        if st.button("Stop", type="secondary", use_container_width=True):
            stop_workout()
            return
    
    # Open video
    if video_source == "webcam":
        cap = cv2.VideoCapture(0)
    else:
        cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        st.error("Cannot open video source!")
        stop_workout()
        return
    
    # Process video
    stframe = st.empty()
    
    while cap.isOpened() and st.session_state.workout_active:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Process frame
        result = processor.process_frame(frame, session)
        
        # Update metrics
        stats = session.get_stats()
        
        progress_placeholder.metric(
            "Progress",
            f"{stats['current_set']}/{stats['total_sets']} Sets"
        )
        
        reps_placeholder.metric(
            "Reps",
            f"{stats['current_reps']}/{stats['target_reps']}"
        )
        
        accuracy_color = "normal"
        if stats['accuracy'] >= 80:
            accuracy_color = "normal"
        elif stats['accuracy'] >= 60:
            accuracy_color = "off"
        else:
            accuracy_color = "inverse"
            
        accuracy_placeholder.metric(
            "Form Quality",
            f"{stats['accuracy']:.0f}%",
            delta=None,
            delta_color=accuracy_color
        )
        
        feedback_placeholder.info(result.get('feedback', 'Processing...'))
        
        # Display frame
        frame_rgb = cv2.cvtColor(result['frame'], cv2.COLOR_BGR2RGB)
        stframe.image(frame_rgb, channels="RGB", use_container_width=True)
        
        # Check if complete
        if session.is_workout_complete():
            cap.release()
            st.session_state.workout_active = False
            st.success("Workout Complete!")
            show_results()
            return
    
    cap.release()

def stop_workout():
    """Stop workout and show results"""
    st.session_state.workout_active = False
    if st.session_state.session:
        show_results()
    else:
        st.session_state.session = None
        st.session_state.processor = None
        st.rerun()

def show_results():
    """Display workout results"""
    session = st.session_state.session
    if not session:
        return
    
    stats = session.get_stats()
    
    st.balloons()
    st.markdown("## Workout Complete!")
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Reps", stats['total_reps'])
    with col2:
        st.metric("Good Form", f"{stats['good_reps']} ({stats['accuracy']:.0f}%)")
    with col3:
        st.metric("Sets Done", f"{stats['sets_completed']}/{stats['total_sets']}")
    with col4:
        minutes = int(stats['elapsed_time'] // 60)
        seconds = int(stats['elapsed_time'] % 60)
        st.metric("Duration", f"{minutes}m {seconds}s")
    
    # Detailed stats
    st.divider()
    st.markdown("### Detailed Statistics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Form Breakdown**")
        for feedback, count in stats['form_feedback_counts'].items():
            percentage = (count / max(stats['total_reps'], 1)) * 100
            st.write(f"{feedback}: {count} ({percentage:.1f}%)")
    
    with col2:
        st.markdown("**Timing**")
        st.write(f"Average Rep Time: {stats['avg_rep_time']:.2f}s")
        if stats['last_rep_time']:
            st.write(f"Last Rep Time: {stats['last_rep_time']:.2f}s")
    
    # Sets history
    if stats['sets_history']:
        st.divider()
        st.markdown("### Sets History")
        for set_data in stats['sets_history']:
            with st.expander(f"Set {set_data['set_number']}"):
                st.write(f"Reps: {set_data['reps']}")
                st.write(f"Good Form: {set_data['good_reps']}")
                st.write(f"Avg Time: {set_data['avg_time']:.2f}s")
    
    # Actions
    st.divider()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Save Session", use_container_width=True):
            filename = session.save_session()
            st.success(f"Saved to: {filename}")
    
    with col2:
        if st.button("New Workout", use_container_width=True):
            st.session_state.session = None
            st.session_state.processor = None
            st.session_state.workout_active = False
            st.rerun()
    
    with col3:
        if st.button("View All Sessions", use_container_width=True):
            st.info("Session history feature coming soon!")

if __name__ == "__main__":
    main()
