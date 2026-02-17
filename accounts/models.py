from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    IS_INSTRUCTOR = 'instructor'
    IS_STUDENT = 'student'
    IS_ADMIN = 'admin'
    
    ROLE_CHOICES = [
        (IS_ADMIN, 'Admin'),
        (IS_INSTRUCTOR, 'Instructor'),
        (IS_STUDENT, 'Student'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=IS_STUDENT)

    @property
    def is_admin(self):
        return self.role == self.IS_ADMIN or self.is_superuser

    def is_instructor(self):
        return self.role == self.IS_INSTRUCTOR

    def is_student(self):
        return self.role == self.IS_STUDENT
