"""
AI-Based Eye Strain Detector
Real-time eye strain monitoring using OpenCV + Flask
Uses Haar cascades and contour analysis for eye tracking
"""

import cv2
import numpy as np
import time
import threading
import os
from collections import deque
from flask import Flask, render_template, Response, jsonify

app = Flask(__name__)

# ─── Load Haar Cascades ───
CASCADE_DIR = cv2.data.haarcascades

face_cascade = cv2.CascadeClassifier(os.path.join(CASCADE_DIR, 'haarcascade_frontalface_default.xml'))
eye_cascade = cv2.CascadeClassifier(os.path.join(CASCADE_DIR, 'haarcascade_eye.xml'))
left_eye_cascade = cv2.CascadeClassifier(os.path.join(CASCADE_DIR, 'haarcascade_lefteye_2splits.xml'))
right_eye_cascade = cv2.CascadeClassifier(os.path.join(CASCADE_DIR, 'haarcascade_righteye_2splits.xml'))

# ─── Global State ───
class EyeStrainState:
    def __init__(self):
        self.blink_timestamps = deque(maxlen=200)
        self.ear_history = deque(maxlen=300)
        self.distance_history = deque(maxlen=60)
        self.eyes_closed_start = None
        self.total_blinks = 0
        self.session_start = time.time()
        self.strain_score = 0
        self.blink_rate = 0
        self.avg_ear = 0.3
        self.eye_closed_duration = 0.0
        self.estimated_distance = 0.0
        self.face_detected = False
        self.break_active = False
        self.break_start = None
        self.last_20_20_20 = time.time()
        self.alert_message = ""
        self.alert_level = "none"
        self.lock = threading.Lock()
        self.eye_openness = 1.0  # 1.0 = fully open, 0.0 = closed
        self.left_eye_openness = 1.0
        self.right_eye_openness = 1.0
        self.squint_detected = False

    def reset(self):
        self.__init__()

state = EyeStrainState()


# ─── Eye Openness Detection ───
def detect_eye_openness(eye_roi):
    """
    Detect eye openness using CENTER BRIGHTNESS only.
    Key insight: Open eye has DARK iris/pupil in center. Closed eye has BRIGHT skin/eyelid.
    Darker center = more open. Brighter center = more closed.
    No ring comparison needed (avoids eyebrow interference).
    """
    if eye_roi is None or eye_roi.size == 0:
        return 0.7, 0.0

    h, w = eye_roi.shape[:2]
    if h < 5 or w < 5:
        return 0.7, 0.0

    gray = cv2.cvtColor(eye_roi, cv2.COLOR_BGR2GRAY) if len(eye_roi.shape) == 3 else eye_roi

    # Focus on center region (where iris/pupil should be)
    cy1, cy2 = int(h * 0.30), int(h * 0.70)
    cx1, cx2 = int(w * 0.30), int(w * 0.70)
    center = gray[cy1:cy2, cx1:cx2]

    center_mean = float(np.mean(center))

    # Map center brightness to openness:
    #   Dark center (iris visible) = OPEN  → center_mean ~40-80  → openness ~0.7-1.0
    #   Medium center             = SQUINT → center_mean ~80-120 → openness ~0.3-0.7
    #   Bright center (skin)      = CLOSED → center_mean ~120-180 → openness ~0.0-0.3
    if center_mean <= 50:
        openness = 1.0       # Very dark = wide open
    elif center_mean <= 80:
        openness = 0.7 + (80 - center_mean) / 30.0 * 0.3   # 0.7 - 1.0
    elif center_mean <= 120:
        openness = 0.3 + (120 - center_mean) / 40.0 * 0.4   # 0.3 - 0.7
    elif center_mean <= 160:
        openness = 0.0 + (160 - center_mean) / 40.0 * 0.3   # 0.0 - 0.3
    else:
        openness = 0.0       # Very bright = closed

    openness = max(0.0, min(1.0, openness))

    # Debug value: return center_mean as the "contrast" for display
    return openness, center_mean


