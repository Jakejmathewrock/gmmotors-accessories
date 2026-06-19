from django import forms
from django.contrib.auth.models import User
from .models import UserProfile, Product, Category, Review, Order

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Enter Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Enter Username'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Enter Email Address'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'Enter First Name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Enter Last Name'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control bg-dark text-white border-secondary'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match!")
        return cleaned_data


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control bg-dark text-white border-secondary', 'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control bg-dark text-white border-secondary', 'placeholder': 'Password'}))


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control bg-dark text-white border-secondary'})


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone', 'address', 'city', 'state', 'zip_code', 'country', 'profile_picture']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field != 'profile_picture':
                self.fields[field].widget.attrs.update({'class': 'form-control bg-dark text-white border-secondary'})
            else:
                self.fields[field].widget.attrs.update({'class': 'form-control-file text-white'})


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'sku', 'category', 'description', 'price', 'discount_price', 'stock', 'is_featured', 'is_active', 'image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field in ['is_featured', 'is_active']:
                self.fields[field].widget.attrs.update({'class': 'form-check-input'})
            elif field == 'image':
                self.fields[field].widget.attrs.update({'class': 'form-control-file text-white'})
            else:
                self.fields[field].widget.attrs.update({'class': 'form-control bg-dark text-white border-secondary'})


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'icon_class', 'image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field == 'image':
                self.fields[field].widget.attrs.update({'class': 'form-control-file text-white'})
            else:
                self.fields[field].widget.attrs.update({'class': 'form-control bg-dark text-white border-secondary'})


class ReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(choices=[(i, str(i)) for i in range(1, 6)], widget=forms.Select(attrs={'class': 'form-select bg-dark text-white border-secondary'}))
    
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'class': 'form-control bg-dark text-white border-secondary', 'rows': 4, 'placeholder': 'Write your review here...'}),
        }


class CheckoutForm(forms.ModelForm):
    PAYMENT_CHOICES = (
        ('UPI', 'UPI ID (Simulated Scan & Pay)'),
        ('Razorpay', 'Razorpay Payments (Simulated Gateway)'),
    )
    payment_method = forms.ChoiceField(choices=PAYMENT_CHOICES, widget=forms.RadioSelect(attrs={'class': 'form-check-input'}))

    class Meta:
        model = Order
        fields = ['shipping_name', 'shipping_phone', 'shipping_address', 'shipping_city', 'shipping_state', 'shipping_zip_code', 'shipping_country']
        widgets = {
            'shipping_name': forms.TextInput(attrs={'placeholder': 'Full Name'}),
            'shipping_phone': forms.TextInput(attrs={'placeholder': 'Phone Number'}),
            'shipping_address': forms.TextInput(attrs={'placeholder': 'Shipping Address'}),
            'shipping_city': forms.TextInput(attrs={'placeholder': 'City'}),
            'shipping_state': forms.TextInput(attrs={'placeholder': 'State'}),
            'shipping_zip_code': forms.TextInput(attrs={'placeholder': 'ZIP Code'}),
            'shipping_country': forms.TextInput(attrs={'placeholder': 'Country'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field != 'payment_method':
                self.fields[field].widget.attrs.update({'class': 'form-control bg-dark text-white border-secondary'})
