from django.contrib import admin
from .models import Application, Document, FAQ , Inquiry


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "dob", "cnic", "status")
    list_filter = ("status",)
    search_fields = ("user__username", "cnic")
    list_editable = ("status",)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "application", "doc_type", "verification_status", "file_path")
    list_filter = ("verification_status", "doc_type")
    list_editable = ("verification_status",)


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("id", "question")


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "subject", "created_at", "is_resolved")
    list_filter = ("is_resolved",)