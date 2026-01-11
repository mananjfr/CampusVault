import pickle
from pathlib import Path
from multiprocessing import Process, Queue
import multiprocessing
import cv2
import face_recognition
import numpy as np
import time

# Constants
DEFAULT_ENCODINGS_PATH = Path("output/encodings.pkl")
MODEL = "hog"

def recognition_worker(encodings, task_queue, result_queue, stop_event, login_mode=False):
    while not stop_event.is_set():
        try:
            frame_to_process = task_queue.get(timeout=0.1)
        except:
            continue

        # Resize for speed
        small_frame = cv2.resize(frame_to_process, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Detect
        face_locs = face_recognition.face_locations(rgb_small_frame, model=MODEL)
        face_encs = face_recognition.face_encodings(rgb_small_frame, face_locs)

        face_names = []
        for encoding in face_encs:
            matches = face_recognition.compare_faces(encodings["encodings"], encoding)
            name = "Unknown"
            
            face_distances = face_recognition.face_distance(encodings["encodings"], encoding)
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = encodings["names"][best_match_index]
            
            face_names.append(name)
            
            # If in login mode and we found someone, stop immediately
            if login_mode and name != "Unknown":
                # Signal match to parent process
                result_queue.put(("MATCH", name))
                return

        if not login_mode:
            result_queue.put((face_locs, face_names))

def start_monitoring():
    _run_camera(login_mode=False)

def attempt_login(callback_queue):
    """
    Starts the camera process in login mode.
    The process will put the found name into callback_queue and exit.
    """
    p = Process(target=_run_camera, args=(True, callback_queue))
    # Daemon processes cannot spawn children. _run_camera spawns recognition_worker.
    # Therefore, _run_camera process must NOT be a daemon.
    p.daemon = False 
    p.start()
    return p

def _run_camera(login_mode=False, external_queue=None):
    if not DEFAULT_ENCODINGS_PATH.exists():
        print(f"Error: {DEFAULT_ENCODINGS_PATH} not found.")
        if external_queue: external_queue.put(("ERROR", "No encodings"))
        return

    print("Loading encodings...")
    with DEFAULT_ENCODINGS_PATH.open(mode="rb") as f:
        loaded_encodings = pickle.load(f)

    task_queue = Queue(maxsize=1)
    internal_queue = Queue(maxsize=1) # Always use internal for worker->parent comms
    
    stop_event = multiprocessing.Event()

    p = Process(target=recognition_worker, args=(loaded_encodings, task_queue, internal_queue, stop_event, login_mode))
    p.daemon = True
    p.start()

    cap = cv2.VideoCapture(0)
    print("Camera started.")
    
    locations = []
    names = []
    
    start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret: break

        # Send frame to worker
        try: task_queue.put_nowait(frame.copy())
        except: pass

        if login_mode:
            # Check for match in internal queue
            try:
                msg = internal_queue.get_nowait()
                if isinstance(msg, tuple) and msg[0] == "MATCH":
                    # Success! Forward to external and exit
                    if external_queue: external_queue.put(msg)
                    break
            except: pass

            # Check timeout (30s)
            if time.time() - start_time > 30:
                print("Login Timeout")
                if external_queue: external_queue.put(("TIMEOUT", None))
                break
                
            # Render simpler UI for login
            cv2.putText(frame, "LOGIN: LOOK AT CAMERA", (20, 40), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            # Regular monitoring UI
            try: locations, names = internal_queue.get_nowait()
            except: pass

            for (top, right, bottom, left), name in zip(locations, names):
                top *= 4; right *= 4; bottom *= 4; left *= 4
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 1)

        cv2.imshow('SmartCampus Security', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            stop_event.set()
            if login_mode and external_queue: external_queue.put(("CANCEL", None))
            break
            
    cap.release()
    cv2.destroyAllWindows()
    p.terminate()