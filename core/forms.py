
from django import forms
from .models import Event, Formation, Profile
from django.contrib.auth import get_user_model

User = get_user_model()

class EventForm(forms.ModelForm):

    class Meta:
        model = Event
        fields = [
            "title",
            "description",
            "date",
            "location",
            "capacity",
            "category"
        ]

        widgets = {
            "date": forms.DateTimeInput(
                attrs={"type": "datetime-local"}
            ),
            "description": forms.Textarea(
                attrs={"rows": 4}
            )
        }


class FormationForm(forms.ModelForm):

    class Meta:
        model = Formation
        fields = [
            "title",
            "description",
            "date",
            "duration",
            "location",
            "capacity",
            "category"
        ]

        widgets = {
            "date": forms.DateTimeInput(
                attrs={"type": "datetime-local"}
            ),
            "description": forms.Textarea(
                attrs={"rows": 4}
            )
        }
class UserUpdateForm(forms.ModelForm):

    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email'
        ]

        widgets = {
            'first_name': forms.TextInput(attrs={
                'placeholder': 'Votre prénom'
            }),
            'last_name': forms.TextInput(attrs={
                'placeholder': 'Votre nom'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Votre adresse email'
            }),
        }


class ProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = [
            'photo',
            'phone',
            'address'
        ]

        widgets = {
            'photo': forms.ClearableFileInput(attrs={
                'accept': 'image/*'
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': 'Votre numéro de téléphone'
            }),
            'address': forms.TextInput(attrs={
                'placeholder': 'Votre adresse personnelle'
            }),
        }
