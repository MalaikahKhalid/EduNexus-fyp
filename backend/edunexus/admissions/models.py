# Create your models here.
# admissions/models.py

from django.db import models
from django.contrib.auth.models import User


# class User(models.Model):
#     name = models.CharField(max_length=100)
#     email = models.EmailField(unique=True)
#     password_hash = models.CharField(max_length=255)

#     def __str__(self):
#         return self.name

class Application(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    dob = models.DateField()
    cnic = models.CharField(max_length=15)
    status = models.CharField(
        max_length=20,
        choices=[
            ("Pending", "Pending"),
            ("Complete", "Complete"),
            ("Manual Review", "Manual Review"),
             ("Rejected", "Rejected"),
        ],
        default="Pending"
    )
    remarks = models.TextField(blank=True, default="")   # message from the school

    def __str__(self):
        return f"{self.user.username} - {self.status}"


class Document(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE)
    doc_type = models.CharField(max_length=50)
    file_path = models.FileField(upload_to='documents/', max_length=255)
    verification_status = models.CharField(
        max_length=20,
        choices=[
            ("Checking", "Checking"),
            ("Verified", "Verified"),
            ("Manual Review", "Manual Review"),
            ("Not Verified", "Not Verified"),
            ("Rejected", "Rejected"),
            ("Missing", "Missing"),
        ],
        default="Checking"
    )

    def __str__(self):
        return f"{self.doc_type} - {self.verification_status}"

class FAQ(models.Model):
    question = models.TextField()
    answer = models.TextField()
    keywords = models.TextField(blank=True, default="")   # extra words for the chatbot only
    embedding_vector = models.BinaryField(null=True, blank=True)
    show_on_site = models.BooleanField(default=True)   # False = chatbot-only

    def __str__(self):
        return self.question
    

class Inquiry(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} - {self.subject}"
