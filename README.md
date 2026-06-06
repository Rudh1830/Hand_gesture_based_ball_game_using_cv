# Hand_gesture_based_ball_game_using_cv
# Hand Gesture Ball Shooter

An interactive computer vision game that uses real-time hand tracking to allow players to shoot falling balls using only their index finger. The project combines Computer Vision, Human-Computer Interaction, and basic Game Development concepts using Python, OpenCV, and MediaPipe.

---

## Project Overview

Traditional games rely on keyboards, mice, or touchscreens for interaction. This project explores an alternative approach by enabling gesture-based control through a webcam.

The system detects the player's hand in real time, tracks the index finger position, and uses it as a virtual shooter. When the finger intersects with a falling ball, the ball is destroyed and respawns at a new random position.

This project demonstrates the practical application of computer vision techniques in building interactive and touchless user experiences.

---

## Key Features

- Real-time webcam integration
- Hand landmark detection using MediaPipe
- Index finger tracking for gesture-based interaction
- Falling ball game mechanics
- Collision detection using Euclidean distance
- Dynamic ball respawning
- Lightweight and responsive gameplay
- Modular and extensible architecture

---

## Technology Stack

| Technology | Purpose |
|------------|----------|
| Python | Core programming language |
| OpenCV | Video capture, image processing, rendering |
| MediaPipe Hands | Hand landmark detection and tracking |
| NumPy | Efficient numerical and array operations |

---

## System Architecture

```text
┌──────────────────┐
│ Webcam Input     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ OpenCV Frame     │
│ Acquisition      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ MediaPipe Hands  │
│ Detection        │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Index Finger     │
│ Landmark (ID 8)  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Coordinate       │
│ Mapping          │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Collision        │
│ Detection        │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Ball Destroyed   │
│ & Respawned      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ OpenCV Rendering │
└──────────────────┘
```

---

## Working Principle

### 1. Frame Capture

The webcam continuously captures live video frames using OpenCV.

### 2. Hand Detection

Each frame is processed by MediaPipe Hands, which identifies and tracks hand landmarks.

### 3. Finger Tracking

The tip of the index finger (Landmark 8) is extracted and converted into screen coordinates.

### 4. Ball Generation

A ball is generated at a random horizontal position and falls vertically with a random velocity.

### 5. Collision Detection

The distance between the finger tip and the center of the ball is computed using Euclidean distance:

```math
Distance = \sqrt{(x_2-x_1)^2 + (y_2-y_1)^2}
```

If:

```math
Distance < Ball Radius
```

the ball is considered hit.

### 6. Ball Respawn

Upon collision:

- Current ball disappears
- New ball spawns at a random location
- New falling velocity is assigned

### 7. Rendering

OpenCV continuously renders:

- Falling ball
- Finger tracking marker
- Game window

to provide real-time visual feedback.

---

## Installation

### Clone Repository

```bash
git clone https://github.com/Rudh1830/hand-gesture-ball-shooter.git
cd hand-gesture-ball-shooter
```

### Create Virtual Environment

```bash
python -m venv .venv
```

### Activate Environment

Windows:

```bash
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run the Application

```bash
python hand_gesture_game.py
```

---

## Project Structure

```text
hand-gesture-ball-shooter/
│
├── hand_gesture_game.py
├── requirements.txt
├── README.md
└── screenshots
```

---

## Challenges Solved

- Real-time hand tracking
- Webcam frame processing
- Coordinate transformation
- Gesture-based interaction
- Collision detection
- Dynamic object respawning
- Maintaining responsive frame rates

---

## Future Enhancements

- Score tracking system
- Multiple simultaneous targets
- Difficulty progression
- Pinch gesture-based shooting
- Sound effects and animations
- Leaderboard integration
- Object spawning patterns
- Power-ups and bonus mechanics

## Author

**Rudresh M R**

AI & Machine Learning Enthusiast | Computer Vision Developer

GitHub: https://github.com/Rudh1830

LinkedIn: https://www.linkedin.com/in/rudresh-m-r-842022298/

---
