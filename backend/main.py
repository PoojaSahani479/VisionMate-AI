import cv2

from config import CAMERA_INDEX, WINDOW_NAME
from detector import VisionDetector
from voice_assistant import VoiceAssistant


def draw_status_bar(frame, voice_enabled, paused):
    """Show simple keyboard controls and app state on the video feed."""
    status = "PAUSED" if paused else "DETECTING"
    voice = "ON" if voice_enabled else "OFF"
    text = f"VisionMate | {status} | Voice: {voice} | Q: quit | S: voice | P: pause"

    cv2.rectangle(frame, (0, 0), (frame.shape[1], 34), (20, 20, 20), -1)
    cv2.putText(
        frame,
        text,
        (12, 23),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.58,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )


def main():
    detector = VisionDetector()
    voice = VoiceAssistant()

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("Error: Camera could not be opened. Check camera permissions or index.")
        voice.speak("Camera could not be opened.")
        return

    paused = False
    print("VisionMate started. Press Q to quit, S for voice, P to pause.")

    while True:
        success, frame = cap.read()
        if not success:
            print("Error: Could not read frame from camera.")
            voice.speak("Camera error. Unable to read video.")
            break

        if paused:
            display_frame = frame.copy()
            draw_status_bar(display_frame, voice.enabled, paused)
        else:
            display_frame, detections, guidance_messages = detector.process_frame(frame)
            draw_status_bar(display_frame, voice.enabled, paused)

            for message in guidance_messages:
                print(message)
                voice.speak(message)

            if detections:
                summary = ", ".join(
                    f"{item.label} {item.direction} {item.distance}" for item in detections[:3]
                )
                print(f"Detected: {summary}")

        cv2.imshow(WINDOW_NAME, display_frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("s"):
            voice.toggle()
            print(f"Voice {'enabled' if voice.enabled else 'disabled'}.")
        if key == ord("p"):
            paused = not paused
            print("Detection paused." if paused else "Detection resumed.")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
