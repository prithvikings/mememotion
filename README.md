# MemeMotion

**Turn your gestures into memes.**

MemeMotion is a real-time, webcam-based gesture recognition application that detects hand movements, body poses, and facial landmarks, then responds by displaying matching meme images and GIFs on your screen.

Built with **Python, OpenCV, and MediaPipe**, it combines computer vision, gesture recognition, and lightweight animation into an interactive experience.

## Features

- **Real-time hand tracking** — detects up to two hands using MediaPipe.
- **Body pose detection** — tracks body landmarks to recognize pose-based gestures.
- **Face landmark detection** — uses facial landmarks and blendshape output for face-related gesture logic.
- **Basic hand gestures** — recognizes five common hand gestures.
- **Complex gestures** — combines hand, pose, and face information to recognize multi-part gestures.
- **Meme effects** — displays an image or animated GIF when a gesture is recognized.
- **Gesture stabilization** — uses frame history to reduce accidental triggers from noisy detections.
- **Cooldown handling** — prevents the same gesture from repeatedly triggering an effect too quickly.
- **Fullscreen webcam view** — shows the camera feed, detection status, active gesture, and current effect.
- **Modular architecture** — separates camera handling, vision detection, gesture logic, action handling, and effect rendering.

## Gesture Library

### Basic gestures

| Gesture | Description | Effect |
|---|---|---|
| Open Palm | Show an open hand | Surprise meme |
| Fist | Close your hand into a fist | Angry meme |
| Thumbs Up | Raise your thumb | Approval meme |
| Victory | Make a V sign | Celebration meme |
| Pointing | Extend your index finger | Pointing meme |

### Complex gestures

| Gesture | Description | Effect |
|---|---|---|
| Both Hands Raised | Raise both hands above your shoulders | Hands Raised meme |
| Joined Hands | Bring both hands close together | Joined Hands GIF |
| Covering Nose | Move a hand close to your nose | Covering Nose meme |
| Finger Near Mouth | Move a fingertip close to your mouth | Finger Near Mouth GIF |
| Tongue Out | Experimental face blendshape detection | Tongue Out GIF |

> **Note:** Tongue Out is experimental. It depends on the face model providing a `tongueOut` blendshape category, which may not be available in the standard MediaPipe model. Detection may therefore not work reliably.

## Demo

The application opens a fullscreen webcam window. It displays the detected hand count, pose and face status, current basic gesture, active complex gestures, and the latest triggered action. When a gesture is recognized, its associated meme image or GIF is rendered over the camera feed.

<!-- Add a demo GIF or screenshot here -->
<!-- Example: ![MemeMotion Demo](assets/demo.gif) -->

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| OpenCV | Webcam access, frame processing, and display |
| MediaPipe Tasks | Hand, pose, and face landmark detection |
| NumPy | Numerical processing |
| pytest | Automated tests |

## Project Structure

