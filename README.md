# Baldur's Gate Character Clustering

Interactive exploration and clustering of Baldur's Gate characters data. 
Both visual (portrait images) and statistical attributes.

## Description

This project clusters 2041 Baldur's Gate characters using two independent approaches:
- **Image features**: ResNet-18 (512-d) embeddings from character portraits, reduced with UMAP and clustered with the winning model.
- **Data features**: 12 numeric stats + 3 categorical fields (used only for surface-level validation), scaled with StandardScaler, clustered with the winning model on PCA-reduced feature space.
- **Model choosing**: Comparing results of K-Means, Agglomerative Clustering and HDBSCAN, using Silhouette Score as metric.

Four Streamlit pages: Data Browser, Clusters, Cluster Profile, and Anomalies.

## Structure

```
app.py                       # Streamlit entry point (page navigation)
01_data_preprocessing.ipynb  # Data preprocessing step
02_eda.ipynb                 # Exploratory data analysis
03_image_prep.ipynb          # Image preparation steps
04_clustering.ipynb          # Clustering for images and table
data/                        # Raw character JSONL data + .parquet files produced by notebooks
pages/                       # App pages
portraits/   #ignored        # Character portrait images
var/         #ignored        # Temporary/computed artifacts
```

## Setup

Before starting, you have to obtain characters' portraits and put them into `portraits/` folder:  
[portraits.zip - Google Drive](https://drive.google.com/file/d/1p37zu9Obg7s90NlXUza_43wznqWBYXMJ/view?usp=sharing)

```
uv sync
uv run streamlit run app.py
```
Repository contains all produced .parquet files, but lacks contents of `var/`, which are blended cluster images.  
Run `04_clustering.ipynb` to create them.

Note:
- App technically would run without `var/`, it just would not display images on Cluster Profile page.
