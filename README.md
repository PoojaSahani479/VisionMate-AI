# VisionMate AI

VisionMate AI is an assistive computer vision project for visually impaired users. It uses a webcam, YOLOv8 object detection, direction logic, approximate distance estimation, and voice guidance to describe important nearby objects in real time.

## Problem Statement

Visually impaired users often need fast awareness of nearby people, vehicles, obstacles, and everyday objects. VisionMate explores how real-time object detection and speech feedback can provide simple environmental guidance using affordable hardware like a laptop webcam.

## Features

- Real-time webcam object detection with YOLOv8
- Confidence threshold to ignore weak detections
- Useful-object filtering for people, vehicles, chairs, bottles, laptops, phones, bags, cups, dogs, and cats
- Clear bounding boxes with object name, confidence, direction, and distance
- Direction detection using left, center, and right camera zones
- Approximate distance estimation using bounding box height
- Obstacle warnings for close objects in front of the user
- Voice guidance using `pyttsx3`
- Cooldowns to avoid repeated voice spam
- Priority announcements for people, vehicles, center obstacles, and other objects
- Keyboard controls for quitting, voice toggle, and pause/resume
- Clean beginner-friendly Python structure

## Tech Stack

- Python
- OpenCV
- YOLOv8 via Ultralytics
- pyttsx3 text-to-speech
- Webcam input

## Folder Structure

```text
VisionMate-AI/
├── backend/
│   ├── main.py
│   ├── detector.py
│   ├── voice_assistant.py
│   ├── config.py
│   └── requirements.txt
├── screenshots/
├── README.md
└── .gitignore
```

## Installation

Clone the repository and move into the backend folder:

```bash
git clone https://github.com/PoojaSahani479/VisionMate-AI.git
cd VisionMate-AI/backend
```

Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## How To Run

From the `backend` folder, run:

```bash
python main.py
```

Controls:

- `Q`: Quit
- `S`: Toggle voice guidance on or off
- `P`: Pause or resume detection

## How It Works

VisionMate captures frames from the webcam and sends each frame to YOLOv8. The detector filters low-confidence and less useful detections, calculates the object center, assigns a direction zone, estimates distance from bounding box height, and creates a prioritized list of guidance messages. The voice assistant announces only the most important messages and uses cooldowns to prevent repeated speech.

Direction logic:

- Left third of the frame: object is on your left
- Center third of the frame: object is in front of you
- Right third of the frame: object is on your right

Distance logic:

- Large bounding box height: very close
- Medium bounding box height: near
- Small bounding box height: far

## Resume Description

Built VisionMate AI, a real-time assistive vision system for visually impaired users using Python, OpenCV, YOLOv8, and text-to-speech. Implemented object filtering, confidence thresholds, direction detection, approximate distance estimation, obstacle warnings, prioritized voice guidance, and anti-spam speech cooldowns.

## Interview Explanation

VisionMate is designed as a practical accessibility project. The main challenge is not just detecting objects, but converting detections into useful guidance. I solved this by filtering detections, ranking objects by safety importance, dividing the frame into direction zones, estimating closeness from bounding box size, and speaking only high-priority messages with cooldowns. The project is structured into separate modules so detection, voice, configuration, and the application loop are easy to understand and extend.

## Future Improvements

- Add depth estimation using stereo camera or depth sensors
- Add OCR for reading signs and documents
- Add scene description using vision-language models
- Add GPS navigation support
- Add earphone-friendly audio cues
- Train a custom model for doors, stairs, crossings, and indoor obstacles
- Convert into a mobile application

## Note

The default YOLOv8 model is trained on COCO classes. Objects such as doors may require a custom-trained model for reliable detection.
