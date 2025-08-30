import os
import io
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import folium
from django.core.files.base import ContentFile
from visualizations.models import Visualization

def summarize_dataset(df: pd.DataFrame) -> str:
    """Generate a simple text summary of the dataset."""
    summary = []
    summary.append(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")
    summary.append("\nColumns:")
    for col in df.columns:
        summary.append(f"- {col} ({df[col].dtype})")
    return "\n".join(summary)

def generate_charts_for_dataset(dataset):
    """Create default charts + dataset summary when a dataset is uploaded."""
    file_path = dataset.file.path
    ext = os.path.splitext(file_path)[1].lower()

    # Load dataset
    if ext in [".xls", ".xlsx"]:
        df = pd.read_excel(file_path)
    else:
        try:
            df = pd.read_csv(file_path, encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(file_path, encoding="latin-1")

    dashboard = dataset.dashboard

    # 1. Dataset Summary
    summary = summarize_dataset(df)
    Visualization.objects.create(
        dashboard=dashboard,
        title="Dataset Summary",
        description=summary,
    )

    # 2. Example Chart: histogram for first numeric column
    num_cols = df.select_dtypes(include="number").columns
    if len(num_cols) > 0:
        col = num_cols[0]
        plt.figure()
        sns.histplot(df[col].dropna(), kde=True)
        plt.title(f"Distribution of {col}")
        buf = io.BytesIO()
        plt.savefig(buf, format="png")
        plt.close()
        viz = Visualization(dashboard=dashboard, title=f"Histogram of {col}")
        viz.image.save(f"{col}_hist.png", ContentFile(buf.getvalue()), save=True)

    # 3. Map Support (auto-detect lat/lon columns)
    lat_cols = [c for c in df.columns if "lat" in c.lower()]
    lon_cols = [c for c in df.columns if "lon" in c.lower() or "lng" in c.lower()]
    if lat_cols and lon_cols:
        lat, lon = lat_cols[0], lon_cols[0]
        m = folium.Map(location=[df[lat].mean(), df[lon].mean()], zoom_start=4)
        for _, row in df[[lat, lon]].dropna().iterrows():
            folium.Marker([row[lat], row[lon]]).add_to(m)
        viz = Visualization(dashboard=dashboard, title="Map Visualization")
        viz.map_html = m._repr_html_()
        viz.save()

    return df
