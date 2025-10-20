#!/bin/bash

# Start VNC server
export DISPLAY=:1
vncserver :1 -geometry 1024x768 -depth 24 -SecurityTypes None &
sleep 3

# Start the surveillance GUI
python surveillance_gui.py
