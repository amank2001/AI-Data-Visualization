from django.db import models
from dashboards.models import Dashboard

# Create your models here.
class Visualization(models.Model):
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name="visualizations")
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to="visualizations/")
    code_snippet = models.TextField(blank=True)          
    source = models.CharField(max_length=50, default="auto") 
    created_at = models.DateTimeField(auto_now_add=True)
    map_html = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.title
