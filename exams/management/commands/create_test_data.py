from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from exams.models import Exam, Question, Choice
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Generates random exam data for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write('Generating test data...')
        
        # Ensure Instructor
        instructor, created = User.objects.get_or_create(username='instructor', defaults={'email': 'instructor@example.com', 'role': User.IS_INSTRUCTOR})
        if created:
            instructor.set_password('instructor')
            instructor.save()
            self.stdout.write('Created user "instructor" (pass: "instructor")')
        else:
             self.stdout.write('User "instructor" already exists')

        # Create Exams
        exam_titles = ['Python Basics', 'Django Advanced', 'AI Fundamentals', 'Web Security 101']
        
        for title in exam_titles:
            exam, created = Exam.objects.get_or_create(
                title=title,
                defaults={'duration': 30, 'created_by': instructor}
            )
            
            if created:
                self.stdout.write(f'Created Exam: {title}')
                
                # Add Questions
                for i in range(1, 6): # 5 Questions per exam
                    q = Question.objects.create(
                        exam=exam,
                        text=f'Question {i} for {title}: What is the correct answer?'
                    )
                    
                    # Add Choices
                    correct_idx = random.randint(0, 3)
                    for j in range(4):
                        Choice.objects.create(
                            question=q,
                            text=f'Answer Choice {j+1}',
                            is_correct=(j == correct_idx)
                        )
            else:
                self.stdout.write(f'Exam "{title}" already exists')
        
        self.stdout.write(self.style.SUCCESS('Successfully generated test data'))
