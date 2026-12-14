from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Product, Order, CustomerProfile


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'category', 'price', 'stock', 'suitable_for',
            'expiration_date', 'size', 'season', 'color',
            'purpose', 'effect', 'sound'
        ]
        widgets = {
            'expiration_date': forms.DateInput(attrs={'type': 'date'}),
        }


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['client', 'date', 'status', 'total_sum', 'delivery_address', 'items']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'items': forms.Textarea(attrs={'rows': 3}),
        }


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")
    delivery_address = forms.CharField(max_length=255, required=True, label="Адрес доставки")

    class Meta:
        model = User
        fields = ('username', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile, _ = CustomerProfile.objects.get_or_create(user=user)
            profile.delivery_address = self.cleaned_data['delivery_address']
            profile.save()
        return user


class ProfileForm(forms.Form):
    email = forms.EmailField(required=True, label="Email")
    delivery_address = forms.CharField(max_length=255, required=True, label="Адрес доставки")


class CheckoutForm(forms.Form):
    delivery_address = forms.CharField(max_length=255, required=True, label="Адрес доставки")


class StockReceiveForm(forms.Form):
    product = forms.ModelChoiceField(queryset=Product.objects.all(), label="Товар")
    quantity = forms.IntegerField(min_value=1, label="Количество")
    remark = forms.CharField(max_length=255, required=False, label="Примечание")