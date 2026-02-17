from django import forms
from django.forms import inlineformset_factory
from .models import Exam, Question, Choice

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['title', 'duration']

class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['text']

ChoiceFormSet = inlineformset_factory(
    Question, Choice, fields=('text', 'is_correct'), extra=4, can_delete=False
)
