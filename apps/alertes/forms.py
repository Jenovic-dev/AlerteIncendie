from django import forms

from .models import AlerteIncendie


class AlerteIncendieForm(forms.ModelForm):
    class Meta:
        model = AlerteIncendie
        fields = [
            'type_incendie', 'gravite', 'adresse', 'latitude', 'longitude',
            'description', 'declarant_nom', 'declarant_telephone',
        ]
        widgets = {
            'type_incendie': forms.Select(attrs={'class': 'form-select'}),
            'gravite': forms.Select(attrs={'class': 'form-select'}),
            'adresse': forms.TextInput(attrs={'class': 'form-control'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'declarant_nom': forms.TextInput(attrs={'class': 'form-control'}),
            'declarant_telephone': forms.TextInput(attrs={'class': 'form-control'}),
        }
