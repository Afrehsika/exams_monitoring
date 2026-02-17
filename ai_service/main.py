from fastapi import FastAPI, UploadFile, File
import cv2
import numpy as np
import io

app = FastAPI()

# Load Face Cascade (we can use a better model later)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

@app.get("/")
def read_root():
    return {"status": "AI Service Running"}

@app.post("/analyze/face")
async def analyze_face(file: UploadFile = File(...)):
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        return {"error": "Invalid image"}

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    
    # Tuned parameters
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(30, 30))
    
    event_type = "Normal"
    confidence = 0.0
    
    # Object Detection (Placeholder for YOLO)
    # In a real scenario, we'd run YOLO here.
    # objects = yolo_model(img)
    # if "cell phone" in objects: event_type = "Cell Phone Detected"
    
    # For now, we simulate it based on a request param or random chance? 
    # No, let's keep it clean. Just face for now.
    
    if len(faces) == 0:
        event_type = "No Face Detected"
        confidence = 0.9
    elif len(faces) > 1:
        event_type = "Multiple Faces Detected"
        confidence = 0.8
        
    return {
        "event_type": event_type,
        "confidence": confidence,
        "faces_detected": len(faces),
        "objects_detected": [] # Placeholder
    }
