# OpenCV Common Object Detection
#
# Michael D'Argenio
# mjdargen@gmail.com
# https://dargen.io
# https://github.com/mjdargen
# Created: February 6, 2020
# Last Modified: December 12, 2026
#
# Detects 80 kinds of common objects (people, cars, cups, phones, ...) in your
# webcam video using a pre-trained YOLO model and OpenCV, and says their names
# out loud. Based on Arun Ponnusamy's YOLO object detection with OpenCV:
# https://www.arunponnusamy.com/yolo-object-detection-opencv-python.html
# https://github.com/arunponnusamy/object-detection-opencv/
#
# The first time you run it, it downloads the YOLO model files into the
# yolo_model folder. After that it works offline.

import multiprocessing
import os
import sys
import urllib.request

import cv2
import numpy as np
import pyttsx3

DIR_PATH = os.path.dirname(os.path.realpath(__file__))

# which YOLO model to use:
#   "yolov4"      - more accurate, but a ~260 MB download and slower
#   "yolov4-tiny" - less accurate, but a ~25 MB download and much faster
#                   (best choice for a Raspberry Pi)
MODEL = "yolov4"
# minimum confidence (0-1) to label an object
CONF_THRESHOLD = 0.5
# how much two boxes can overlap before the weaker one is dropped (0-1)
NMS_THRESHOLD = 0.3

MODEL_DIR = os.path.join(DIR_PATH, "yolo_model")
DARKNET = "https://github.com/AlexeyAB/darknet"
MODEL_URLS = {
    "yolov4": (
        "https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov4.cfg",
        f"{DARKNET}/releases/download/darknet_yolo_v3_optimal/yolov4.weights",
    ),
    "yolov4-tiny": (
        "https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov4-tiny.cfg",
        f"{DARKNET}/releases/download/darknet_yolo_v4_pre/yolov4-tiny.weights",
    ),
}
NAMES_URL = "https://raw.githubusercontent.com/AlexeyAB/darknet/master/data/coco.names"


# downloads a file once, then reuses it on later runs
def download(url, path):
    if not os.path.exists(path):
        print(f"Downloading {os.path.basename(path)} (only happens once)...")
        urllib.request.urlretrieve(url, path + ".part")
        os.replace(path + ".part", path)
    return path


# loads the YOLO model and the names of the 80 objects it knows
def load_model():
    os.makedirs(MODEL_DIR, exist_ok=True)
    cfg_url, weights_url = MODEL_URLS[MODEL]
    cfg = download(cfg_url, os.path.join(MODEL_DIR, f"{MODEL}.cfg"))
    weights = download(weights_url, os.path.join(MODEL_DIR, f"{MODEL}.weights"))
    names = download(NAMES_URL, os.path.join(MODEL_DIR, "coco.names"))
    with open(names) as f:
        labels = [line.strip() for line in f if line.strip()]
    model = cv2.dnn.DetectionModel(weights, cfg)
    model.setInputParams(size=(416, 416), scale=1 / 255, swapRB=True)
    return model, labels


# sets up text-to-speech and returns a function that says text out loud
# and waits until it's finished
def make_voice():
    if sys.platform == "win32":
        # pyttsx3 goes silent after its first phrase on Windows, so use the
        # Windows voice directly (comtypes is installed along with pyttsx3)
        import comtypes.client

        voice = comtypes.client.CreateObject("SAPI.SpVoice")
        # can adjust volume if you'd like (0 to 100)
        voice.Volume = 100
        return voice.Speak
    engine = pyttsx3.init()
    # can adjust volume if you'd like (0.0 to 1.0)
    engine.setProperty("volume", 1.0)

    def say(text):
        engine.say(text)
        engine.runAndWait()

    return say


# this process is purely for text-to-speech so it doesn't hang processor
def speak(
    speakQ,
):
    # initialize text-to-speech
    say = make_voice()

    # initialize last_msg to be empty
    last_msg = ""
    # keeps program running forever until ctrl+c or window is closed
    while True:
        # wait for the next frame's list of objects
        msg = speakQ.get()
        # clear out msg queue to get most recent msg
        while not speakQ.empty():
            msg = speakQ.get()
        # only speak when the objects in view change, so it doesn't repeat
        if msg != last_msg:
            last_msg = msg
            if msg:
                say(msg)


def main():

    # load the YOLO model
    model, labels = load_model()

    # instantiate video capture object
    cap = cv2.VideoCapture(0)
    # creating a queue to share data to speech process
    speakQ = multiprocessing.Queue()
    # creating speech process to not hang processor
    p1 = multiprocessing.Process(target=speak, args=(speakQ,), daemon=True)
    # starting process 1 - speech
    p1.start()

    # keeps program running until "q" is pressed, the window is closed, or ctrl+c
    while True:
        # capture image
        check, img = cap.read()
        if not check:
            print("Couldn't read from the webcam. Is it connected and not in use?")
            break
        # use YOLO model to find objects
        class_ids, scores, boxes = model.detect(img, CONF_THRESHOLD, NMS_THRESHOLD)
        found = [labels[i] for i in np.array(class_ids).flatten()]
        # draw a box and label around each object
        for label, score, (x, y, w, h) in zip(found, np.array(scores).flatten(), boxes):
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(img, f"{label} {score:.0%}", (x, max(y - 8, 15)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        # send this frame's objects to the speech process as one message,
        # each name once, most confident first (e.g. "person, cup, cell phone")
        speakQ.put(", ".join(dict.fromkeys(found)))
        # display and wait 10ms
        cv2.imshow("my webcam", img)
        # stop if "q" is pressed or the window is closed
        if cv2.waitKey(10) & 0xFF == ord("q"):
            break
        if cv2.getWindowProperty("my webcam", cv2.WND_PROP_VISIBLE) < 1:
            break

    # clean up
    cap.release()
    p1.terminate()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
