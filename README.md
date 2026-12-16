# ☄️ NASA Near-Earth Asteroid Monitoring System

An interactive **2D asteroid monitoring and orbital visualization system** developed using NASA Near-Earth Asteroid data, Python, and Applied Mathematics.

The project combines asteroid data analysis, matrix operations, vector mathematics, and interactive visualization to explore asteroid characteristics, positions, and orbital paths.

---

## 🌌 Project Overview

Asteroids are rocky objects that orbit the Sun. Some pass relatively close to Earth and are classified as Near-Earth Objects (NEOs).

This project explores how NASA asteroid data can be transformed into meaningful information through data analysis, mathematical modeling, and interactive two-dimensional visualization.

The final system provides an environment for exploring asteroid orbital paths, positions, and movement.

## 🎯 Problem Statement

Raw asteroid datasets contain numerous numerical measurements and orbital characteristics that can be difficult to interpret.

This project aims to make asteroid information easier to understand through data processing, mathematical computations, and interactive 2D visualization.

## 🎯 Project Objectives

- Analyze NASA Near-Earth Asteroid data.
- Process and explore asteroid measurements.
- Investigate asteroid physical and orbital characteristics.
- Apply matrices and vectors in computational modeling.
- Represent asteroid positions using a two-dimensional coordinate system.
- Visualize orbital paths and movement directions.
- Develop an interactive asteroid monitoring environment.

## 🛰️ Dataset

**Source:** NASA Near-Earth Asteroid data.

The project uses asteroid information containing physical measurements, close-approach information, and orbital characteristics.

Relevant attributes may include:

| Attribute | Description |
|---|---|
| Diameter | Estimated asteroid diameter |
| Semi-major axis | Size of the orbital ellipse |
| Eccentricity | Shape of the orbit |
| Inclination | Orbital tilt |
| Close-approach distance | Close-approach measurement |
| Relative velocity | Relative approach speed |

The exact columns depend on the selected dataset.

Dataset directory: `02_Data/`

## 🧮 Applied Mathematics

Applied mathematics is an important part of this project.

### 1. Vectors

Vectors represent quantities with magnitude and direction.

They are used to represent asteroid positions and movement.

### 2. Matrices

Matrices organize and transform numerical coordinates.

A 2D rotation matrix is:

\[
R(\theta)=
\begin{bmatrix}
\cos\theta & -\sin\theta\\
\sin\theta & \cos\theta
\end{bmatrix}
\]

The transformed coordinate is:

\[
P'=RP
\]

### 3. Euclidean Distance

Distance calculations help determine the separation between two positions in a two-dimensional coordinate system.

### 4. Orbital Mathematics

Orbital parameters such as semi-major axis and eccentricity help represent elliptical orbital paths.

## 🖥️ System Architecture

The project contains three main Python files.

### 1. main_g1.py

**Main 2D asteroid monitoring application.**

Responsible for the primary orbital visualization and interactive exploration of asteroid positions and trajectories.

### 2. math_engine.py

**Mathematical computation module.**

Supports the mathematical calculations and coordinate operations used by the main application.

### 3. data_loader_g1.py

**Streamlit-based data-loading application.**

Provides an interactive interface for loading asteroid datasets, uploading CSV files, and exploring asteroid information.

## ✨ Key Features

- Interactive 2D asteroid orbital visualization.
- Asteroid position representation.
- Orbital path visualization.
- Movement direction indicators.
- Exploration of asteroid information.
- CSV dataset upload and loading.
- Mathematical coordinate computations.
- Matrix and vector applications.

## 🛠️ Technologies Used

- Python
- NumPy
- Pandas
- Matplotlib
- Streamlit
- Plotly (if used)
- NASA Near-Earth Asteroid data
- Applied Mathematics
- Matrix and Vector Operations

## 📂 Repository Structure

```text
NASA-Asteroid-Monitoring-System/
│
├── README.md
│
├── 01_Documentation/
│   └── PROJECT_DOCUMENTATION.md
│
├── 02_Data/
│
├── 03_Notebooks/
│
├── 04_Source_Code/
│   ├── main_g1.py
│   ├── math_engine.py
│   └── data_loader_g1.py
│
├── 05_Results/
│
├── 06_Presentation/
│
├── requirements.txt
└── .gitignore
```

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/YOUR-USERNAME/NASA-Asteroid-Monitoring-System.git
```

Enter the project directory:

```bash
cd NASA-Asteroid-Monitoring-System
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## 🚀 Running the Applications

### Application 1 — 2D Asteroid Monitoring System

The main application uses `main_g1.py` together with `math_engine.py`.

Run:

```bash
python 04_Source_Code/main_g1.py
```

Both Python files must be available in the same source-code directory.

### Application 2 — Streamlit Data Loader

The dataset-loading application runs separately.

Run:

```bash
streamlit run 04_Source_Code/data_loader_g1.py
```

Use the application's CSV upload functionality to load the required asteroid dataset.

## 📊 Project Workflow

1. NASA asteroid data collection.
2. Dataset preparation and preprocessing.
3. Asteroid data exploration.
4. Mathematical modeling.
5. Matrix and vector computations.
6. 2D orbital visualization.
7. Interactive asteroid exploration.
8. Results and interpretation.

## 📸 Results and Visualizations

Project screenshots and visual outputs are available in:

`05_Results/`

## 📚 Documentation

Detailed information about the problem statement, dataset, mathematical methodology, and implementation is available in:

`01_Documentation/PROJECT_DOCUMENTATION.md`

## ⚠️ Disclaimer

This is an educational data analysis and visualization project. Its simplified mathematical models and 2D visualizations are not official NASA impact predictions or professional orbital determinations.

---

**Exploring space through data, mathematics, and visualization. ☄️**
