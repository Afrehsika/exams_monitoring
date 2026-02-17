from django.db import models
from exams.models import Submission

class MonitoringLog(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name='monitoring_logs')
    timestamp = models.DateTimeField(auto_now_add=True)
    snapshot = models.ImageField(upload_to='monitoring_snapshots/')
    event_type = models.CharField(max_length=100)
    confidence_score = models.FloatField(default=0.0)

    def __str__(self):
        return f"{self.event_type} - {self.timestamp}"
