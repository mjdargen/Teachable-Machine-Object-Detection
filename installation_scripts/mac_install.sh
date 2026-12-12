#!/bin/bash
# Install script for OpenCV & TensorFlow for Mac
# Author: Michael D'Argenio
# mjdargen@gmail.com
#
# Run from the top folder of this repository:
#   bash installation_scripts/mac_install.sh
#
# Needs a Mac with Apple silicon (M1 or newer) running macOS 12 or newer, and
# Python 3.10 - 3.14 from https://www.python.org/downloads/
set -e

echo "This script creates a virtual environment called TMenv and installs OpenCV and TensorFlow into it."
echo "It can take 5-10 minutes depending upon your internet connection."
sleep 5

# TensorFlow no longer supports Macs with Intel processors
if [ "$(uname -m)" != "arm64" ]; then
    echo "TensorFlow needs a Mac with Apple silicon (M1 or newer)."
    exit 1
fi

# make sure Python is a supported version
if ! python3 -c "import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 14) else 1)"; then
    echo "Python 3.10 - 3.14 is required. Install it from https://www.python.org/downloads/"
    exit 1
fi

# set up virtual environment
python3 -m venv TMenv

# install packages in virtual environment
TMenv/bin/python -m pip install --upgrade pip
TMenv/bin/python -m pip install -r ./installation_scripts/requirements.txt

echo "Done!"
echo "To activate your virtual environment, use command 'source TMenv/bin/activate'."
echo "To exit your virtual environment, use command 'deactivate'."
