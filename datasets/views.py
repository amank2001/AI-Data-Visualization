from django.conf import settings
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from dashboards.models import Dashboard
from .forms import DatasetUploadForm
from visualizations.models import Visualization
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Create your views here.
@login_required
def upload_dataset(request, pk):
    dashboard = get_object_or_404(Dashboard, pk=pk, user=request.user)

    if request.method == "POST":
        form = DatasetUploadForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save(commit=False)
            dataset.dashboard = dashboard
            dataset.save()
            messages.success(request,"Dataset uploaded.")
            
            # === AUTO CHART GENERATION ===
            file_path = dataset.file.path
            try:
                if file_path.endswith(".csv"):
                    df = pd.read_csv(file_path)
                elif file_path.endswith((".xls", ".xlsx")):
                    df = pd.read_excel(file_path)
                else:
                    df = None

                if df is not None and not df.empty:
                    img_dir = os.path.join(settings.MEDIA_ROOT, "visualizations")
                    os.makedirs(img_dir, exist_ok=True)

                    # Correlation Heatmap (only numeric cols)
                    numeric_df = df.select_dtypes(include="number")
                    if not numeric_df.empty:
                        plt.figure(figsize=(8,6))
                        sns.heatmap(numeric_df.corr(), annot=True, cmap="coolwarm")
                        heatmap_path = os.path.join(img_dir, f"heatmap_{dataset.id}.png")
                        plt.savefig(heatmap_path)
                        plt.close()
                        Visualization.objects.create(
                            dashboard=dashboard,
                            title="Correlation Heatmap",
                            image=f"visualizations/{os.path.basename(heatmap_path)}"
                        )

                    # First numeric column histogram
                    if not numeric_df.empty:
                        col = numeric_df.columns[0]
                        plt.figure(figsize=(6,4))
                        sns.histplot(df[col], kde=True)
                        hist_path = os.path.join(img_dir, f"hist_{dataset.id}.png")
                        plt.savefig(hist_path)
                        plt.close()
                        Visualization.objects.create(
                            dashboard=dashboard,
                            title=f"Distribution of {col}",
                            image=f"visualizations/{os.path.basename(hist_path)}"
                        )

                    # Pairplot (only first few numeric cols to avoid huge plot)
                    if numeric_df.shape[1] >= 2:
                        sns.pairplot(numeric_df.iloc[:, :3])
                        pairplot_path = os.path.join(img_dir, f"pairplot_{dataset.id}.png")
                        plt.savefig(pairplot_path)
                        plt.close()
                        Visualization.objects.create(
                            dashboard=dashboard,
                            title="Pairplot of first numeric columns",
                            image=f"visualizations/{os.path.basename(pairplot_path)}"
                        )

            except Exception as e:
                print(f"Error generating charts: {e}")
                
            return redirect("dashboard_detail", pk=dashboard.pk)
    else:
        form = DatasetUploadForm()
        

    return render(request, "datasets/upload_dataset.html", {
        "form": form,
        "dashboard": dashboard
    })