def detect_eye_openness_simple(eye_roi_gray):
    """Fallback using center brightness."""
    if eye_roi_gray is None or eye_roi_gray.size == 0:
        return 0.7, 0.0
    h, w = eye_roi_gray.shape[:2]
    if h < 5 or w < 5:
        return 0.7, 0.0

    cy1, cy2 = int(h * 0.30), int(h * 0.70)
    cx1, cx2 = int(w * 0.30), int(w * 0.70)
    center = eye_roi_gray[cy1:cy2, cx1:cx2]

    center_mean = float(np.mean(center))

    if center_mean <= 50:
        return 1.0, center_mean
    elif center_mean <= 80:
        return 0.7 + (80 - center_mean) / 30.0 * 0.3, center_mean
    elif center_mean <= 120:
        return 0.3 + (120 - center_mean) / 40.0 * 0.4, center_mean
    elif center_mean <= 160:
        return 0.0 + (160 - center_mean) / 40.0 * 0.3, center_mean
    else:
        return 0.0, center_mean


# ─── Distance Estimation ───
def estimate_distance_from_face(face_width, frame_width):
    """
    Estimate distance from camera based on face width.
    Uses a simple heuristic: at ~60cm, a face occupies roughly 30% of a 640px frame.
    """
    if face_width <= 0 or frame_width <= 0:
        return 0

    # Reference: at 60cm, face width ≈ 200px in 640px frame
    reference_width_at_60cm = 200 * (frame_width / 640)

    if face_width < 10:
        return 0

    distance_cm = (reference_width_at_60cm / face_width) * 60
    return max(0, min(distance_cm, 200))


# ─── Strain Score Calculation ───
def calculate_strain_score(blink_rate, avg_openness, distance, eye_closed_dur, squint):
    """Calculate a 0-100 eye strain score."""
    score = 0

    # Factor 1: Blink rate (normal: 15-20 blinks/min)
    if blink_rate > 0:
        if blink_rate < 8:
            score += 25  # Very low - dry eyes
        elif blink_rate < 12:
            score += 12  # Slightly low
        elif blink_rate <= 25:
            score += 0   # Normal range (widened)
        elif blink_rate <= 35:
            score += 8   # Slightly elevated
        else:
            score += 20  # Excessive blinking

    # Factor 2: Eye openness (lower = more squinting/closure)
    if avg_openness < 0.25:
        score += 25  # Eyes nearly closed
    elif avg_openness < 0.45:
        score += 15  # Significantly reduced
    elif avg_openness < 0.55:
        score += 8   # Mildly reduced / squinting
    # else: normal openness, no points

    # Factor 3: Distance (more lenient thresholds)
    if distance > 0:
        if distance < 25:
            score += 20  # Dangerously close
        elif distance < 35:
            score += 12  # Too close
        elif distance < 45:
            score += 5   # Slightly close (was +10 at <50)
    # else: good distance or unknown

    # Factor 4: Extended eye closure
    if eye_closed_dur > 3:
        score += 12
    elif eye_closed_dur > 1.5:
        score += 5

    # Factor 5: Squinting (only if clearly squinting)
    if squint and avg_openness < 0.5:
        score += 8

    return min(score, 100)


# ─── Alert Logic ───
def determine_alert(strain_score, blink_rate, distance, time_since_break):
    if strain_score >= 70:
        return "SEVERE EYE STRAIN DETECTED! Take a break immediately!", "danger"
    elif strain_score >= 45:
        msg = "High eye strain detected. "
        if blink_rate < 10 and blink_rate > 0:
            msg += "Blink more often! "
        if 0 < distance < 45:
            msg += "Move farther from screen! "
        return msg.strip(), "warning"
    elif time_since_break > 1200:
        return "20-20-20 Rule: Look at something 20ft away for 20 seconds!", "info"
    elif strain_score >= 25:
        return "Mild strain detected. Remember to blink regularly.", "info"
    return "", "none"


