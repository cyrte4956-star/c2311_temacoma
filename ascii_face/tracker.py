import math
import time
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from PySide6.QtCore import QThread, Signal

import background

MODEL = Path(__file__).with_name("face_landmarker.task")
URL = ("https://storage.googleapis.com/mediapipe-models/face_landmarker/"
       "face_landmarker/float16/1/face_landmarker.task")
SEG_MODEL = Path(__file__).with_name("selfie_segmenter.tflite")
SEG_URL = ("https://storage.googleapis.com/mediapipe-models/image_segmenter/"
           "selfie_segmenter/float16/latest/selfie_segmenter.tflite")


def download(url, path):
    if not path.exists():
        tmp = path.with_suffix(".part")
        with urllib.request.urlopen(url, timeout=30) as response:
            tmp.write_bytes(response.read())
        tmp.replace(path)


class Tracker(QThread):
    failed = Signal(str)
    status = Signal(str)

    def __init__(self, camera):
        super().__init__()
        self.camera = camera
        self.latest = None  # (кадр RGB, параметры или None, FPS)

    def run(self):
        cap = segmenter = None
        try:
            self.status.emit("Загружаю модели и фон…")
            download(URL, MODEL)
            photo = None
            self.status.emit("Открываю камеру…")
            cap = cv2.VideoCapture(self.camera, cv2.CAP_MSMF)
            if not cap.isOpened():
                cap = cv2.VideoCapture(self.camera, cv2.CAP_DSHOW)
            if not cap.isOpened():
                raise RuntimeError("Камера недоступна. Закройте другие программы и "
                                   "проверьте разрешения Windows.")
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            vision = mp.tasks.vision
            if background.PHOTO.exists():
                download(SEG_URL, SEG_MODEL)
                segmenter = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
                    base_options=mp.tasks.BaseOptions(model_asset_buffer=SEG_MODEL.read_bytes()),
                    running_mode=vision.RunningMode.VIDEO,
                    output_confidence_masks=True))
            options = vision.FaceLandmarkerOptions(
                # буфер вместо пути: работает и с русскими буквами в папке
                base_options=mp.tasks.BaseOptions(model_asset_buffer=MODEL.read_bytes()),
                running_mode=vision.RunningMode.VIDEO,
                num_faces=1,
                output_face_blendshapes=True,
                output_facial_transformation_matrixes=True)
            with vision.FaceLandmarker.create_from_options(options) as landmarker:
                self.status.emit("Камера работает")
                last, fps, stamp, misses = time.perf_counter(), 0.0, 0, 0
                while not self.isInterruptionRequested():
                    ok, frame = cap.read()
                    if not ok:
                        misses += 1
                        if misses > 30:
                            raise RuntimeError("Камера перестала отдавать кадры.")
                        self.msleep(30)
                        continue
                    misses = 0
                    rgb = cv2.cvtColor(cv2.flip(frame, 1), cv2.COLOR_BGR2RGB)
                    stamp = max(stamp + 1, int(time.perf_counter() * 1000))
                    picture = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                    result = landmarker.detect_for_video(picture, stamp)
                    shown = rgb
                    if segmenter:
                        h, w = rgb.shape[:2]
                        if photo is None or photo.shape != rgb.shape:
                            photo = background.load(w, h)
                        if photo is not None:
                            found = segmenter.segment_for_video(picture, stamp)
                            mask = np.squeeze(found.confidence_masks[0].numpy_view())
                            mask = cv2.GaussianBlur(mask, (7, 7), 0)[..., None]
                            shown = (rgb * mask + photo * (1 - mask)).astype(np.uint8)
                    now = time.perf_counter()
                    fps = 0.9 * fps + 0.1 / max(now - last, 1e-3)
                    last = now
                    self.latest = (shown, self.parse(result), fps)
        except Exception as error:
            self.failed.emit(str(error))
        finally:
            if segmenter:
                segmenter.close()
            if cap is not None:
                cap.release()

    @staticmethod
    def parse(result):
        if not result.face_blendshapes or not result.facial_transformation_matrixes:
            return None
        b = {c.category_name: c.score for c in result.face_blendshapes[0]}
        r = np.array(result.facial_transformation_matrixes[0])[:3, :3]
        r = r / np.linalg.norm(r, axis=0)

        def both(name):
            return (b.get(name + "Left", 0) + b.get(name + "Right", 0)) / 2

        # кадр зеркальный: Left модели = правая сторона экрана
        return {
            "gx": (b.get("eyeLookOutLeft", 0) + b.get("eyeLookInRight", 0)
                   - b.get("eyeLookInLeft", 0) - b.get("eyeLookOutRight", 0)) / 2,
            "gy": both("eyeLookDown") - both("eyeLookUp"),
            "blink_r": b.get("eyeBlinkLeft", 0),
            "blink_l": b.get("eyeBlinkRight", 0),
            "jaw": b.get("jawOpen", 0),
            "smile": both("mouthSmile"),
            "pucker": b.get("mouthPucker", 0),
            "brow": b.get("browInnerUp", 0) - both("browDown"),
            "yaw": math.atan2(r[0, 2], r[2, 2]),
            "pitch": math.asin(float(np.clip(r[1, 2], -1, 1))),
            "roll": math.atan2(r[1, 0], r[0, 0]),
        }