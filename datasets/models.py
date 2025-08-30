from django.db import models
from dashboards.models import Dashboard

# Create your models here.
class Dataset(models.Model):
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name="datasets")
    name = models.CharField(max_length=200, null=True)
    file = models.FileField(upload_to="datasets/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name.split('/')[-1]