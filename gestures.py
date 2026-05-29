import math

import cv2
import mediapipe as mp

from config import HEIGHT, WIDTH


class HandController:
    def __init__(self):
        self.hand_pos = None
        self.control_pos = None
        self.gesture = None
        self.smooth_pos = None
        self.smooth_control_pos = None
        self.lost_frames = 0
        self.max_lost_frames = 15
        self.raw_gesture = None
        self.raw_gesture_count = 0

        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )

    def reset_hands(self):
        self.hands.close()
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )

    def update(self):
        success, frame = self.cap.read()
        if not success:
            self.hand_pos = None
            self.control_pos = None
            self.gesture = None
            return

        frame = cv2.flip(frame, 1)
        cv2.imshow("camera", frame)
        cv2.waitKey(1)

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_rgb.flags.writeable = False
        results = self.hands.process(frame_rgb)

        if not results.multi_hand_landmarks:
            self.lost_frames += 1
            if self.lost_frames > 60:
                self.reset_hands()
                self.lost_frames = 0
            if self.lost_frames > self.max_lost_frames:
                self.hand_pos = None
                self.control_pos = None
                self.gesture = None
                self.raw_gesture = None
                self.raw_gesture_count = 0
            return

        self.lost_frames = 0
        landmarks = results.multi_hand_landmarks[0].landmark

        palm_points = [landmarks[0], landmarks[5], landmarks[9], landmarks[13], landmarks[17]]
        avg_x = sum(point.x for point in palm_points) / len(palm_points)
        avg_y = sum(point.y for point in palm_points) / len(palm_points)

        hand_pos = (int(avg_x * WIDTH), int(avg_y * HEIGHT))
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        control_pos = (
            int((index_tip.x + middle_tip.x) * 0.5 * WIDTH),
            int((index_tip.y + middle_tip.y) * 0.5 * HEIGHT),
        )

        self.hand_pos = self._smooth_point(self.smooth_pos, hand_pos, 0.68)
        self.smooth_pos = self.hand_pos

        self.control_pos = self._smooth_point(self.smooth_control_pos, control_pos, 0.58)
        self.smooth_control_pos = self.control_pos

        self._update_stable_gesture(self.detect_gesture(landmarks))

    def _update_stable_gesture(self, new_gesture):
        if new_gesture == self.raw_gesture:
            self.raw_gesture_count += 1
        else:
            self.raw_gesture = new_gesture
            self.raw_gesture_count = 1

        if new_gesture in ("unknown", None):
            if self.raw_gesture_count >= 4:
                self.gesture = new_gesture
            return

        required_frames = 2 if new_gesture == "control" else 4
        if self.raw_gesture_count >= required_frames:
            self.gesture = new_gesture

    def _smooth_point(self, old_point, new_point, keep_old):
        if old_point is None:
            return new_point

        old_x, old_y = old_point
        new_x, new_y = new_point
        return (
            int(old_x * keep_old + new_x * (1 - keep_old)),
            int(old_y * keep_old + new_y * (1 - keep_old)),
        )

    def detect_gesture(self, landmarks):
        margin = 0.03

        index_up = landmarks[8].y < landmarks[6].y - margin
        middle_up = landmarks[12].y < landmarks[10].y - margin
        ring_up = landmarks[16].y < landmarks[14].y - margin
        pinky_up = landmarks[20].y < landmarks[18].y - margin

        palm_points = [landmarks[0], landmarks[5], landmarks[9], landmarks[13], landmarks[17]]
        palm_x = sum(point.x for point in palm_points) / len(palm_points)
        palm_y = sum(point.y for point in palm_points) / len(palm_points)
        thumb_tip = landmarks[4]
        thumb_extended = math.hypot(thumb_tip.x - palm_x, thumb_tip.y - palm_y) > 0.16

        def dist_to_palm(point):
            dx = point.x - palm_x
            dy = point.y - palm_y
            return math.sqrt(dx * dx + dy * dy)

        finger_dists = [
            dist_to_palm(landmarks[8]),
            dist_to_palm(landmarks[12]),
            dist_to_palm(landmarks[16]),
            dist_to_palm(landmarks[20]),
        ]

        if thumb_extended and not index_up and not middle_up and not ring_up and not pinky_up:
            return "thumb"

        if all(distance < 0.12 for distance in finger_dists):
            return "fist"

        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        tip_dx = index_tip.x - middle_tip.x
        tip_dy = index_tip.y - middle_tip.y
        tip_distance = math.sqrt(tip_dx * tip_dx + tip_dy * tip_dy)

        two_fingers_up = index_up and middle_up and not ring_up and not pinky_up
        if two_fingers_up and tip_distance < 0.06:
            return "control"
        if two_fingers_up and tip_distance > 0.10:
            return "two"
        if index_up and not middle_up and not ring_up and not pinky_up:
            return "one"
        if index_up and middle_up and ring_up and not pinky_up:
            return "three"
        if index_up and middle_up and ring_up and pinky_up:
            return "open"

        return "unknown"

    def get_position(self):
        return self.hand_pos

    def get_control_position(self):
        return self.control_pos

    def get_gesture(self):
        return self.gesture

    def release(self):
        self.cap.release()
        self.hands.close()
        cv2.destroyAllWindows()
