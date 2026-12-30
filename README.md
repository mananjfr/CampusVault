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

## Requirements
- 64-bit Windows (`requirements.txt` installs a prebuilt Windows `dlib` wheel from a third-party repository)
- Python 3.11
- A webcam
- A Firebase project with Cloud Firestore enabled

## Getting Started
1. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set up Firebase. In the Firebase console, open **Project settings > Service accounts** and choose **Generate new private key**. Save the file as `serviceAccountKey.json` in the project folder. It gives full access to your project, so never commit or share it.
3. Add your face. This step is required: without it you cannot log in or open Lost & Found. Put clear photos of one face each in `training/<your-name>/`, then run:
   ```bash
   python train_model.py
   ```
4. Start the app from the project folder:
   ```bash
   python main.py
   ```

## Limitations
- Face login has no liveness check, so a photo of a registered person might pass.
- Contact details in Lost & Found reports are visible to everyone who can log in to the app.
- The password generator uses Python's `random` module and puts part of your name in the result. Do not use it for real passwords.
