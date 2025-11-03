# Voice and Gesture-Based Control System

A Python application that uses hand gestures and voice commands to control system volume, brightness, mouse cursor, and window management.

## Features

- **Volume/Brightness Control**: Use thumb-index finger distance to adjust volume (vertical) or brightness (horizontal)
- **Mouse Control**: Control cursor with middle finger, click by bringing thumb and index finger together
- **Window Management**: Maximize windows with open hand gesture, minimize with thumb-pinky touch
- **Voice Commands**: Switch between modes using voice commands

## Requirements

- Python 3.7+
- Webcam
- Microphone
- Windows OS (for audio and brightness control)

## Installation

1. Clone or download the project files
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python final.py
```

2. **Voice Commands** (Press 'v' to activate):
   - "volume mode" - Switch to Volume/Brightness Mode
   - "mouse mode" - Switch to Mouse Mode  
   - "max mode" - Switch to Maximize Mode

3. **Gesture Controls**:
   - **Volume/Brightness Mode**: Move thumb and index finger apart/together
   - **Mouse Mode**: Move cursor with middle finger, click with thumb-index pinch
   - **Maximize Mode**: Open all fingers to maximize, thumb-pinky touch to minimize

4. Press **ESC** to exit

## Controls

- **v**: Activate voice command listening
- **ESC**: Exit application

## Dependencies

See `requirements.txt` for complete list of required packages.