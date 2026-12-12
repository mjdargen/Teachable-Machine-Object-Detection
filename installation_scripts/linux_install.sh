#!/bin/bash
# Install script for OpenCV & TensorFlow for Linux, including Raspberry Pi
# Author: Michael D'Argenio
# mjdargen@gmail.com
#
# Run from the top folder of this repository:
#   bash installation_scripts/linux_install.sh
#
# Works on Debian/Ubuntu-based systems with Python 3.10 - 3.14, including
# Raspberry Pi OS. On a Raspberry Pi, TensorFlow needs the 64-bit version of
# Raspberry Pi OS (Pi 3, 4, 5, or Zero 2 W).
set -e

echo "This script installs a few system packages, then creates a virtual environment"
echo "called TMenv and installs OpenCV and TensorFlow into it."
echo "It can take 5-20 minutes depending upon your system and internet connection."
sleep 5

# TensorFlow doesn't support 32-bit Raspberry Pi OS
if [ "$(uname -m)" = "armv7l" ] || [ "$(uname -m)" = "armv6l" ]; then
    echo "TensorFlow needs the 64-bit version of Raspberry Pi OS."
    echo "Reinstall with the 64-bit image using Raspberry Pi Imager, then run this again."
    exit 1
fi

# make sure Python is a supported version
if ! python3 -c "import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 14) else 1)"; then
    echo "Python 3.10 - 3.14 is required. Your system's Python 3 is: $(python3 --version)"
    exit 1
fi

# system packages: virtual environments, text-to-speech, and OpenCV's display
sudo apt-get --assume-yes update
sudo apt-get --assume-yes install python3-venv python3-pip libespeak-ng1 libgl1

# set up virtual environment
python3 -m venv TMenv

# install packages in virtual environment
TMenv/bin/python -m pip install --upgrade pip
TMenv/bin/python -m pip install -r ./installation_scripts/requirements.txt

# if the video window gives an error similar to the following:
#   X Error: BadDrawable (invalid Pixmap or Window parameter) 9
# run this command, then log out and back in:
#   sudo sh -c 'echo "QT_X11_NO_MITSHM=1" >> /etc/environment'

echo "Done!"
echo "To activate your virtual environment, use command 'source TMenv/bin/activate'."
echo "To exit your virtual environment, use command 'deactivate'."
