from django import forms
from .models import Dataset

class DatasetUploadForm(forms.ModelForm):
    class Meta:
        model = Dataset
        fields = ['name','file']
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "w-full p-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
            }),
            "file": forms.ClearableFileInput(attrs={
                "class": "w-full p-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
            }),
        }
