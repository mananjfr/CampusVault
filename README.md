# Smart Campus System (`lostInZero`)

A Python desktop application built with CustomTkinter that combines face-recognition authentication, a campus Lost & Found portal backed by Firebase Firestore, and a built-in password generator.

## Features
- **Face Recognition Login:** Real-time webcam verification powered by `OpenCV` and `face_recognition` (with multiprocessing worker support).
- **Lost & Found Portal:** Report, browse, and manage lost/found campus items stored in Cloud Firestore.
- **Password Generator:** Customizable password generator with mixed character sets.

## Project Structure
- `main.py` — CustomTkinter dashboard and application entrypoint
- `train_model.py` — Scans `training/<name>/` images and generates `output/encodings.pkl`
- `modules/face_system.py` — Multiprocessing face recognition worker
- `modules/lostandfound.py` — Firebase Firestore Lost & Found module
- `modules/passgen.py` — Password generator utility

## Getting Started
```bash
pip install -r requirements.txt
pip install customtkinter
# Place your Firebase credentials in serviceAccountKey.json (not tracked in git)
# Optionally add face images under training/<username>/ and run:
python train_model.py
python main.py
```
