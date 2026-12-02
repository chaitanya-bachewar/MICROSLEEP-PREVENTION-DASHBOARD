# AI Driver Drowsiness & Microsleep Prevention Dashboard

An offline computer-vision and microcontroller safety system built for **RSBVP 2026–27** at **PM SHRI Kendriya Vidyalaya, Army Area, Pune** (Class XI) under mentor **Mr. Rupendra Meshram**[cite: 22, 24, 59].

## Brief Overview
Driver fatigue and microsleep episodes cause serious road accidents when drivers keep their eyes closed for extended moments[cite: 3, 24, 59]. This project monitors driver eye closure locally using a webcam and **OpenCV** / **MediaPipe Face Mesh** (with an OpenCV eye-detection fallback), tracks how long the eyes stay closed (**1.5 seconds** threshold to filter normal blinks), and sends serial signals over USB (`PySerial`) to an **Arduino Nano** to trigger a warning **LED** and **buzzer** until the eyes open[cite: 24, 50, 51, 59].

## Hardware & Software Stack
* **Microcontroller & Shield:** Arduino Nano (ATmega328P) with I/O Expansion Shield over USB serial[cite: 28, 49, 50]
* **Alert Hardware:** Green LED (with resistor) on Pin `D7` and 5V active buzzer on Pin `D8`[cite: 49]
* **Camera:** Built-in laptop webcam or external USB webcam[cite: 24, 51]
* **Software:** Python (`opencv-python`, `pyserial`, `numpy`, and optional `mediapipe`) + Arduino IDE[cite: 50, 56]

## Repository Contents
* `drowsiness_detection.py` — Offline Python vision script and serial alert sender[cite: 50]
* `sketch_dec2a.ino` — Arduino sketch controlling the LED and buzzer via serial commands[cite: 55, 64]
* `AI_Driver_Drowsiness_Project_Documentation.docx` — Full project documentation, architecture, syllabus links, and test results[cite: 62]
* `README.md` — Setup guide and project summary[cite: 23, 55, 62]

## How Someone Else Can Replicate & Run This Project
1. **Clone the repository:**
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/<your-repo-name>.git
   cd <your-repo-name>