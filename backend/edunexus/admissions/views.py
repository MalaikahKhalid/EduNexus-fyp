from django.shortcuts import render
from rest_framework_simplejwt.views import TokenObtainPairView
# Create your views here.
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
import re
from rest_framework.permissions import AllowAny, IsAuthenticated , IsAdminUser
from rest_framework.exceptions import PermissionDenied
import threading
from django.db import connection

from rest_framework import generics
from rest_framework.parsers import MultiPartParser, FormParser , JSONParser
from django.contrib.auth.models import User
from .models import  Application, Document, FAQ , Inquiry
from .serializers import UserSerializer, ApplicationSerializer, DocumentSerializer, FAQSerializer , CustomTokenObtainPairSerializer , InquirySerializer
from .verification import verify_document


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer



# Documents checking and verification logic
def update_application_status(app):
    if app.status == "Rejected":
        return
    docs = app.document_set.all()
    types = set(docs.values_list("doc_type", flat=True))
    statuses = set(docs.values_list("verification_status", flat=True))

    if "Checking" in statuses:
        return
    if {"CNIC", "Birth Certificate"} <= types and statuses == {"Verified"}:
        app.status = "Complete"
    elif statuses - {"Verified"}:
        app.status = "Manual Review"
    app.save()


def run_verification(document_id):
    try:
        document = Document.objects.get(id=document_id)
        status = verify_document(
            document.file_path.path,
            document.doc_type,
            document.application,
        )
        document.verification_status = status
        document.save(update_fields=["verification_status"])
        update_application_status(document.application)
    except Exception as e:
        print("BACKGROUND VERIFICATION ERROR:", e)
    finally:
        connection.close()   # each thread must close its own DB connection



# Users
class UserListCreateView(generics.ListCreateAPIView):
    serializer_class = UserSerializer

    def get_permissions(self):
        # Anyone may register; only logged-in users may list
        if self.request.method == 'POST':
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=user.id)

class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=user.id)


# Applications
class ApplicationListCreateView(generics.ListCreateAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Application.objects.all().order_by('-id')
        if self.request.user.is_staff:
            return qs
        return qs.filter(user=self.request.user)

    def perform_create(self, serializer):
        if self.request.user.is_staff:
            serializer.save(user=self.request.user)
        else:
            # Parents can't pick their own status
            serializer.save(user=self.request.user, status="Pending")

class ApplicationDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Application.objects.all()
        return Application.objects.filter(user=self.request.user)

    def perform_update(self, serializer):
        if self.request.user.is_staff:
            serializer.save()
        else:
            # Parents can't change the review status or the school's message
            serializer.save(
                status=serializer.instance.status,
                remarks=serializer.instance.remarks,
            )


# Documents
class DocumentListCreateView(generics.ListCreateAPIView):
    serializer_class = DocumentSerializer
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Document.objects.all()
        if self.request.user.is_staff:
            return qs
        return qs.filter(application__user=self.request.user)

    def perform_create(self, serializer):
        app = serializer.validated_data["application"]
        doc_type = serializer.validated_data["doc_type"]

        # A parent may only attach documents to their own application
        if app.user != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("This is not your application.")

        # Replace any earlier document of the same type
        Document.objects.filter(application=app, doc_type=doc_type).delete()

      # A new upload reopens a rejected application
        if app.status == "Rejected":
            app.status = "Pending"
            app.save()

        document = serializer.save(verification_status="Checking")
        threading.Thread(
            target=run_verification, args=(document.id,), daemon=True
        ).start()

class DocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DocumentSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Document.objects.all()
        return Document.objects.filter(application__user=self.request.user)

    def perform_update(self, serializer):
        if not self.request.user.is_staff:
            raise PermissionDenied("Only staff can edit documents.")
        document = serializer.save()
        # Keep the overall application status in step with the review
        update_application_status(document.application)



# FAQs
# FAQs: anyone can read, only staff can change
class FAQListCreateView(generics.ListCreateAPIView):
    queryset = FAQ.objects.all()
    serializer_class = FAQSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdminUser()]


class FAQDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = FAQ.objects.all()
    serializer_class = FAQSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdminUser()]



# ---------- Contact inquiries ----------
class InquiryListCreateView(generics.ListCreateAPIView):
    serializer_class = InquirySerializer
    queryset = Inquiry.objects.all().order_by('-created_at')

    def get_permissions(self):
        # Anyone can send an inquiry; only staff can read them
        if self.request.method == 'POST':
            return [AllowAny()]
        return [IsAdminUser()]

    def perform_create(self, serializer):
        serializer.save(is_resolved=False)


class InquiryDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = InquirySerializer
    queryset = Inquiry.objects.all()
    permission_classes = [IsAdminUser]

    


# Chatbot Response View


@api_view(['POST'])
@permission_classes([AllowAny])
def chatbot_response(request):
    import re

    question = request.data.get('question', '').strip().lower()

    if not question:
        return Response({
            'answer': 'Please enter a question.'
        })

    # Words that can be ignored
    common_words = {
    'what', 'is', 'are', 'the', 'a', 'an', 'how',
    'do', 'does', 'did', 'i', 'can', 'could',
    'to', 'of', 'for', 'my', 'me', 'please',
    'tell', 'about', 'when', 'where', 'which',
    'who', 'in', 'on', 'at', 'and', 'or',
    'your', 'you', 'we', 'it', 'this', 'that',
    'am', 'be', 'will', 'would', 'should',
    'have', 'has', 'had', 'much', 'many',
    'there', 'any', 'some', 'from', 'with',
    'child', 'children', 'school', 'schools',
    'provide', 'provided', 'provides',
    'information', 'please', 'kindly',
    'me', 'us', 'i', 'my', 'our'
}

    # Alternative words commonly used by parents
    synonyms = {
        'fees': 'fee',
        'cost': 'fee',
        'costs': 'fee',
        'price': 'fee',
        'prices': 'fee',
        'pay': 'fee',
        'payment': 'fee',
        'payments': 'fee',
        'charges': 'fee',
        'monthly': 'month',
        'every': 'month',

        'documents': 'document',
        'papers': 'document',
        'paperwork': 'document',
        'certificate': 'document',

        'kids': 'student',
        'son': 'student',
        'daughter': 'student',

        'old': 'age',
        'years': 'year',
        'yrs': 'year',

        'finish': 'timing',
        'ends': 'timing',
        'end': 'timing',
        'start': 'timing',
        'starts': 'timing',
        'hours': 'timing',
        'time': 'timing',

        'verified': 'verification',
        'verify': 'verification',
        'checking': 'verification',
        'check': 'verification',

        'admissions': 'admission',
        'applications': 'application',
        'classes': 'class',
        'timings': 'timing',

        'means': 'mean', 'meaning': 'mean', 'meant': 'mean',
        'processed': 'process', 'processing': 'process', 'evaluate': 'process',
        'review': 'process', 'reviewed': 'process',
        'bus': 'transport', 'van': 'transport', 'pickup': 'transport',
        'scholarships': 'scholarship', 'discount': 'scholarship', 'discounts': 'scholarship',
        'rejected': 'reject', 'rejection': 'reject',
        'upload': 'upload', 'uploading': 'upload', 'submit': 'upload',

        'students': 'student', 'teachers': 'teacher',
        'uniforms': 'uniform', 'dress': 'uniform',
        'visit': 'visit', 'visiting': 'visit', 'tour': 'visit',
        'syllabus': 'curriculum', 'books': 'curriculum',
        'register': 'registration', 'registering': 'registration',
        'siblings': 'scholarship', 'sibling': 'scholarship',
        'ratio': 'class', 'strength': 'class', 'size': 'class',
        'deadline': 'open', 'closing': 'open', 'close': 'open',
    }

    def get_words(text):
        words = re.findall(r'\b[a-z0-9]+\b', text.lower())

        result = set()

        for word in words:
            if word not in common_words:
                word = synonyms.get(word, word)
                result.add(word)

        return result

    query_words = get_words(question)

    best_answer = None
    highest_score = 0

    for faq in FAQ.objects.all():

        faq_question_words = get_words(faq.question + " " + (faq.keywords or ""))
        faq_answer_words = get_words(faq.answer)

        # Matching words in the FAQ question are more important
        question_matches = query_words.intersection(faq_question_words)
        answer_matches = query_words.intersection(faq_answer_words)

        score = (len(question_matches) * 3) + len(answer_matches)



      # Require at least one match in the FAQ *question* itself

        if not question_matches:
            score = 0



        if score > highest_score:
            highest_score = score
            best_answer = faq.answer

    # Only return an answer when there is a reasonable match
    if best_answer and highest_score >= 2:
        answer = best_answer
    else:
         answer = (
            "Sorry, I couldn't find an answer to that. You can ask about admission, "
            "age requirements, fees, documents, application status or school timings, "
            "or send your question through the Contact page and our office will reply."
        )

    return Response({
        'answer': answer
    })
