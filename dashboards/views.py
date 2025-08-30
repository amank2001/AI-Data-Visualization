from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Dashboard
from datasets.models import Dataset
from .forms import DashboardForm, DatasetForm
from .utils import generate_charts_for_dataset

# Create your views here.
@login_required
def dashboard_list(request):
    dashboards = Dashboard.objects.filter(user=request.user)
    return render(request, "dashboards/dashboard_list.html", {"dashboards": dashboards})

@login_required
def dashboard_create(request):
    if request.method == "POST":
        name = request.POST.get("name")
        desc = request.POST.get("description")
        Dashboard.objects.create(user=request.user, name=name, description=desc)
        return redirect("dashboard_list")
    return render(request, "dashboards/dashboard_create.html")

@login_required
def dashboard_detail(request, pk):
    dashboard = get_object_or_404(Dashboard, pk=pk, user=request.user)

    if request.method == "POST":
        form = DatasetForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save(commit=False)
            dataset.dashboard = dashboard
            dataset.save()
            messages.success(request, "Dataset uploaded.")
            generate_charts_for_dataset(dataset)

            return redirect("dashboard_detail", pk=dashboard.pk)
    else:
        form = DatasetForm()

    datasets = dashboard.datasets.all()
    visualizations = dashboard.visualizations.all()

    return render(
        request,
        "dashboards/dashboard_detail.html",
        {
            "dashboard": dashboard,
            "datasets": datasets,
            "visualizations": visualizations,
            "form": form,
        },
    )
    
def edit_dashboard(request, pk):
    dashboard = get_object_or_404(Dashboard, pk=pk)
    if request.method == "POST":
        form = DashboardForm(request.POST, instance=dashboard)
        if form.is_valid():
            form.save()
            messages.success(request, "Dashboard updated successfully.")
            return redirect("dashboard_detail", pk=dashboard.pk)
    else:
        form = DashboardForm(instance=dashboard)
    return render(request, "dashboards/edit_dashboard.html", {"form": form, "dashboard": dashboard})

def delete_dashboard(request, pk):
    dashboard = get_object_or_404(Dashboard, pk=pk)
    if request.method == "POST":
        dashboard.delete()
        messages.success(request, "Dashboard deleted.")
        return redirect("dashboard_list")
    return render(request, "dashboards/confirm_delete.html", {"object": dashboard, "type": "Dashboard"})

def delete_dataset(request, pk):
    dataset = get_object_or_404(Dataset, pk=pk)
    dashboard = dataset.dashboard
    if request.method == "POST":
        dataset.delete()
        messages.success(request, "Dataset deleted.")
        return redirect("dashboard_detail", pk=dashboard.pk)
    return render(request, "dashboards/confirm_delete.html", {"object": dataset, "type": "Dataset"})

@login_required
def logout_confirm(request):
    return render(request, "registration/logout_confirm.html")