```text
mememotion/
├── assets/
│   └── memes/                 # Meme images and animated GIFs
├── models/
│   ├── face_landmarker.task   # MediaPipe face model
│   ├── hand_landmarker.task   # MediaPipe hand model
│   └── pose_landmarker_lite.task
├── src/
│   ├── camera/
│   │   └── camera_manager.py  # Webcam initialization and capture
│   ├── core/
│   │   ├── action_controller.py
│   │   └── effect_manager.py  # Gesture actions and effect coordination
│   ├── effects/
│   │   ├── animation_engine.py
│   │   ├── effect_registry.py
│   │   └── meme_renderer.py
│   ├── gestures/
│   │   ├── complex_gesture_engine.py
│   │   ├── complex_gesture_rules.py
│   │   ├── gesture_classifier.py
│   │   ├── gesture_engine.py
│   │   └── gesture_rules.py
│   ├── vision/
│   │   ├── face_detector.py
│   │   ├── hand_detector.py
│   │   ├── pose_detector.py
│   │   └── vision_manager.py
│   └── utils/
├── tests/
│   ├── test_action_controller.py
│   └── test_complex_vision.py
├── main.py                    # Application entry point
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

Before running MemeMotion, make sure you have:

- Python **3.10 or a compatible version** supported by the pinned dependencies.
- A working webcam.
- A Windows, macOS, or Linux environment with a graphical display.
- Git installed.

The application uses local MediaPipe task model files stored in the `models/` directory. These files are included in this repository.

### 1. Clone the repository

```bash
git clone https://github.com/prithvikings/mememotion.git
cd mememotion
```

### 2. Create a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run MemeMotion

```bash
python main.py
```

The application will initialize the webcam and the MediaPipe detectors, then open the fullscreen gesture interface.

Press **Q** while the webcam window is focused to exit.

## Running Tests

Run the automated test suite from the project root:

```bash
pytest
```

To run a specific test module:

```bash
pytest tests/test_action_controller.py
```

The `tests/test_complex_vision.py` module is also a webcam-based visual testing script for complex gesture detection. Run it separately when you want to test the live camera pipeline:

```bash
python -m tests.test_complex_vision
```

A working webcam and graphical display are required for this live test.

## How It Works

MemeMotion processes each webcam frame through a sequence of independent stages:

1. **Capture** — OpenCV reads a frame from the webcam and mirrors it for a natural preview.
2. **Detect** — MediaPipe processes the frame to detect hand, body pose, and face landmarks.
3. **Recognize** — gesture engines evaluate landmark positions and determine whether basic or complex gestures are active.
4. **Stabilize** — recent frames are used to avoid reacting to brief or inconsistent detections.
5. **Create an action** — the action controller converts recognized gesture transitions into action events and applies cooldown handling.
6. **Render** — the effect manager selects the matching asset and renders the meme over the live camera frame.

Complex gesture events take priority over basic gesture events when both systems trigger during the same frame.

## Customizing Meme Effects

You can customize the memes displayed by the application.

1. Add your image or GIF to `assets/memes/`.
2. Open `src/effects/effect_registry.py`.
3. Add or update an entry in `EFFECT_REGISTRY`.
4. Map the corresponding action to a gesture in `src/core/action_controller.py`.

Each effect configuration supports:

| Property | Description |
|---|---|
| `name` | Effect name shown in the application logs |
| `image` | Path to the image or GIF asset |
| `duration` | How long the effect remains active |
| `width_ratio` | Effect width relative to the camera frame |
| `position` | Where the effect is placed on the frame |

Keep asset paths relative to the project structure by using the existing `MEME_DIRECTORY` constant in the effect registry.

## Troubleshooting

### Webcam is not detected

- Check that your webcam is connected and available.
- Close other applications that may be using the camera.
- Check the camera index in `main.py`. The default is `0`.

### A MediaPipe model file is missing

Make sure all three model files exist inside `models/`:

- `hand_landmarker.task`
- `pose_landmarker_lite.task`
- `face_landmarker.task`

Run the application from the repository root so the configured model paths resolve correctly.

### Gestures trigger inconsistently

- Ensure your hands and upper body are visible to the webcam.
- Use good, even lighting.
- Avoid positioning your hands too close to the camera.
- Keep the gesture steady for a short moment so the stabilization logic can recognize it.

### GIF or image effects do not appear

- Confirm the asset exists in `assets/memes/`.
- Check that the action name in `EFFECT_REGISTRY` matches the action emitted by `ActionController`.
- Check the terminal for missing-effect warnings.

## Current Limitations

- Detection quality depends on webcam quality, lighting, camera angle, and visibility of landmarks.
- Gesture rules use geometric thresholds, so they may need calibration for different users and camera setups.
- The current application uses the default webcam index configured in the source.
- Tongue-out detection is experimental and depends on model blendshape support.
- The application is designed as a local desktop experience; it does not currently provide a web or mobile interface.

## Contributing

Contributions, bug reports, and ideas are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Make your changes and add tests where appropriate.
4. Run the test suite: `pytest`.
5. Open a pull request with a clear description of the changes.

## License

No license terms have been added to this repository yet. Until a license is provided, assume that all rights are reserved by the copyright holder. Contact the repository owner before redistributing or reusing the code.

---

<p align="center">
  Made with ❤️, Python, and a little bit of chaos.
</p>
