# CAD Dataset Visualizer

A **Streamlit** app for exploring operation-level CAD datasets:
- View step-wise JSON & STL
- Inspect operation sequences and entities
- Plot global stats (difficulty, operation frequency)
- Lightweight, zero-backend

---

## 📦 Project Structure

```
cad_dataset/
 ├── info_and_full/          # full model info (e.g., model.stl, group_info.txt)
 ├── json/                   # {model_id}.json (param/ops sequences)
 ├── op_step/                # per-step op images (e.g., location.png)
 ├── single_step/            # per-step shape images (e.g., 3D_isometric.png)
 ├── difficulty.csv          # difficulty scores (final_score, geometry_score, constraint_score, group_index)
 ├── op_des.csv              # operation descriptions (optional)
 ├── shape_des.csv           # shape descriptions (optional)
App.py                       # main Streamlit app
op_cad_visualizer.html       # optional exported HTML
requirements.txt             # Python deps
```

> **Note**  
> `App.py` expects a base path like `BASE_PATH = ".../cad_dataset"` and uses:
> - `PATH_JSON = BASE_PATH/json`
> - `PATH_SINGLE_STEP = BASE_PATH/single_step`
> - `PATH_OP_STEP = BASE_PATH/op_step`
> - `PATH_INFO = BASE_PATH/info_and_full`
> - `PATH_DIFFICULTY = BASE_PATH/difficulty.csv`

---

## 🚀 Quick Start

### 1) Create environment
```bash
conda create -n cadvis python=3.10 -y
conda activate cadvis
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) Set dataset path
Edit the first few lines of `App.py`:
```python
BASE_PATH = "/ABSOLUTE/PATH/TO/cad_dataset"
```

### 4) Run the app
```bash
streamlit run App.py
```
Open the URL displayed (e.g. `http://localhost:8501`).

---

## ✨ Features

| Function | Description |
|-----------|--------------|
| **Model Browser** | Select model ID from `json/`, auto-load related step images and STL. |
| **3D Preview** | Interactive STL render using Plotly Mesh3D. |
| **Timeline View** | Step-by-step display (Sketch, Extrude, Revolve, Cut, Fillet, Chamfer). |
| **Operation Details** | Shows Boolean type, entity counts (Line/Arc/Circle). |
| **Global Stats** | Histogram and difficulty distribution from `difficulty.csv`. |
| **Export** | Save rendered dashboard as HTML (`op_cad_visualizer.html`). |

---

## 🗂️ File Conventions

- `json/{model_id}.json` — serialized operation sequence  
- `info_and_full/{model_id}/model.stl` — full CAD mesh  
- `info_and_full/{model_id}/group_info.txt` — step → op mapping  
- `single_step/{model_id}/stepX/3D_isometric.png` — step view  
- `op_step/{model_id}/stepX/location.png` — op location preview  
- `difficulty.csv` — includes `group_index` and scores  

---


## 🧱 Troubleshooting

- **No models found** → check `BASE_PATH` and `json/` existence.  
- **No STL render** → verify `model.stl` under `info_and_full/{model_id}/`.  
- **Missing visuals** → ensure PNGs in `single_step/` and `op_step/`.  
- **Color issues** → check your `NEON` hex codes are valid (`#RRGGBB`).  

---

## 🧩 Example Folder Layout

```
cad_dataset/
 ├── json/
 │   └── 0001.json
 ├── info_and_full/0001/
 │   ├── model.stl
 │   └── group_info.txt
 ├── single_step/0001/step0/3D_isometric.png
 ├── op_step/0001/step0/location.png
 └── difficulty.csv
```

