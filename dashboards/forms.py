from django import forms
from .models import Dashboard
from datasets.models import Dataset

class DashboardForm(forms.ModelForm):
    class Meta:
        model = Dashboard
        fields = ["name", "description"]

class DatasetForm(forms.ModelForm):
    class Meta:
        model = Dataset
        fields = ["name", "file"]
