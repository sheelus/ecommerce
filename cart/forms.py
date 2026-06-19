from shop import forms
from django import forms
from cart.models import Order


class Checkoutform(forms.ModelForm):
    payment_choices=(('COD','COD'),('Online','Online'))
    payment_method=forms.ChoiceField(choices=payment_choices)
    class Meta:
        model = Order
        fields=['address','phone','payment_method']
