# Teachable Machine Object Detection

This project uses a machine learning model that I created in Teachable Machine to help classify images from a webcam in real-time. The program is written in Python and uses OpenCV and TensorFlow. It runs on Windows, Mac, Linux, and Raspberry Pi. For more information about how I created the project and to learn how to create an object detection project yourself, you can view a demo video and read my Instructables detailing the project at the links below:

- Video demo: https://youtu.be/ECFZkKfeL2A
- Instructables: https://www.instructables.com/id/Easy-Machine-Learning-Object-Detection-With-Teacha
- Instructables (Raspberry Pi version): https://www.instructables.com/id/La-Croix-Flavor-Detector-Easy-Object-Detection-on-/
- Hackster: https://www.hackster.io/mjdargen/easy-object-detection-with-teachable-machine-python-d4063b

## Installation

You need **Python 3.10 - 3.14** from https://www.python.org/downloads/ (on Windows, check "Add python.exe to PATH" in the installer).

Download this repository, either with the green "Code" button > "Download ZIP" or with git:

```
git clone https://github.com/mjdargen/Teachable-Machine-Object-Detection.git
cd Teachable-Machine-Object-Detection
```

From that top folder, run the installation script for your system. It creates a virtual environment called `TMenv` and installs everything into it.

- Windows: `installation_scripts\windows_install.bat`
- Mac: `bash installation_scripts/mac_install.sh`
- Linux and Raspberry Pi: `bash installation_scripts/linux_install.sh`

**Mac:** TensorFlow needs a Mac with Apple silicon (M1 or newer) running macOS 12 or newer.

**Raspberry Pi:** TensorFlow needs the **64-bit** version of Raspberry Pi OS, so you'll need a Pi 3, 4, 5, or Zero 2 W. A Pi 4 or 5 is recommended. A USB webcam is the easiest camera to use. The Raspberry Pi Camera Module may need extra setup before OpenCV can see it.

## Running

Activate the virtual environment, then run one of the programs:

```
# Windows
.\TMenv\Scripts\activate
# Mac, Linux, and Raspberry Pi
source TMenv/bin/activate

python tm_obj_det.py     # your Teachable Machine model (the demo detects La Croix flavors)
python yolo_obj_det.py   # detects 80 common objects with a pre-trained YOLO model
```

To stop either program, press `q` or close the video window.

The first time you run `yolo_obj_det.py`, it downloads the YOLO model (about 260 MB) into a `yolo_model` folder. On a Raspberry Pi, change `MODEL` at the top of the file to `"yolov4-tiny"`: it's a 25 MB download and runs much faster.

To use your own model, export it from Teachable Machine as **Tensorflow > Keras**, unzip it, and replace `keras_model.h5` and `labels.txt` in the `la_croix_model` folder (or change `model_path` and `labels_path` in `tm_obj_det.py`).

<a href="https://www.buymeacoffee.com/mjdargen" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/default-orange.png" alt="Buy Me A Coffee" height="41" width="174"></a>
