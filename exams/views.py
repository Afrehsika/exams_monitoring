from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
import django.utils.timezone
from .models import Exam, Question
from .forms import ExamForm, QuestionForm, ChoiceFormSet

@login_required
def exam_list(request):
    exams = Exam.objects.all()
    return render(request, 'exams/exam_list.html', {'exams': exams})

@login_required
def exam_create(request):
    if not request.user.is_instructor:
        return redirect('exam_list')
        
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            exam = form.save(commit=False)
            exam.created_by = request.user
            exam.save()
            return redirect('exam_detail', pk=exam.pk)
    else:
        form = ExamForm()
    return render(request, 'exams/exam_form.html', {'form': form})

@login_required
def exam_detail(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    return render(request, 'exams/exam_detail.html', {'exam': exam})

@login_required
def question_create(request, exam_pk):
    exam = get_object_or_404(Exam, pk=exam_pk)
    if request.user != exam.created_by:
         return redirect('exam_list')

    if request.method == 'POST':
        form = QuestionForm(request.POST)
        formset = ChoiceFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            question = form.save(commit=False)
            question.exam = exam
            question.save()
            choices = formset.save(commit=False)
            for choice in choices:
                choice.question = question
                choice.save()
            return redirect('exam_detail', pk=exam.pk)
    else:
        form = QuestionForm()
        formset = ChoiceFormSet()
    
    return render(request, 'exams/question_form.html', {'form': form, 'formset': formset, 'exam': exam})
    
from .models import Exam, Question, Submission, Choice

# ... existing imports ...

@login_required
def take_exam(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    
    # Check if already submitted
    # For MVP, allowing multiple attempts logic could be complex, assuming single attempt or new submission for now
    # Let's create a new submission start instance
    submission, created = Submission.objects.get_or_create(
        student=request.user,
        exam=exam,
        submitted_at__isnull=True,
        defaults={'score': None}
    )
    
    if request.method == 'POST':
        # PROCESS EXAM
        score = 0
        total_questions = exam.questions.count()
        
        for question in exam.questions.all():
            selected_choice_id = request.POST.get(f'question_{question.id}')
            if selected_choice_id:
                choice = Choice.objects.get(id=selected_choice_id)
                if choice.is_correct:
                    score += 1
        
        # Calculate percentage or raw score
        submission.score = round((score / total_questions) * 100, 1) if total_questions > 0 else 0
        submission.submitted_at = django.utils.timezone.now()
        submission.save()
        
        return redirect('exam_result', pk=submission.pk)

    # Calculate End Time
    import datetime
    end_time = submission.started_at + datetime.timedelta(minutes=exam.duration)

    return render(request, 'exams/exam_take.html', {
        'exam': exam,
        'submission': submission,
        'end_time': end_time
    })
    
@login_required
def exam_result(request, pk):
    submission = get_object_or_404(Submission, pk=pk, student=request.user)
    return render(request, 'exams/exam_result.html', {'submission': submission})
