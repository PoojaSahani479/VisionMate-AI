from dataclasses import dataclass
from time import time

import cv2
from ultralytics import YOLO

from config import (
    CONFIDENCE_THRESHOLD,
    DISPLAY_NAMES,
    IMAGE_SIZE,
    MAX_ANNOUNCEMENTS_PER_FRAME,
    MODEL_PATH,
    OBSTACLE_CLASSES,
    TRACKING_IOU_THRESHOLD,
    TRACK_MEMORY_SECONDS,
    USEFUL_OBJECTS,
    VEHICLE_CLASSES,
)


@dataclass
class Detection:
    label: str
    raw_label: str
    confidence: float
    direction: str
    distance: str
    bbox: tuple[int, int, int, int]
    priority: int
    track_id: int | None = None


class VisionDetector:
    """YOLO-based detector that returns annotated frames and guidance messages."""

    def __init__(self, model_path=MODEL_PATH, confidence_threshold=CONFIDENCE_THRESHOLD):
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence_threshold
        self.next_track_id = 1
        self.tracks = {}

    def process_frame(self, frame):
        results = self.model.predict(
            frame,
            conf=self.confidence_threshold,
            imgsz=IMAGE_SIZE,
            agnostic_nms=True,
            verbose=False,
        )

        detections = self._parse_results(results[0], frame)
        detections = self._deduplicate(detections)
        self._assign_track_ids(detections)
        detections.sort(key=lambda item: (item.priority, -item.confidence))

        annotated_frame = frame.copy()
        self._draw_zones(annotated_frame)

        for detection in detections:
            self._draw_detection(annotated_frame, detection)

        messages = self._build_guidance_messages(detections)
        return annotated_frame, detections, messages

    def _parse_results(self, result, frame):
        frame_height, frame_width = frame.shape[:2]
        detections = []

        for box in result.boxes:
            confidence = float(box.conf[0])
            if confidence < self.confidence_threshold:
                continue

            class_id = int(box.cls[0])
            raw_label = self.model.names[class_id]
            if raw_label not in USEFUL_OBJECTS:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            label = DISPLAY_NAMES.get(raw_label, raw_label)
            direction = self._get_direction((x1 + x2) // 2, frame_width)
            distance = self._estimate_distance(y2 - y1, frame_height)
            priority = self._get_priority(raw_label, direction, distance)

            detections.append(
                Detection(
                    label=label,
                    raw_label=raw_label,
                    confidence=confidence,
                    direction=direction,
                    distance=distance,
                    bbox=(x1, y1, x2, y2),
                    priority=priority,
                )
            )

        return detections

    def _deduplicate(self, detections):
        best_by_object_zone = {}

        for detection in detections:
            key = (detection.label, detection.direction)
            current = best_by_object_zone.get(key)
            if current is None or detection.confidence > current.confidence:
                best_by_object_zone[key] = detection

        return list(best_by_object_zone.values())

    def _assign_track_ids(self, detections):
        now = time()
        self.tracks = {
            track_id: track
            for track_id, track in self.tracks.items()
            if now - track["updated_at"] <= TRACK_MEMORY_SECONDS
        }

        for detection in detections:
            best_track_id = None
            best_iou = 0.0

            for track_id, track in self.tracks.items():
                if track["label"] != detection.label:
                    continue

                iou = self._calculate_iou(detection.bbox, track["bbox"])
                if iou > best_iou:
                    best_iou = iou
                    best_track_id = track_id

            if best_track_id is None or best_iou < TRACKING_IOU_THRESHOLD:
                best_track_id = self.next_track_id
                self.next_track_id += 1

            detection.track_id = best_track_id
            self.tracks[best_track_id] = {
                "label": detection.label,
                "bbox": detection.bbox,
                "updated_at": now,
            }

    def _calculate_iou(self, first_box, second_box):
        x1 = max(first_box[0], second_box[0])
        y1 = max(first_box[1], second_box[1])
        x2 = min(first_box[2], second_box[2])
        y2 = min(first_box[3], second_box[3])

        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        first_area = max(0, first_box[2] - first_box[0]) * max(0, first_box[3] - first_box[1])
        second_area = max(0, second_box[2] - second_box[0]) * max(0, second_box[3] - second_box[1])
        union = first_area + second_area - intersection

        if union == 0:
            return 0.0
        return intersection / union

    def _get_direction(self, center_x, frame_width):
        if center_x < frame_width / 3:
            return "left"
        if center_x > 2 * frame_width / 3:
            return "right"
        return "center"

    def _estimate_distance(self, box_height, frame_height):
        height_ratio = box_height / frame_height

        if height_ratio >= 0.55:
            return "very close"
        if height_ratio >= 0.28:
            return "near"
        return "far"

    def _get_priority(self, raw_label, direction, distance):
        if raw_label == "person":
            return 1
        if raw_label in VEHICLE_CLASSES:
            return 2
        if raw_label in OBSTACLE_CLASSES and direction == "center" and distance in {"very close", "near"}:
            return 3
        return 4

    def _build_guidance_messages(self, detections):
        messages = []

        for detection in detections[:MAX_ANNOUNCEMENTS_PER_FRAME]:
            if detection.direction == "center":
                position = "in front of you"
            else:
                position = f"on your {detection.direction}"

            if detection.distance == "very close" and detection.direction == "center":
                messages.append(f"Warning, {detection.label} very close in front of you")
            elif detection.distance == "near" and detection.direction == "center" and detection.priority <= 3:
                messages.append(f"Caution, {detection.label} near in front of you")
            else:
                messages.append(f"{detection.label} {position}")

        return messages

    def _draw_zones(self, frame):
        height, width = frame.shape[:2]
        left_x = width // 3
        right_x = 2 * width // 3

        cv2.line(frame, (left_x, 35), (left_x, height), (90, 90, 90), 1)
        cv2.line(frame, (right_x, 35), (right_x, height), (90, 90, 90), 1)

        zone_labels = [("LEFT", width // 6), ("CENTER", width // 2), ("RIGHT", 5 * width // 6)]
        for label, x in zone_labels:
            cv2.putText(
                frame,
                label,
                (x - 35, height - 16),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (220, 220, 220),
                2,
                cv2.LINE_AA,
            )

    def _draw_detection(self, frame, detection):
        x1, y1, x2, y2 = detection.bbox
        color = self._get_box_color(detection)
        label = (
            f"#{detection.track_id} {detection.label} {detection.confidence:.2f} | "
            f"{detection.direction} | {detection.distance}"
        )

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.rectangle(frame, (x1, max(0, y1 - 30)), (min(frame.shape[1], x1 + 360), y1), color, -1)
        cv2.putText(
            frame,
            label,
            (x1 + 5, max(20, y1 - 9)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.52,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

    def _get_box_color(self, detection):
        if detection.distance == "very close":
            return (0, 0, 255)
        if detection.distance == "near":
            return (0, 165, 255)
        return (0, 180, 0)