# ─── Video Processing ───
BLINK_THRESHOLD = 0.20       # openness below this = blink
BLINK_COOLDOWN = 0.22        # seconds between blinks
BLINK_MIN_DURATION = 0.015   # ~0.5 frame at 30fps - catch even brief blinks

# Track recent openness for relative drop detection
_openness_history = deque(maxlen=8)
_recent_baseline_openness = 0.5

# Track cascade detection failures for blink detection
_cascade_missing_frames = 0
_cascade_missing_start = None


def _update_openness_baseline(current_openness):
    """Update the running baseline openness (median of recent values)."""
    global _recent_baseline_openness
    _openness_history.append(current_openness)
    if len(_openness_history) >= 3:
        # Use median to ignore outliers
        sorted_vals = sorted(_openness_history)
        mid = len(sorted_vals) // 2
        _recent_baseline_openness = sorted_vals[mid]
    else:
        _recent_baseline_openness = current_openness


def _is_blink(current_openness):
    """
    Detect a blink using two methods:
    1. Absolute threshold: openness drops below BLINK_THRESHOLD
    2. Relative drop: openness drops by >40% from recent baseline
    Returns True if a blink is detected this frame.
    """
    # Method 1: Absolute threshold
    if current_openness < BLINK_THRESHOLD:
        return True
    # Method 2: Relative drop from baseline (catches partial blinks)
    if _recent_baseline_openness > 0.30 and current_openness < _recent_baseline_openness * 0.50:
        return True
    return False


