CAMERA_INDEX = 0
WINDOW_NAME = "VisionMate - AI Assistive Vision"

MODEL_PATH = "yolov8n.pt"
IMAGE_SIZE = 640
CONFIDENCE_THRESHOLD = 0.45
MAX_ANNOUNCEMENTS_PER_FRAME = 3
TRACKING_IOU_THRESHOLD = 0.35
TRACK_MEMORY_SECONDS = 2.0

VOICE_RATE = 135
VOICE_VOLUME = 1.0
VOICE_COOLDOWN_SECONDS = 3.0
SAME_MESSAGE_COOLDOWN_SECONDS = 9.0

USEFUL_OBJECTS = {
    "person",
    "chair",
    "bottle",
    "laptop",
    "cell phone",
    "door",
    "backpack",
    "handbag",
    "cup",
    "car",
    "bus",
    "truck",
    "motorcycle",
    "bicycle",
    "dog",
    "cat",
}

DISPLAY_NAMES = {
    "cell phone": "phone",
    "backpack": "bag",
    "handbag": "bag",
}

VEHICLE_CLASSES = {"car", "bus", "truck", "motorcycle", "bicycle"}
OBSTACLE_CLASSES = {"chair", "person", "car", "bus", "truck", "motorcycle", "bicycle", "dog"}
