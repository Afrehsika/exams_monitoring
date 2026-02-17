from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def dashboard(request):
    # Get active submissions (not submitted yet)
    submissions = Submission.objects.filter(submitted_at__isnull=True)
    return render(request, 'monitoring/dashboard.html', {'submissions': submissions})

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.base import ContentFile
import base64
import cv2
import numpy as np
import json
from .models import MonitoringLog, Submission

# Basic Face Detection Setup
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

@csrf_exempt
def log_event(request):
    """
    Generic endpoint to log monitoring events (Audio, Tab switching, etc.)
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            submission_id = data.get('submission_id')
            event_type = data.get('event_type')
            confidence = data.get('confidence', 1.0)
            
            if not submission_id or not event_type:
                return JsonResponse({'error': 'Missing data'}, status=400)
                
            submission = Submission.objects.get(id=submission_id)
            
            MonitoringLog.objects.create(
                submission=submission,
                event_type=event_type,
                confidence_score=confidence
            )

            # Send to WebSocket
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f'exam_{submission.id}',
                {
                    'type': 'exam_message',
                    'message': f"Alert: {event_type}",
                    'event_type': event_type
                }
            )
            
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    return JsonResponse({'error': 'Invalid method'}, status=405)

@csrf_exempt
def upload_snapshot(request):
    if request.method == 'POST':
        submission_id = request.POST.get('submission_id')
        image_data = request.POST.get('image')
        
        if not submission_id or not image_data:
            return JsonResponse({'error': 'Missing data'}, status=400)
            
        try:
            submission = Submission.objects.get(id=submission_id)
        except Submission.DoesNotExist:
             return JsonResponse({'error': 'Submission not found'}, status=404)

        # Decode Basic64 Image
        try:
            format, imgstr = image_data.split(';base64,') 
            ext = format.split('/')[-1] 
            data = base64.b64decode(imgstr) 
            
            image_type = request.POST.get('image_type', 'webcam')
            event_type = "Normal"
            confidence = 0.0

            if image_type == 'webcam':
                # Try calling AI Microservice
                import requests
                try:
                    # Save temporary file or send bytes directly
                    # Sending bytes directly
                    files = {'file': ('image.jpg', data, 'image/jpeg')}
                    response = requests.post('http://127.0.0.1:8001/analyze/face', files=files, timeout=2)
                    
                    if response.status_code == 200:
                        result = response.json()
                        event_type = result.get('event_type', 'Normal')
                        confidence = result.get('confidence', 0.0)
                    else:
                        raise Exception("AI Service returned error")
                        
                except Exception as e:
                    # Fallback to Local OpenCV
                    print(f"AI Service failed ({str(e)}), falling back to local OpenCV")
                    
                    # Face Detection Logic
                    nparr = np.frombuffer(data, np.uint8)
                    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    
                    # Improve contrast
                    gray = cv2.equalizeHist(gray)
                    
                    # Tuned parameters: scaleFactor 1.05 (slower but more detection), minNeighbors 3 (less strict)
                    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(30, 30))
                    
                    if len(faces) == 0:
                        event_type = "No Face Detected"
                        confidence = 0.9
                    elif len(faces) > 1:
                        event_type = "Multiple Faces Detected"
                        confidence = 0.8
            elif image_type == 'screen':
                event_type = "Screen Snapshot"
                confidence = 1.0 # Trust the system
            
            # Save Log ONLY if anomaly or periodically (to save space, let's save all for now but mark normals)
            # For this MVP, we log everything so the timeline looks populated
            
            log = MonitoringLog(
                submission=submission,
                event_type=event_type,
                confidence_score=confidence
            )
            file_name = f"snap_{submission.id}_{submission.student.username}_{log.timestamp}.{ext}" # Timestamp added implies unique
            # Note: timestamp is auto_now_add, so it's not available until save. 
            # Let's just use a random hex or count
            import uuid
            file_name = f"snap_{submission.id}_{uuid.uuid4().hex[:8]}.{ext}"
            
            log.snapshot.save(file_name, ContentFile(data), save=True)
            
            return JsonResponse({'status': 'success', 'event': event_type})
        except Exception as e:
            return JsonResponse({'error': f"Processing error: {str(e)}"}, status=500)

    return JsonResponse({'error': 'Invalid method'}, status=405)
