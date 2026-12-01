from django import forms

from .models import Comment, ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your name", "maxlength": 120}),
            "email": forms.EmailInput(attrs={"placeholder": "Your email"}),
            "subject": forms.TextInput(attrs={"placeholder": "Subject", "maxlength": 200}),
            "message": forms.Textarea(attrs={"placeholder": "Your message", "rows": 5}),
        }


class CommentForm(forms.ModelForm):
    # Honeypot: real visitors never see/fill this field, simple spam bots do.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = Comment
        fields = ["name", "message", "photo"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your name", "maxlength": 80}),
            "message": forms.Textarea(attrs={"placeholder": "Write your comment here...", "rows": 3, "maxlength": 500}),
            "photo": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Spam detected.")
        return ""

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) > 500:
            raise forms.ValidationError("Maximum 500 characters.")
        return message

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if photo and photo.size > 3 * 1024 * 1024:
            raise forms.ValidationError("The photo must be 3 MB or smaller.")
        return photo
