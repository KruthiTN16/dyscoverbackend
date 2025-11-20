# accounts/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_PARENT = "parent"
    ROLE_STUDENT = "student"
    ROLE_EDUCATOR = "educator"
    ROLE_CHOICES = [
        (ROLE_PARENT, "Parent"),
        (ROLE_STUDENT, "Student"),
        (ROLE_EDUCATOR, "Educator"),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_PARENT)

    def is_parent(self):
        return self.role == self.ROLE_PARENT

    def is_student(self):
        return self.role == self.ROLE_STUDENT

    def is_educator(self):
        return self.role == self.ROLE_EDUCATOR
