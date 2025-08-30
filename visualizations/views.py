from django.shortcuts import redirect, get_object_or_404, render
from django.http import HttpResponse
from django.conf import settings
from django.contrib import messages
from django.template.loader import render_to_string
from django.contrib.auth.decorators import login_required
from dashboards.models import Dashboard
from datasets.models import Dataset
from .models import Visualization
from .ai import generate_plot_code, infer_schema
from .sandbox import run_user_code
import os, uuid, matplotlib, traceback
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Create your views here.
def _load_df(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext in [".xls", ".xlsx"]:
            return pd.read_excel(path)
        else:
            return pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="latin-1")

@login_required
def ai_generate_viz(request, pk):
    dashboard = get_object_or_404(Dashboard, pk=pk, user=request.user)
    prompt = request.POST.get("prompt", "").strip()
    dataset_id = request.POST.get("dataset_id")

    if not prompt:
        messages.error(request, "Please enter a prompt for AI visuals generation.")
        return redirect("dashboard_detail", pk=dashboard.pk)

    # Use selected dataset or fallback to latest one in this dashboard
    if dataset_id:
        ds = get_object_or_404(Dataset, id=dataset_id, dashboard=dashboard)
    else:
        ds = dashboard.datasets.order_by("-uploaded_at").first()

    if not ds:
        messages.error(request, "Upload a dataset first.")
        return redirect("dashboard_detail", pk=dashboard.pk)

    try:
        df = _load_df(ds.file.path)
        if df.empty:
            messages.error(request, "Dataset is empty.")
            return redirect("dashboard_detail", pk=dashboard.pk)

        schema_json = infer_schema(df)
        code = generate_plot_code(prompt, schema_json)

        # Prepare output image path
        img_dir = os.path.join(settings.MEDIA_ROOT, "visualizations")
        os.makedirs(img_dir, exist_ok=True)
        filename = f"ai_{dashboard.id}_{uuid.uuid4().hex[:8]}.png"
        output_path = os.path.join(img_dir, filename)

        # Provide the execution globals
        exec_globals = {
            "df": df,
            "plt": plt,
            "sns": sns,
            "OUTPUT_PATH": output_path,
        }
        
        print("=== AI GENERATED CODE START ===")
        print(code)
        print("=== AI GENERATED CODE END ===")

        try:
            run_user_code(code, exec_globals)
        except Exception as e:
            print("Sandbox execution failed:", e)
            print(traceback.format_exc())
            raise
    

        # Ensure file got created
        if not os.path.exists(output_path):
            # If user code forgot to save, try saving current fig
            print("AI code did not save image, saving current figure manually.")
            plt.plot(df['x'], df['y'])
            plt.savefig(output_path)
        plt.close('all')

        viz = Visualization.objects.create(
            dashboard=dashboard,
            title=f"AI: {prompt[:180]}",
            image=f"visualizations/{filename}",
            code_snippet=code,
            source="ai",
        )
        messages.success(request, "AI visualization created!!")
    except Exception as e:
        print("AI viz error:", e)
        print(traceback.format_exc())
        messages.error(request, f"AI visualization failed!!: {e}")
        
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        html = render_to_string("partials/visualization_card.html", {"viz": viz}, request=request)
        return HttpResponse(html)

    return redirect("dashboard_detail", pk=dashboard.pk)

@login_required
def dashboard_detail(request, dashboard_id):
    dashboard = get_object_or_404(Dashboard, id=dashboard_id, user=request.user)
    datasets = dashboard.datasets.all()
    visualizations = dashboard.visualizations.all()

    # Build previews
    dataset_previews = []
    for ds in datasets:
        try:
            df = _load_df(ds.file.path)
            preview = df.head(5).to_html(classes="table-auto border border-gray-300 text-sm", index=False)
        except Exception as e:
            preview = f"<p class='text-red-500'>Error loading dataset: {e}</p>"
        dataset_previews.append((ds, preview))

    return render(
        request,
        "visualizations/dashboard_detail.html",
        {
            "dashboard": dashboard,
            "datasets": datasets,
            "visualizations": visualizations,
            "dataset_previews": dataset_previews,
        },
    )
    
@login_required
def delete_visualization(request, pk):
    viz = get_object_or_404(Visualization, pk=pk, dashboard__user=request.user)
    dashboard = viz.dashboard
    viz.delete()
    messages.success(request, "Visualization deleted.")
    return redirect('dashboard_detail', pk=dashboard.pk)
    