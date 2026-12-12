@ECHO OFF
:: Install script for OpenCV & TensorFlow for Windows
:: Author: Michael D'Argenio
:: mjdargen@gmail.com
::
:: Run from the top folder of this repository:
::   installation_scripts\windows_install.bat
::
:: Needs Python 3.10 - 3.14 from https://www.python.org/downloads/
:: (check "Add python.exe to PATH" in the installer).

ECHO This script creates a virtual environment called TMenv and installs OpenCV and TensorFlow into it.
ECHO It can take 5-10 minutes depending upon your internet connection.
timeout /t 5

:: make sure Python is a supported version
python -c "import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 14) else 1)"
IF ERRORLEVEL 1 (
    ECHO Python 3.10 - 3.14 is required. Install it from https://www.python.org/downloads/
    EXIT /B 1
)

:: set up virtual environment
python -m venv TMenv

:: install packages in virtual environment
.\TMenv\Scripts\python -m pip install --upgrade pip
.\TMenv\Scripts\python -m pip install -r .\installation_scripts\requirements.txt
IF ERRORLEVEL 1 (
    ECHO.
    ECHO Installation failed. If the error mentions a path that is too long, turn on
    ECHO long paths: https://pip.pypa.io/warnings/enable-long-paths
    EXIT /B 1
)

ECHO Done!
ECHO To activate your virtual environment, use command '.\TMenv\Scripts\activate'.
ECHO To exit your virtual environment, use command 'deactivate'.
