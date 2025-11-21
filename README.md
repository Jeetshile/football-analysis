# ⚽ Football Match Analysis System (YOLO + CV + ML)

This project is a complete **AI-powered football analysis system** built using  
**YOLO, OpenCV, Machine Learning, Optical Flow, Perspective Transformation, and Tracking Algorithms**.

It detects players, referees, and the football → assigns teams → tracks movement → generates heatmaps → calculates speed & distance → and measures ball possession.

This was created as our **college mini-project** and is heavily inspired by real-world sports analytics pipelines.

---

## 📸 Output Example

![Screenshot](output_videos/screenshot.png)

---

# 📁 Project Structure
football_analysis/
│── camera_movement_estimator/
│ ├── camera_movement_estimator.py
│
│── heatmap_generator/
│
│── input_videos/
│ ├── 08df33_4.mp4
│
│── models/
│ ├── best.pt # YOLO trained model (not included on GitHub)
│
│── output_heatmaps/
│── output_videos/
│ ├── output_video.avi
│ ├── screenshot.png
│
│── player_ball_assigner/
│ ├── player_ball_assigner.py
│
│── speed_and_distance_estimator/
│
│── team_assigner/
│ ├── team_assigner.py
│
│── trackers/
│ ├── tracker.py
│
│── documentation.html
│── requirements.txt
│── README.md


---

# 🚀 Features Breakdown

## 🔹 1. YOLO Player, Referee & Ball Detection
Uses **YOLOv5 / YOLOv8** for:
- Player detection  
- Referee detection  
- Football detection  

---

## 🔹 2. Object Tracking
Tracks each detected object across frames using:
- SORT  
- BYTETrack  
- (or DeepSORT depending on config)

---

## 🔹 3. Team Assignment (KMeans Clustering)
- Extracts jersey pixels  
- Uses KMeans to classify **Team 1 vs Team 2**  
- Computes ball control percentage  

Example output:
Team 1 Ball Control: 5.42%
Team 2 Ball Control: 94.58%


---

## 🔹 4. Camera Motion Estimation (Optical Flow)
Estimates X/Y camera movement for stabilization.

---

## 🔹 5. Perspective Transformation
Converts pixel distance → **real world meters**  
Helps calculate:
- Player running speed (km/h)
- Total distance covered

---

## 🔹 6. Heatmap Generation
Generates player movement heatmaps for tactical analysis.

---

# 🎥 Sample Video  
Tutorial video uses:  
https://drive.google.com/file/d/1t6agoqggZKx6thamUuPAIdN_1zR9v9S_/view

---

# 🧠 Requirements

Install all dependencies using:

pip install -r requirements.txt

Recommended packages (already in your file):
opencv-python
numpy
pandas
matplotlib
supervision
ultralytics
sklearn


---

# ▶️ How to Run the Project

### 1️⃣ Activate Virtual Environment (Windows)
python -m venv venv
venv\Scripts\activate


### 2️⃣ Run main analysis script  
*(Replace with your actual entry file)*
python main.py


or run each module separately:
python trackers/tracker.py
python team_assigner/team_assigner.py
python player_ball_assigner/player_ball_assigner.py
python camera_movement_estimator/camera_movement_estimator.py


---

# 🧩 Important Notes for GitHub

### ❌ Do NOT upload:
- Full match videos → put a Google Drive link instead  
- YOLO weights (`best.pt`) over 100MB  
- Raw datasets  

Add a file:  
models/put_models_here.txt
input_videos/put_videos_here.txt

So your repo stays clean.

---

# 👥 Team Members

This project was developed by:

- **Jeet Shile**  
- **Shashank Tipe**  
- **Amrapali Bhallal**  
- **Aishwarya Naik**  

We worked together on coding, analysis, documentation, and presentation.

---

# 🙏 Special Thanks

Huge respect and thanks to **Abdullah Tarek** (Code in a Jiffy)  
for his amazing tutorial:

**“Build an AI/ML Football Analysis System with YOLO, OpenCV & Python”**

His work helped us understand:
- YOLO Detection  
- Tracking & player ID assignment  
- Perspective transform  
- Optical flow  
- Heatmaps  
- Speed & distance estimation  

**Links:**  
GitHub: https://github.com/abdullahtarek  
LinkedIn: https://www.linkedin.com/in/abdullah-tarek  
YouTube: *Code In A Jiffy*  

---

# 📄 License
This project is for **learning and academic use only**.  
Not intended for commercial purposes.

