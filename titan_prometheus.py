from collections import defaultdict, deque
import cv2
import numpy as np


class VisionTrackerModule:
    def __init__(self, model_path: str = "yolo11n.pt", conf: float = 0.25, imgsz: int = 640, trail_len: int = 25):
        self.model_path = model_path
        self.conf = conf
        self.imgsz = imgsz
        self.trail_len = trail_len
        self._model = None
        self.tracks = defaultdict(lambda: deque(maxlen=self.trail_len))

    def _load_model(self):
        # Carga perezosa (lazy) para no frenar el arranque general de la app
        if self._model is None:
            from ultralytics import YOLO
            self._model = YOLO(self.model_path)
        return self._model

    def process_frame(self, frame: np.ndarray, persist: bool = True):
        model = self._load_model()
        results = model.track(frame, conf=self.conf, imgsz=self.imgsz, persist=persist, verbose=False)
        annotated = frame.copy()
        summary = {}

        if results and results[0].boxes is not None and results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            ids = results[0].boxes.id.int().cpu().tolist()
            cls_ids = results[0].boxes.cls.int().cpu().tolist()
            names = results[0].names

            for box, track_id, cls_id in zip(boxes, ids, cls_ids):
                x1, y1, x2, y2 = map(int, box)
                label_name = names.get(cls_id, str(cls_id))
                summary[label_name] = summary.get(label_name, 0) + 1

                cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
                self.tracks[track_id].append((cx, cy))

                cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 200, 255), 2)
                cv2.putText(
                    annotated,
                    f"{label_name}:{track_id}",
                    (x1, max(20, y1 - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 200, 255),
                    2,
                )

                pts = list(self.tracks[track_id])
                for i in range(1, len(pts)):
                    cv2.line(annotated, pts[i - 1], pts[i], (255, 100, 100), 2)

        return annotated, summary
