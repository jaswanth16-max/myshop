from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Order


class RegisterForm(UserCreationForm):

    email = forms.EmailField(
        required=True
    )

    class Meta:

        model = User

        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]


class CheckoutForm(forms.ModelForm):

    class Meta:

        model = Order

        fields = [
            "full_name",
            "email",
            "address",
            "city",
            "state",
            "pincode",
            "phone",
            "payment_method",
        ]

        widgets = {
            "address": forms.Textarea(attrs={"rows": 4, "placeholder": "House number, street, area"}),
            "full_name": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel", "placeholder": "Phone number"}),
            "city": forms.TextInput(attrs={"autocomplete": "address-level2", "placeholder": "City"}),
            "state": forms.TextInput(attrs={"autocomplete": "address-level1", "placeholder": "State"}),
            "pincode": forms.TextInput(attrs={"autocomplete": "postal-code", "placeholder": "PIN code"}),
            "payment_method": forms.Select(),
        }