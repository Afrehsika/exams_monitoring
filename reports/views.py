from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Avg
from exams.models import Exam, Submission
from monitoring.models import MonitoringLog

@staff_member_required
def analytics_dashboard(request):
    # Overall Stats
    total_exams = Exam.objects.count()
    total_submissions = Submission.objects.count()
    avg_score = Submission.objects.aggregate(Avg('score'))['score__avg'] or 0
    
    # Anomaly Stats
    anomaly_counts = MonitoringLog.objects.exclude(event_type='Normal').values('event_type').annotate(count=Count('id'))
    
    # Recent Logs
    recent_logs = MonitoringLog.objects.exclude(event_type='Normal').order_by('-timestamp')[:10]

    return render(request, 'reports/analytics.html', {
        'total_exams': total_exams,
        'total_submissions': total_submissions,
        'avg_score': round(avg_score, 1),
        'anomaly_counts': anomaly_counts,
        'recent_logs': recent_logs
    })
