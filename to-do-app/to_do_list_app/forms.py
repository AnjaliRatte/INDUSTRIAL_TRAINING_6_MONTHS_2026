from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User,Task
from django.contrib.auth.forms import AuthenticationForm


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task

        fields = [
            'title',
            'description',
            'priority',
            'due_date',
            'due_time',
        ]

        widgets = {
            'due_date': forms.DateInput(
                attrs={
                    'type': 'date'
                }
            ),

            'due_time': forms.TimeInput(
                attrs={
                    'type': 'time'
                }
            ),
        }

class SignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email'
        ]


class LoginForm(AuthenticationForm):
    pass