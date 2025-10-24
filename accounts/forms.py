from django import forms
from .models import User
from django.contrib.auth.forms import UserCreationForm

TIER_CHOICES = (
    ("1999", "₹1999 - Rank 1"),
    ("2999", "₹2999 - Rank 2"),
    ("5999", "₹5999 - Rank 3"),
)

class RegistrationForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=30, required=False)
    referral_code = forms.CharField(max_length=20, required=False)  # Only in form, not in model
    tier = forms.ChoiceField(choices=TIER_CHOICES)

    class Meta:
        model = User
        # Do NOT include referral_code here since it's not a model field
        fields = ("username", "full_name", "email", "phone", "password1", "password2", "tier")

    def clean_referral_code(self):
        code = (self.cleaned_data.get("referral_code") or "").strip()
        if not code:
            return ""
        try:
            User.objects.get(referral_code=code)
        except User.DoesNotExist:
            raise forms.ValidationError("Referral code not found.")
        return code
