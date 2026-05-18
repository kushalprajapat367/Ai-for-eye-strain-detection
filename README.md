# AI-Based Eye Strain Detector

A real-time AI-powered eye strain detection system that monitors your eye health through a webcam. The system tracks blink rate, eye openness, viewing distance, and computes a comprehensive strain score with automated alerts.

## Features

- **Real-Time Face & Eye Detection** — Uses OpenCV Haar Cascade classifiers for fast, accurate face and eye tracking
- **Blink Detection** — Triple-method blink detection (absolute threshold + relative drop + cascade failure)
- **Eye Openness Monitoring** — Center brightness analysis to detect open/closed/squinting eyes
- **Distance Estimation** — Face-width heuristic to estimate screen viewing distance
- **Strain Score (0-100%)** — Weighted algorithm combining blink rate, openness, distance, squinting, and prolonged closure
- **Severity Levels** — Low (0-24%), Moderate (25-44%), High (45-69%), Severe (70-100%)
- **20-20-20 Rule Timer** — Automated reminder every 20 minutes to look 20 feet away for 20 seconds
- **Live Dashboard** — Dark-themed UI with animated SVG gauges, metric cards, and contextual alerts
- **Privacy First** — All processing happens locally; no video data is stored or transmitted

## Tech Stack

| Category | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, SVG Animation |
| Backend | Python 3.13, Flask, OpenCV, NumPy |
| AI/CV | OpenCV Haar Cascades, Center Brightness Analysis, Multi-Method Blink Detection |
| Development | VS Code, Git/GitHub, pip, PowerShell |

## Installation

### Prerequisites

- Python 3.10+
- Webcam

### Setup

```bash
# Clone the repository
git clone https://github.com/kushalprajapat367/Ai-for-eye-strain-detection.git
cd Ai-for-eye-strain-detection

# Install dependencies
pip install flask opencv-python numpy

# Run the application
python app.py
```

### Access

Open your browser and go to: **http://127.0.0.1:5000**

## How It Works

1. **Webcam Capture** — Live video is captured and each frame is processed in real time
2. **Face Detection** — Haar Cascade detects the face region in each frame
3. **Eye Detection** — Individual eyes are localized using the eye cascade classifier
4. **Openness Analysis** — Center brightness of the eye ROI determines openness (dark iris = open, bright skin = closed)
5. **Blink Detection** — Three methods combined for robustness:
   - Absolute threshold (openness < 0.20)
   - Relative drop (50% drop from running baseline)
   - Cascade failure (eye detector fails when eyes close)
6. **Distance Estimation** — Face width inversely proportional to distance
7. **Strain Scoring** — Weighted sum of all factors → 0-100% score
8. **Alert Generation** — Contextual alerts based on severity and individual indicators

## Strain Score Breakdown

| Factor | Max Points | Trigger |
|---|---|---|
| Blink Rate | 25 | Low blink rate (< 8/min) |
| Eye Openness | 15 | Very low (< 0.25) or very high (> 0.92) |
| Viewing Distance | 20 | Too close (< 45 cm) |
| Prolonged Closure | 20 | Eyes closed > 3 seconds |
| Squinting | 8 | Openness between 0.25-0.50 |

## Project Structure

```
Ai-for-eye-strain-detection/
├── app.py                  # Flask backend + AI detection pipeline
├── templates/
│   └── index.html          # Dashboard HTML
├── static/
│   ├── style.css           # Dark theme styling
│   └── app.js              # Frontend JavaScript
├── generate_report.py      # Word document report generator
├── report.tex              # LaTeX report source
├── README.md
└── .gitignore
```

## License

This project is for educational purposes.
