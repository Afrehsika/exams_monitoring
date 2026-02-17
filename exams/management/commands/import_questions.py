import os
from django.core.management.base import BaseCommand
from django.core.files import File
from exams.models import Exam, Question, Choice
from django.contrib.auth import get_user_model
from pathlib import Path

class Command(BaseCommand):
    help = 'Imports images from a directory as questions for a new exam'

    def handle(self, *args, **options):
        User = get_user_model()
        # Find admin user
        try:
            admin_user = User.objects.filter(is_superuser=True).first() or User.objects.get(username='admin')
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR('Admin user not found. Please create one.'))
            return

        # Target Directory
        target_dir = Path(r"C:\Users\Administrator\Downloads\New folder")
        
        if not target_dir.exists():
            self.stdout.write(self.style.ERROR(f'Directory not found: {target_dir}'))
            return

        # Create Exam
        exam = Exam.objects.create(
            title="Imported Exam (Images)",
            created_by=admin_user,
            duration=45 # Default duration
        )
        self.stdout.write(self.style.SUCCESS(f'Created Exam: {exam.title}'))

        # Iterate files
        count = 0
        allowed_exts = {'.jpg', '.jpeg', '.png', '.gif'}
        
        # Sort files to ensure order
        files = sorted([f for f in target_dir.iterdir() if f.suffix.lower() in allowed_exts])

        for file_path in files:
            count += 1
            question = Question.objects.create(
                exam=exam,
                text=f"Question {count}: Please answer based on the image below."
            )
            
            # Attach Image
            with open(file_path, 'rb') as f:
                question.image.save(file_path.name, File(f), save=True)
            
            # Create Default Choices
            Choice.objects.create(question=question, text="Option A", is_correct=True) # Placeholder
            Choice.objects.create(question=question, text="Option B")
            Choice.objects.create(question=question, text="Option C")
            Choice.objects.create(question=question, text="Option D")
            
            self.stdout.write(f'Imported Question {count}: {file_path.name}')

        self.stdout.write(self.style.SUCCESS(f'Successfully imported {count} questions.'))
