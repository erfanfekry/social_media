from django.contrib.auth.forms import AuthenticationForm
from django import forms
from .models import *\


class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Username or phone', max_length=250, required=True,
                               widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(max_length=250, required=True,
                               widget=forms.PasswordInput(attrs={'class': 'form-control'}))


class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(max_length=100, required=True, widget=forms.PasswordInput)
    password2 = forms.CharField(max_length=100, required=True, widget=forms.PasswordInput, label='Repeat Password')

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "phone", 'photo']

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('username is taken')
        else:
            return username

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if User.objects.filter(phone=phone).exists():
            raise forms.ValidationError('phone number already exists!')
        return phone

    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password2'] != cd['password']:
            raise forms.ValidationError('Passwords don\'t match')
        else:
            return cd['password2']


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "phone", 'photo']

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.exclude(username=self.instance.username).filter(username=username).exists():
            raise forms.ValidationError('username is taken')
        else:
            return username

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if User.objects.exclude(phone=self.instance.phone).filter(phone=phone).exists():
            raise forms.ValidationError('phone number already exists!')
        return phone

    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password2'] != cd['password']:
            raise forms.ValidationError('Passwords don\'t match')
        else:
            return cd['password2']


class TicketForm(forms.Form):
    message = forms.CharField(required=True, widget=forms.TextInput(attrs={'placeholder': 'Text'}))
    name = forms.CharField(max_length=250, required=True)
    email = forms.EmailField()
    phone = forms.CharField(max_length=20, required=True)
    subject = forms.CharField()

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not phone.isnumeric():
            raise forms.ValidationError("Phone number must be numeric")
        else:
            return phone


class CreatePostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['description', 'tags']

class SearchForm(forms.Form):
    query = forms.CharField(required=True, max_length=250)

    def clean_query(self):
        query = self.cleaned_data['query']
        if len(query) < 3:
            raise forms.ValidationError('Query must be 3 to 250 characters')
        else:
            return query

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['name', 'message']