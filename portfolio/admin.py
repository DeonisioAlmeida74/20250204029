from django.contrib import admin
from django.utils.html import format_html

from .models import Certificate, Comment, ContactMessage, Education, Experience, Profile, Project, Skill

admin.site.site_header = "Portfolio Admin Dashboard"
admin.site.site_title = "Portfolio Admin"
admin.site.index_title = "Manage your portfolio content"


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "title", "email", "location")
    fieldsets = (
        ("Identity", {"fields": ("full_name", "title", "typing_roles", "photo", "about_photo")}),
        ("Texts", {"fields": ("intro", "biography", "self_description", "languages")}),
        ("Personal data", {"fields": ("birth_date", "location", "email", "phone", "cv_file")}),
        ("Social media", {"fields": ("github_url", "linkedin_url", "instagram_url", "facebook_url", "tiktok_url")}),
    )

    def has_add_permission(self, request):
        # Only one profile is needed: edit the existing one.
        return not Profile.objects.exists()


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ("institution", "level", "field_of_study", "start_year", "end_year", "order")
    list_editable = ("order",)
    search_fields = ("institution", "level", "field_of_study")


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "icon", "order")
    list_editable = ("order",)
    list_filter = ("category",)
    search_fields = ("name",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "technologies", "order", "created_at")
    list_editable = ("order",)
    search_fields = ("title", "technologies")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("position", "organization", "start_date", "end_date", "order")
    list_editable = ("order",)
    search_fields = ("position", "organization")


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("title", "issuer", "issued_date", "order")
    list_editable = ("order",)
    search_fields = ("title", "issuer")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    """Visitor messages: read-only inbox."""

    list_display = ("status", "name", "email", "subject", "created_at")
    list_display_links = ("name", "subject")
    list_filter = ("is_read", "created_at")
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("name", "email", "subject", "message", "created_at")
    fields = ("name", "email", "subject", "message", "created_at", "is_read")
    actions = ["mark_read", "mark_unread"]

    @admin.display(description="Status")
    def status(self, obj):
        if obj.is_read:
            return format_html('<span style="color:{}">{}</span>', "#888", "Read")
        return format_html('<strong style="color:{}">{}</strong>', "#2563eb", "● New")

    def has_add_permission(self, request):
        return False

    def change_view(self, request, object_id, form_url="", extra_context=None):
        # Opening a message marks it as read automatically.
        ContactMessage.objects.filter(pk=object_id, is_read=False).update(is_read=True)
        return super().change_view(request, object_id, form_url, extra_context)

    @admin.action(description="Mark selected messages as read")
    def mark_read(self, request, queryset):
        queryset.update(is_read=True)

    @admin.action(description="Mark selected messages as unread")
    def mark_unread(self, request, queryset):
        queryset.update(is_read=False)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Public comments: hide or delete the ones you do not want on the website."""

    list_display = ("name", "short_message", "is_visible", "created_at")
    list_editable = ("is_visible",)
    list_filter = ("is_visible", "created_at")
    search_fields = ("name", "message")
    readonly_fields = ("created_at",)

    @admin.display(description="Comment")
    def short_message(self, obj):
        return obj.message[:70] + ("..." if len(obj.message) > 70 else "")

    def has_add_permission(self, request):
        return False
