"""
Generate Eye Strain Detector Skill Development Report (.docx)
"""

from docx import Document
from docx.shared import Inches, Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def set_cell_shading(cell, color):
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color)
    cell._tc.get_or_add_tcPr().append(shading)


def add_heading(doc, text, font_size=16):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(font_size)
    run.font.name = 'Times New Roman'
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.space_before = Pt(12)
    return p


def add_para(doc, text, font_size=12, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(font_size)
    run.font.name = 'Times New Roman'
    run.bold = bold
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    p.paragraph_format.space_after = Pt(6)
    return p


def add_bold_para(doc, label, text, font_size=12):
    p = doc.add_paragraph()
    run = p.add_run(label)
    run.bold = True
    run.font.size = Pt(font_size)
    run.font.name = 'Times New Roman'
    run = p.add_run(text)
    run.font.size = Pt(font_size)
    run.font.name = 'Times New Roman'
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    p.paragraph_format.space_after = Pt(6)
    return p


def add_bullet(doc, text, font_size=12):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.size = Pt(font_size)
    run.font.name = 'Times New Roman'
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    p.paragraph_format.space_after = Pt(3)
    return p


def create_report():
    doc = Document()
    font = doc.styles['Normal'].font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    s = doc.sections[0]
    s.top_margin = Cm(2.5)
    s.bottom_margin = Cm(2.5)
    s.left_margin = Cm(3.0)
    s.right_margin = Cm(2.5)

    # TITLE PAGE
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("SKILL DEVELOPMENT REPORT")
    run.bold = True; run.font.size = Pt(20); run.font.name = 'Times New Roman'

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("DEPARTMENT OF COMPUTER SCIENCE AND\nENGINEERING\n(AIML)")
    run.bold = True; run.font.size = Pt(16); run.font.name = 'Times New Roman'

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("AI-BASED EYE STRAIN DETECTOR")
    run.bold = True; run.font.size = Pt(18); run.font.name = 'Times New Roman'

    for label, value in [("Student Name", "[Your Name]"), ("USN", "[Your USN]"),
                         ("Job Assignment", "AIML Skill Development Project"),
                         ("Project Name", "AI-Based Eye Strain Detector"),
                         ("Organization", "[Organization Name]"),
                         ("Supervisor's Name", "[Supervisor Name]")]:
        p = doc.add_paragraph()
        run = p.add_run(f"{label}  :"); run.bold = True; run.font.size = Pt(12); run.font.name = 'Times New Roman'
        run = p.add_run(value); run.font.size = Pt(12); run.font.name = 'Times New Roman'

    for _ in range(3): doc.add_paragraph()
    add_para(doc, "Observations:", bold=True)
    for _ in range(6): doc.add_paragraph()
    add_para(doc, "Submitted to", bold=True)
    for _ in range(4): doc.add_paragraph()

    table = doc.add_table(rows=2, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, t in enumerate(["Signature of Trainer", "Signature of Student"]):
        c = table.cell(0, i); c.text = t; c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    table.cell(1, 0).text = "Date:"; table.cell(1, 1).text = "Date:"

    doc.add_page_break()

    # TABLE OF CONTENTS
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Table of Contents"); run.bold = True; run.font.size = Pt(16); run.font.name = 'Times New Roman'

    table = doc.add_table(rows=1, cols=3); table.style = 'Table Grid'; table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["Sl. No.", "Content", "Page No."]):
        c = table.rows[0].cells[i]; c.text = h; c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraphs[0].runs[0].font.bold = True; c.paragraphs[0].runs[0].font.name = 'Times New Roman'
        set_cell_shading(c, 'D9E2F3')

    for sl, cont, pg in [("1","Introduction","4"),("2","Problem Statement","5"),("3","Objectives","6"),
                          ("4","Scope","7"),("5","Methodology","8"),("6","Flow Chart","10"),
                          ("7","Use Case Diagram","11"),("8","Tools & Technologies","12"),
                          ("9","Results","13"),("10","Applications","14"),("11","Mind Map","15"),
                          ("12","GitHub Link","16"),("13","Conclusion","17")]:
        r = table.add_row()
        r.cells[0].text = sl; r.cells[1].text = cont; r.cells[2].text = pg

    doc.add_page_break()

    # 1. INTRODUCTION
    add_heading(doc, "1. Introduction")
    add_para(doc, "In the modern digital era, prolonged screen time has become an unavoidable part of daily life for students, professionals, and virtually everyone who uses computers, smartphones, or other digital devices. Extended periods of focusing on digital screens can lead to Computer Vision Syndrome (CVS), commonly known as digital eye strain. This condition encompasses a range of ocular and visual symptoms including eye fatigue, dryness, irritation, blurred vision, headaches, and neck or shoulder pain. Studies indicate that individuals who spend more than four hours per day in front of screens are at significantly higher risk of developing these symptoms.")
    add_para(doc, "Traditional approaches to addressing eye strain rely heavily on self-awareness and manual intervention, such as setting timers or taking voluntary breaks. However, these methods are often ineffective because users tend to ignore reminders or lose track of time while engaged in their work. Furthermore, most people are unaware of their own blinking patterns, viewing distance, and eye openness levels \u2014 all critical factors that contribute to eye strain.")
    add_para(doc, "With advances in Artificial Intelligence, Computer Vision, and real-time video processing, it is now possible to build intelligent systems that monitor eye health automatically through a standard webcam. These systems can analyze facial landmarks, detect blinks, measure eye openness, estimate viewing distance, and provide proactive alerts when unhealthy patterns are detected.")
    add_para(doc, "To address these challenges, our system, AI-Based Eye Strain Detector, is designed to intelligently monitor user eye behavior in real time using computer vision techniques. The system tracks blink rate, eye openness, viewing distance, and prolonged eye closure to compute a comprehensive eye strain score. By providing automated alerts, a 20-20-20 rule timer, and real-time visual feedback, the AI-Based Eye Strain Detector helps users maintain healthier screen habits and reduce the risk of digital eye strain.")

    # 2. PROBLEM STATEMENT
    add_heading(doc, "2. Problem Statement")
    add_para(doc, "Digital eye strain poses significant health risks to individuals who spend extended periods in front of screens, yet existing solutions fail to provide adequate real-time monitoring and intervention.")
    add_bold_para(doc, "High Prevalence of Digital Eye Strain: ", "Millions of people worldwide experience symptoms of Computer Vision Syndrome due to prolonged screen exposure. Existing solutions such as blue light filters and screen protectors offer limited relief and do not address the root behavioral causes of eye strain.")
    add_bold_para(doc, "Lack of Real-Time Monitoring: ", "Most users are unaware of their blinking frequency, viewing distance, and eye openness while working. The average person blinks 15\u201320 times per minute under normal conditions, but this rate can drop to as low as 3\u20134 times per minute during intense screen focus.")
    add_bold_para(doc, "Ineffective Break Reminders: ", "Manual timers and break reminder applications are easily ignored or disabled by users. There is a need for an intelligent system that detects actual eye strain indicators and provides contextual alerts.")
    add_bold_para(doc, "Limited Accessibility: ", "Professional eye strain monitoring equipment is expensive and not accessible to the general public. A webcam-based AI solution can democratize eye health monitoring.")
    add_bold_para(doc, "No Comprehensive Strain Scoring: ", "Existing tools typically address only one aspect of eye strain. There is no widely available solution that combines multiple indicators \u2014 blink rate, eye openness, viewing distance, squint detection, and prolonged closure \u2014 into a single, actionable strain score.")

    # 3. OBJECTIVES
    add_heading(doc, "3. Objectives of the Project")
    add_para(doc, "The main objective of the AI-Based Eye Strain Detector is to build an intelligent, real-time system capable of monitoring eye health and detecting strain indicators using computer vision techniques.")
    for obj in [
        "To develop a real-time eye monitoring system using computer vision: The system captures live video feed from a standard webcam and processes each frame to detect the user\u2019s face, eyes, and eye state using OpenCV Haar Cascade classifiers.",
        "To detect and analyze blink patterns: The system tracks blink frequency over time, calculating blinks per minute. Abnormally low blink rates trigger alerts.",
        "To measure eye openness and detect squinting: The system computes an eye openness score (0.0 to 1.0). Persistent low openness or squinting is factored into strain calculation.",
        "To estimate viewing distance and provide posture feedback: Using face width heuristics, the system estimates screen distance. Alerts are generated when too close (< 45 cm).",
        "To compute a comprehensive eye strain score: A weighted algorithm combines all factors into a single 0\u2013100% strain score with severity levels (Low, Moderate, High, Severe).",
        "To provide real-time alerts and recommendations: Contextual alerts guide user behavior based on strain score and individual indicators.",
        "To implement the 20-20-20 rule timer: Automated reminders every 20 minutes to look at something 20 feet away for 20 seconds."
    ]: add_bullet(doc, obj)

    # 4. SCOPE
    add_heading(doc, "4. Scope of the Project")
    add_para(doc, "The scope focuses on building a comprehensive, real-time eye health monitoring system using computer vision and web technologies.")
    add_bold_para(doc, "Target Systems: ", "Web-based application deployable on Windows, macOS, and Linux with a webcam. Future integration with browser extensions and mobile apps is possible.")
    add_bold_para(doc, "Data Handling: ", "All video processing happens locally. No data is stored or transmitted externally, ensuring complete privacy.")
    add_bold_para(doc, "AI and Analytics Features: ", "Center brightness analysis, multi-method blink detection (absolute threshold + relative drop + cascade failure), real-time strain scoring, and contextual alert generation.")

    # 5. METHODOLOGY
    add_heading(doc, "5. Methodology")
    add_para(doc, "The methodology involves capturing, processing, analyzing, and visualizing real-time video data to detect eye strain indicators.")
    add_heading(doc, "1. Data Collection", 13)
    add_para(doc, "Live video is captured from the webcam using OpenCV\u2019s VideoCapture API. Each frame is converted to grayscale and histogram-equalized. Face detection uses the Haar Cascade Frontal Face Classifier.")
    add_heading(doc, "2. Feature Extraction", 13)
    add_para(doc, "Individual eyes are localized using the Haar Cascade Eye Classifier and geometric estimation as fallback. Features extracted include: center brightness, eye cascade detection status, face width for distance estimation.")
    add_heading(doc, "3. Data Preprocessing", 13)
    add_para(doc, "Grayscale conversion reduces computational overhead. Histogram equalization normalizes brightness. Moving average smooths distance estimates. Median baseline tracks normal openness values.")
    add_heading(doc, "4. AI-Based Eye State Classification", 13)
    add_para(doc, "Eye openness uses center brightness analysis: dark center (iris visible, ~40\u201380) = open, bright center (skin, ~120\u2013180) = closed. Blinks detected via triple method: absolute threshold, relative drop, and cascade failure detection.")
    add_heading(doc, "5. Dashboard and Visualization", 13)
    add_para(doc, "Interactive web dashboard with: live video feed with HUD, animated SVG strain gauge, metric cards, alert banner, 20-20-20 timer, and break overlay.")
    add_heading(doc, "6. System Evaluation", 13)
    add_para(doc, "Evaluated on: blink detection accuracy, openness score range, distance estimation accuracy, strain score responsiveness, and alert timeliness.")

    # 6. FLOW CHART
    add_heading(doc, "6. Flow Chart")
    add_para(doc, "System flow: Start \u2192 Webcam Access \u2192 Frame Capture \u2192 Face Detection \u2192 Eye Detection \u2192 Eye Openness Analysis \u2192 Blink Detection \u2192 Distance Estimation \u2192 Strain Score Calculation \u2192 Alert Generation \u2192 Dashboard Update \u2192 Loop.")

    # 7. USE CASE DIAGRAM
    add_heading(doc, "7. Use Case Diagram")
    add_para(doc, "Actors: End User, System Administrator, AI Engine. Interactions include: viewing live metrics, receiving alerts, adjusting behavior, deploying the application, and configuring thresholds.")

    # 8. TOOLS AND TECHNOLOGIES
    add_heading(doc, "8. Tools and Technologies Used")
    tools = [("1","Frontend","HTML5, CSS3 (Custom Properties, Grid, Animations), JavaScript (Vanilla), SVG (Gauge Animation)"),
             ("2","Backend","Python 3.13, Flask (Web Framework), OpenCV (Video Processing), NumPy (Numerical Computing)"),
             ("3","AI/ML Service","OpenCV Haar Cascades (Face/Eye Detection), Canny Edge Detection, Center Brightness Analysis, Multi-Method Blink Detection"),
             ("4","Database","In-Memory State Management (Thread-Safe, No Persistent Storage Required)"),
             ("5","Development Tools","VS Code, Git/GitHub, pip (Package Manager), PowerShell, python-docx (Report Generation)"),
             ("6","Environment","Windows 10/11, Python 3.13, Flask Development Server, OpenCV VideoCapture (Webcam)")]
    table = doc.add_table(rows=1, cols=3); table.style = 'Table Grid'; table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["", "Category", "Tools & Technologies Used"]):
        c = table.rows[0].cells[i]; c.text = h
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in c.paragraphs[0].runs: r.font.bold = True; r.font.name = 'Times New Roman'; r.font.size = Pt(12)
        set_cell_shading(c, 'D9E2F3')
    for idx, cat, t in tools:
        r = table.add_row(); r.cells[0].text = idx; r.cells[1].text = cat; r.cells[2].text = t

    # 9. RESULTS
    add_heading(doc, "9. Results and Snapshots")
    for label, desc in [
        ("Real-Time Face and Eye Detection: ", "Accurately detects face and both eyes in varying lighting conditions."),
        ("Eye Openness Monitoring: ", "Center brightness algorithm distinguishes open (0.5\u20130.9) from closed (0.0\u20130.3) eyes."),
        ("Blink Detection: ", "Triple-method blink detector counts blinks in real time with rolling 60-second window."),
        ("Distance Estimation: ", "Face-width heuristics provide estimates in the 35\u201370 cm range."),
        ("Strain Scoring: ", "Normal usage produces 5\u201335% (Low-Moderate); unhealthy patterns produce 50\u201390% (High-Severe)."),
        ("Alert System: ", "Contextual alerts generated based on severity, blink rate, and distance."),
        ("20-20-20 Timer: ", "Automated reminders every 20 minutes with visual countdown.")
    ]: add_bold_para(doc, label, desc)

    # 10. APPLICATIONS
    add_heading(doc, "10. Applications")
    for app in ["Personal Health Monitoring: Individual users maintain healthy eye habits during screen sessions.",
                "Corporate Wellness Programs: Organizations reduce eye-related health issues for employees.",
                "Educational Institutions: Schools promote healthy screen habits in computer labs.",
                "Healthcare and Telemedicine: Eye care professionals recommend for at-home monitoring.",
                "Software Development Teams: Developers maintain awareness of eye health during coding.",
                "Gaming Communities: Gamers benefit from strain alerts and 20-20-20 timer.",
                "Remote Work Environments: Home-office workers maintain healthy distances and blink rates.",
                "Accessibility Tools: Integration into suites for users with visual impairments."]:
        add_bullet(doc, app)

    # 11. MIND MAP
    add_heading(doc, "11. Mind Map")
    add_bold_para(doc, "Data Input: ", "Webcam video \u2192 Frame extraction \u2192 Grayscale \u2192 Histogram equalization")
    add_bold_para(doc, "AI Processing: ", "Face detection \u2192 Eye detection \u2192 Openness analysis \u2192 Blink detection \u2192 Distance estimation \u2192 Strain scoring")
    add_bold_para(doc, "User Interface: ", "Video feed with HUD \u2192 Strain gauge \u2192 Metric cards \u2192 Alert banner \u2192 20-20-20 timer \u2192 Break overlay")
    add_bold_para(doc, "Value Output: ", "Strain awareness \u2192 Behavioral correction \u2192 Reduced eye strain \u2192 Improved wellness \u2192 CVS Prevention")

    # 12. GITHUB
    add_heading(doc, "12. GitHub Repository Link")
    add_para(doc, "GitHub link : kushalprajapat367/Ai-for-eye-strain-detection")

    # 13. CONCLUSION
    add_heading(doc, "13. Conclusion")
    add_para(doc, "The AI-Based Eye Strain Detector transforms raw video input into a comprehensive digital wellness tool by converting real-time visual signals into meaningful eye health metrics, predictive strain scoring, and actionable recommendations. Using computer vision and image processing techniques, the system detects facial and eye regions, measures blink frequency, analyzes eye openness, estimates viewing distance, and helps users reduce the risk of digital eye strain and Computer Vision Syndrome.")
    add_para(doc, "The platform enables smarter health decisions through real-time monitoring, multi-factor analysis, and intelligent alert generation. The accuracy and reliability depend on lighting conditions, camera quality, and user positioning \u2014 better environmental conditions lead to more trustworthy results.")
    add_para(doc, "Our project further enhances traditional eye care approaches by integrating an interactive real-time dashboard, animated visual feedback, and a scalable architecture supporting future enhancements such as machine learning-based eye landmark detection, personalized strain threshold calibration, historical trend analysis, and integration with wearable devices.")

    doc.save(r"c:\Users\Asus\EYE_STRAIN\AI_Based_Eye_Strain_Detector_Skill_Development_Report.docx")
    print("Report generated successfully!")

if __name__ == "__main__":
    create_report()
