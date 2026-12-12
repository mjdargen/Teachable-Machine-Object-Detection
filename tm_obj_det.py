# Easy Machine Learning & Object Detection with Teachable Machine
#
# Michael D'Argenio
# mjdargen@gmail.com
# https://dargen.io
# https://github.com/mjdargen
# Created: February 6, 2020
# Last Modified: December 12, 2026
#
# This program uses Tensorflow and OpenCV to detect objects in the video
# captured from your webcam. This program is meant to be used with machine
# learning models generated with Teachable Machine.
#
# Teachable Machine is a great machine learning model trainer and generator
# created by Google. You can use Teachable Machine to create models to detect
# objects in images, sounds in audio, or poses in images. For more info, go to:
# https://teachablemachine.withgoogle.com/
#
# For this project, you will be generating a image object detection model. Go
# to the website, click "Get Started" then go to "Image Project". Follow the
# steps to create a model. Export the model as a "Tensorflow->Keras" model.
#
# To run this code in your environment, you will need to:
#   * Install Python 3.10 - 3.14 & library dependencies
#       * Run the installation script for your system (see README.md)
#   * Export your teachable machine tensorflow keras model and unzip it.
#       * You need both the .h5 file and labels.txt
#   * Update model_path to point to location of your keras model
#   * Update labels_path to point to location of your labels.txt
#   * Adjust width and height of your webcam for your system
#       * Adjust frameWidth with your video feed width in pixels
#       * Adjust frameHeight with your video feed height in pixels
#       * Raspberry Pi Camera v1.3 works well with 1024x768
#   * Set your confidence threshold
#       * conf_threshold by default is 90
#   * If video does not show up properly, use the matplotlib implementation
#       * Uncomment "import matplotlib...."
#       * Comment out "cv2.imshow" and "cv2.waitKey" lines
#       * Uncomment plt lines of code below
#   * Run "python tm_obj_det.py" with your virtual environment activated

import logging
import math
import multiprocessing
import os
import sys

# hide TensorFlow's startup messages (they're notices, not errors)
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
# turn off TensorFlow's oneDNN option: it makes this small model run much
# slower, and it prints a notice at startup
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
logging.getLogger("tensorflow").setLevel(logging.ERROR)

import cv2
import numpy as np
import pyttsx3

# use matplotlib if cv2.imshow() doesn't work
# import matplotlib.pyplot as plt

DIR_PATH = os.path.dirname(os.path.realpath(__file__))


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
        msg = speakQ.get()
        # clear out msg queue to get most recent msg
        while not speakQ.empty():
            msg = speakQ.get()
        # if most recent msg is different from previous msg
        # and if it's not "Background"
        if msg != last_msg and msg != "Background":
            last_msg = msg
            # text-to-speech say class name from labels.txt
            say(msg)
        if msg == "Background":
            last_msg = ""


