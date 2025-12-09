from django import forms
from .models import Guest, Service

class AssignServiceForm(forms.Form):
    guest = forms.ModelChoiceField(
        queryset=Guest.objects.all(),
        label="Клиент",
        empty_label="Выберите клиента"
    )
    service = forms.ModelChoiceField(
        queryset=Service.objects.all(),
        label="Услуга",
        empty_label="Выберите услугу"
    )
    quantity = forms.IntegerField(min_value=1, initial=1, label="Количество")
    service_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Дата оказания"
    )