def process_frame(frame):
    """Process a single video frame for eye strain detection."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    frame_h, frame_w = frame.shape[:2]
    gray_eq = cv2.equalizeHist(gray)

    # Detect faces
    faces = face_cascade.detectMultiScale(
        gray_eq, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100), maxSize=(400, 400)
    )

    with state.lock:
        state.face_detected = len(faces) > 0

        if len(faces) == 0:
            state.alert_message = "No face detected. Please position yourself in front of the camera."
            state.alert_level = "info"
            return frame

        # Use the largest face
        face = max(faces, key=lambda f: f[2] * f[3])
        fx, fy, fw, fh = face

        # Draw face rectangle
        cv2.rectangle(frame, (fx, fy), (fx + fw, fy + fh), (100, 200, 255), 2)

        # Estimate distance
        dist = estimate_distance_from_face(fw, frame_w)
        if dist > 0:
            state.distance_history.append(dist)
            state.estimated_distance = np.mean(state.distance_history)

        # Define eye regions (rough estimate based on face geometry)
        # Left eye region (from viewer's perspective, it's on the right side of the face)
        eye_region_y = fy + int(fh * 0.25)
        eye_region_h = int(fh * 0.35)
        left_eye_x = fx + int(fw * 0.1)
        left_eye_w = int(fw * 0.35)
        right_eye_x = fx + int(fw * 0.55)
        right_eye_w = int(fw * 0.35)

        # Extract eye ROIs
        left_eye_roi = frame[eye_region_y:eye_region_y + eye_region_h,
                            left_eye_x:left_eye_x + left_eye_w]
        right_eye_roi = frame[eye_region_y:eye_region_y + eye_region_h,
                             right_eye_x:right_eye_x + right_eye_w]

        # Also try to detect individual eyes with cascades for better localization
        face_roi_gray = gray_eq[fy:fy + fh, fx:fx + fw]
        detected_eyes = eye_cascade.detectMultiScale(
            face_roi_gray, scaleFactor=1.1, minNeighbors=5, minSize=(20, 20)
        )

        left_openness = 1.0
        right_openness = 1.0
        left_contrast = 0.0
        right_contrast = 0.0

        if len(detected_eyes) >= 2:
            # Sort by x position to distinguish left/right
            detected_eyes = sorted(detected_eyes, key=lambda e: e[0])

            # Process each detected eye
            for i, (ex, ey, ew, eh) in enumerate(detected_eyes[:2]):
                eye_roi = frame[fy + ey:fy + ey + eh, fx + ex:fx + ex + ew]
                openness, contrast = detect_eye_openness(eye_roi)

                if i == 0:  # Left eye (in face ROI)
                    left_openness = openness
                    left_contrast = contrast
                    # Draw eye rectangle
                    cv2.rectangle(frame, (fx + ex, fy + ey),
                                (fx + ex + ew, fy + ey + eh), (0, 255, 0), 2)
                else:  # Right eye
                    right_openness = openness
                    right_contrast = contrast
                    cv2.rectangle(frame, (fx + ex, fy + ey),
                                (fx + ex + ew, fy + ey + eh), (0, 255, 0), 2)
        else:
            # Fallback: use the rough ROI estimation
            if left_eye_roi.size > 0:
                left_openness, left_contrast = detect_eye_openness(left_eye_roi)
            if right_eye_roi.size > 0:
                right_openness, right_contrast = detect_eye_openness(right_eye_roi)

            # Draw estimated eye regions
            cv2.rectangle(frame, (left_eye_x, eye_region_y),
                         (left_eye_x + left_eye_w, eye_region_y + eye_region_h), (0, 200, 0), 1)
            cv2.rectangle(frame, (right_eye_x, eye_region_y),
                         (right_eye_x + right_eye_w, eye_region_y + eye_region_h), (0, 200, 0), 1)

        state.left_eye_openness = left_openness
        state.right_eye_openness = right_openness
        avg_openness = (left_openness + right_openness) / 2.0
        state.eye_openness = avg_openness

        # Update running baseline for blink detection
        _update_openness_baseline(avg_openness)

        # Detect squinting (only if clearly squinting, not borderline)
        state.squint_detected = 0.25 < avg_openness < 0.5

        # Blink detection - dual method
        now = time.time()
        is_currently_closed = _is_blink(avg_openness)
        cascade_missing = len(detected_eyes) < 2

        global _cascade_missing_frames, _cascade_missing_start

        # Method 1: Openness-based blink
        if is_currently_closed:
            if state.eyes_closed_start is None:
                state.eyes_closed_start = now
            state.eye_closed_duration = now - state.eyes_closed_start

        # Method 2: Cascade-failure blink (closed eyes don't match cascade pattern)
        if cascade_missing:
            if _cascade_missing_start is None:
                _cascade_missing_start = now
            _cascade_missing_frames += 1
        else:
            # Cascade recovered - check if we missed eyes for blink-like duration
            if _cascade_missing_start is not None:
                missing_dur = now - _cascade_missing_start
                # 0.03s ~ 1 frame, 0.5s = long blink. Up to 10 frames missing.
                if 0.03 < missing_dur < 0.5 and 1 <= _cascade_missing_frames <= 10:
                    if not state.blink_timestamps or (now - state.blink_timestamps[-1]) > BLINK_COOLDOWN:
                        state.blink_timestamps.append(now)
                        state.total_blinks += 1
                _cascade_missing_start = None
                _cascade_missing_frames = 0

        # Handle openness-based blink ending
        if not is_currently_closed:
            if state.eyes_closed_start is not None:
                closed_dur = now - state.eyes_closed_start
                if closed_dur > BLINK_MIN_DURATION:
                    if not state.blink_timestamps or (now - state.blink_timestamps[-1]) > BLINK_COOLDOWN:
                        state.blink_timestamps.append(now)
                        state.total_blinks += 1
                state.eyes_closed_start = None
                state.eye_closed_duration = 0

        # Blink rate (blinks per minute)
        recent_cutoff = now - 60
        recent_blinks = [t for t in state.blink_timestamps if t > recent_cutoff]
        state.blink_rate = len(recent_blinks)

        # Strain score
        state.strain_score = calculate_strain_score(
            state.blink_rate,
            avg_openness,
            state.estimated_distance,
            state.eye_closed_duration,
            state.squint_detected
        )

        # Alert
        time_since_break = now - state.last_20_20_20
        msg, level = determine_alert(
            state.strain_score,
            state.blink_rate,
            state.estimated_distance,
            time_since_break
        )
        state.alert_message = msg
        state.alert_level = level

        # ─── Draw HUD on frame ───
        color = (0, 255, 0)
        if state.strain_score >= 45:
            color = (0, 165, 255)
        if state.strain_score >= 70:
            color = (0, 0, 255)

        cv2.putText(frame, f"Strain: {state.strain_score}%", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        cv2.putText(frame, f"Blinks/min: {state.blink_rate}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        cv2.putText(frame, f"Openness: {avg_openness:.2f} (L:{left_openness:.2f} R:{right_openness:.2f})", (10, 85),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, f"Center: L={left_contrast:.0f} R={right_contrast:.0f}", (10, 110),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.putText(frame, f"Distance: ~{state.estimated_distance:.0f}cm", (10, 135),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        blink_status = "BLINK!" if is_currently_closed else ""
        if blink_status:
            cv2.putText(frame, blink_status, (10, 160),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        if cascade_missing:
            cv2.putText(frame, "EYE_CASCADE_MISSING", (10, 180),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 100, 255), 1)

        # Eye openness indicator bars
        bar_x = frame_w - 60
        bar_h = 80
        bar_w = 20

        # Left eye bar
        cv2.rectangle(frame, (bar_x, 20), (bar_x + bar_w, 20 + bar_h), (50, 50, 50), -1)
        fill_h = int(bar_h * left_openness)
        cv2.rectangle(frame, (bar_x, 20 + bar_h - fill_h),
                      (bar_x + bar_w, 20 + bar_h), (0, 255, 0), -1)
        cv2.putText(frame, "L", (bar_x + 4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        # Right eye bar
        cv2.rectangle(frame, (bar_x + 30, 20), (bar_x + 30 + bar_w, 20 + bar_h), (50, 50, 50), -1)
        fill_h = int(bar_h * right_openness)
        cv2.rectangle(frame, (bar_x + 30, 20 + bar_h - fill_h),
                      (bar_x + 30 + bar_w, 20 + bar_h), (0, 255, 0), -1)
        cv2.putText(frame, "R", (bar_x + 34, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

    return frame


def generate_frames():
    """Generate video frames for MJPEG streaming."""
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        print("ERROR: Cannot open webcam")
        return

    while True:
        success, frame = cap.read()
        if not success:
            break

        frame = process_frame(frame)

        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

    cap.release()


# ─── Flask Routes ───

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/api/stats')
def get_stats():
    with state.lock:
        session_duration = time.time() - state.session_start
        time_since_break = time.time() - state.last_20_20_20

        return jsonify({
            'strain_score': state.strain_score,
            'blink_rate': state.blink_rate,
            'total_blinks': state.total_blinks,
            'eye_openness': round(state.eye_openness, 3),
            'left_eye_openness': round(state.left_eye_openness, 3),
            'right_eye_openness': round(state.right_eye_openness, 3),
            'avg_ear': round(state.eye_openness, 3),  # For frontend compatibility
            'distance': round(state.estimated_distance, 1),
            'face_detected': state.face_detected,
            'eye_closed_duration': round(state.eye_closed_duration, 2),
            'session_duration': round(session_duration, 0),
            'time_since_break': round(time_since_break, 0),
            'alert_message': state.alert_message,
            'alert_level': state.alert_level,
            'squint_detected': state.squint_detected,
        })


@app.route('/api/break_start', methods=['POST'])
def start_break():
    with state.lock:
        state.last_20_20_20 = time.time()
        state.break_active = True
        state.break_start = time.time()
    return jsonify({'status': 'break_started'})


@app.route('/api/break_end', methods=['POST'])
def end_break():
    with state.lock:
        state.break_active = False
        state.break_start = None
    return jsonify({'status': 'break_ended'})


@app.route('/api/reset', methods=['POST'])
def reset_session():
    with state.lock:
        state.reset()
    return jsonify({'status': 'session_reset'})


if __name__ == '__main__':
    print("=" * 50)
    print("  AI-Based Eye Strain Detector")
    print("  Open http://127.0.0.1:5000 in your browser")
    print("=" * 50)
    app.run(debug=False, host='0.0.0.0', port=5000)