def main():

    # read .txt file to get labels
    labels_path = f"{DIR_PATH}/la_croix_model/labels.txt"
    # open input file label.txt
    labelsfile = open(labels_path, "r")

    # initialize classes and read in lines until there are no more
    classes = []
    line = labelsfile.readline()
    while line:
        # retrieve just class name and append to classes
        classes.append(line.split(" ", 1)[1].rstrip())
        line = labelsfile.readline()
    # close label file
    labelsfile.close()

    # load the teachable machine model
    # Teachable Machine models are Keras 2 models. tf_keras loads them; the
    # Keras 3 that comes with newer versions of TensorFlow can't. It's imported
    # here instead of at the top so the speech process doesn't load it too.
    import tf_keras

    model_path = f"{DIR_PATH}/la_croix_model/keras_model.h5"
    model = tf_keras.models.load_model(model_path, compile=False)

    # initialize webcam video object
    cap = cv2.VideoCapture(0)

    # width & height of webcam video in pixels -> adjust to your size
    # adjust values if you see black bars on the sides of capture window
    frameWidth = 1280
    frameHeight = 720

    # set width and height in pixels
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, frameWidth)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, frameHeight)
    # enable auto gain
    cap.set(cv2.CAP_PROP_GAIN, 0)

    # creating a queue to share data to speech process
    speakQ = multiprocessing.Queue()

    # creating speech process to not hang processor
    p1 = multiprocessing.Process(target=speak, args=(speakQ,), daemon=True)

    # starting process 1 - speech
    p1.start()

    # becomes True once the video window has appeared
    window_shown = False

    # keeps program running until "q" is pressed, the window is closed, or ctrl+c
    while True:
        # key pressed in the video window this frame (-1 means none)
        key = -1

        # disable scientific notation for clarity
        np.set_printoptions(suppress=True)

        # Create the array of the right shape to feed into the keras model.
        # We are inputting 1x 224x224 pixel RGB image.
        data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)

        # capture image
        check, frame = cap.read()
        if not check:
            print("Couldn't read from the webcam. Is it connected and not in use?")
            break
        # mirror image - mirrored by default in Teachable Machine
        # depending upon your computer/webcam, you may have to flip the video
        # frame = cv2.flip(frame, 1)

        # crop to square for use with TM model
        margin = int(((frameWidth - frameHeight) / 2))
        square_frame = frame[0:frameHeight, margin : margin + frameHeight]
        # resize to 224x224 for use with TM model
        resized_img = cv2.resize(square_frame, (224, 224))
        # convert image color to go to model
        model_img = cv2.cvtColor(resized_img, cv2.COLOR_BGR2RGB)

        # turn the image into a numpy array
        image_array = np.asarray(model_img)
        # normalize the image
        normalized_image_array = (image_array.astype(np.float32) / 127.0) - 1
        # load the image into the array
        data[0] = normalized_image_array

        # run the prediction
        # verbose=0 stops a progress bar from printing on every frame
        predictions = model.predict(data, verbose=0)

        # confidence threshold is 90%.
        conf_threshold = 90
        confidence = []
        conf_label = ""
        threshold_class = ""
        # create blach border at bottom for labels
        per_line = 2  # number of classes per line of text
        bordered_frame = cv2.copyMakeBorder(
            square_frame,
            top=0,
            bottom=30 + 15 * math.ceil(len(classes) / per_line),
            left=0,
            right=0,
            borderType=cv2.BORDER_CONSTANT,
            value=[0, 0, 0],
        )
        # for each one of the classes
        for i in range(0, len(classes)):
            # scale prediction confidence to % and apppend to 1-D list
            confidence.append(int(predictions[0][i] * 100))
            # put text per line based on number of classes per line
            if i != 0 and not i % per_line:
                cv2.putText(
                    img=bordered_frame,
                    text=conf_label,
                    org=(int(0), int(frameHeight + 25 + 15 * math.ceil(i / per_line))),
                    fontFace=cv2.FONT_HERSHEY_SIMPLEX,
                    fontScale=0.5,
                    color=(255, 255, 255),
                )
                conf_label = ""
            # append classes and confidences to text for label
            conf_label += classes[i] + ": " + str(confidence[i]) + "%; "
            # prints last line
            if i == (len(classes) - 1):
                cv2.putText(
                    img=bordered_frame,
                    text=conf_label,
                    org=(int(0), int(frameHeight + 25 + 15 * math.ceil((i + 1) / per_line))),
                    fontFace=cv2.FONT_HERSHEY_SIMPLEX,
                    fontScale=0.5,
                    color=(255, 255, 255),
                )
                conf_label = ""
            # if above confidence threshold, send to queue
            if confidence[i] > conf_threshold:
                speakQ.put(classes[i])
                threshold_class = classes[i]
        # add label class above confidence threshold
        cv2.putText(
            img=bordered_frame,
            text=threshold_class,
            org=(int(0), int(frameHeight + 20)),
            fontFace=cv2.FONT_HERSHEY_SIMPLEX,
            fontScale=0.75,
            color=(255, 255, 255),
        )

        # original video feed implementation
        cv2.imshow("Capturing", bordered_frame)
        key = cv2.waitKey(10)

        # # if the above implementation doesn't work properly
        # # comment out two lines above and use the lines below
        # # will also need to import matplotlib at the top
        # plt_frame = cv2.cvtColor(bordered_frame, cv2.COLOR_BGR2RGB)
        # plt.imshow(plt_frame)
        # plt.draw()
        # plt.pause(.001)

        # stop if "q" is pressed or the video window is closed
        if key & 0xFF == ord("q"):
            break
        visible = cv2.getWindowProperty("Capturing", cv2.WND_PROP_VISIBLE) >= 1
        if visible:
            window_shown = True
        elif window_shown:
            break

    # clean up: release webcam, close window, terminate process 1
    cap.release()
    cv2.destroyAllWindows()
    p1.terminate()


if __name__ == "__main__":
    main()
