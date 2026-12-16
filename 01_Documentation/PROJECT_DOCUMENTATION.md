# NASA Near-Earth Asteroid Monitoring System
## Project Documentation

## 1. Project Introduction

This project focuses on monitoring and visualizing Near-Earth Asteroids (NEAs) using NASA asteroid data, Python programming, data analysis, and applied mathematics.

The system provides an interactive **2D asteroid orbital visualization** that helps users explore asteroid positions, orbital paths, movement directions, and related information.

The project connects theoretical mathematical concepts with practical applications in data science, computational mathematics, and space science.

## 2. Problem Statement

NASA asteroid datasets contain numerous numerical measurements and orbital characteristics. However, raw numerical data can be difficult to understand without appropriate processing, mathematical interpretation, and visualization.

This project addresses this challenge by developing a 2D asteroid monitoring system that transforms asteroid data into an interactive visual environment.

Users can explore asteroid orbital paths, investigate their positions, and understand their movement through mathematical computations.

## 3. Project Objectives

- Analyze NASA Near-Earth Asteroid data.
- Process and organize asteroid measurements.
- Explore asteroid physical and orbital characteristics.
- Apply matrices and vectors in computational modeling.
- Represent asteroid positions in a two-dimensional coordinate system.
- Visualize asteroid orbital paths and movement directions.
- Develop interactive asteroid monitoring functionality.
- Make astronomical data easier to understand through visualization.

## 4. Dataset Description

**Data source:** NASA Near-Earth Asteroid data.

The project uses asteroid information containing physical measurements, orbital characteristics, and other astronomical attributes.

Depending on the selected dataset, relevant attributes may include:

| Attribute | Description |
|---|---|
| Asteroid designation | Unique asteroid identification |
| Diameter | Estimated asteroid diameter |
| Semi-major axis | Size of the orbital ellipse |
| Eccentricity | Shape of the orbit |
| Inclination | Orbital tilt |
| Close-approach distance | Distance during a close approach |
| Relative velocity | Relative speed during a close approach |
| Potentially hazardous indicator | Hazard classification information |

The actual dataset columns depend on the uploaded NASA CSV.

Dataset location: `02_Data/`

## 5. Data Processing and Analysis

Python libraries are used to process and explore the asteroid dataset.

The workflow includes:

1. Loading the asteroid dataset.
2. Examining dataset structure and columns.
3. Handling missing values where necessary.
4. Converting relevant measurements into numerical formats.
5. Selecting asteroid records for visualization.
6. Preparing orbital parameters for mathematical calculations.

## 6. Applied Mathematics

Applied mathematics is a central component of this project.

### 6.1 Vectors

Vectors represent quantities with magnitude and direction.

In this project, vectors can represent:

- Asteroid position.
- Movement direction.
- Velocity.
- Changes in position.

A simplified position update is:

\[
P(t+\Delta t)=P(t)+V\Delta t
\]

Where:

- \(P(t)\) = Current position.
- \(V\) = Velocity vector.
- \(\Delta t\) = Time interval.

### 6.2 Matrices

Matrices organize and transform numerical coordinates.

A two-dimensional rotation matrix is:

\[
R(\theta)=
\begin{bmatrix}
\cos\theta & -\sin\theta\\
\sin\theta & \cos\theta
\end{bmatrix}
\]

The transformed position is:

\[
P'=RP
\]

Where:

- \(R\) = Rotation matrix.
- \(P\) = Original position vector.
- \(P'\) = Transformed position vector.

Matrix multiplication allows mathematical transformations to be applied systematically to coordinate data.

### 6.3 Euclidean Distance

Euclidean distance calculates the separation between two points in a two-dimensional coordinate system.

For:

\[
A=(x_1,y_1), \quad B=(x_2,y_2)
\]

The distance is:

\[
d=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}
\]

### 6.4 Orbital Mathematics

Orbital characteristics such as semi-major axis and eccentricity can be used to represent elliptical orbital paths.

The mathematical representation helps visualize the relationship between an asteroid and its orbital trajectory.

The actual calculations depend on the orbital model implemented in the source code.

## 7. System Architecture

The project contains three main Python source files.

### 7.1 main_g1.py

This is the main Python application for the 2D asteroid monitoring and orbital visualization system.

Its role is to:

- Display the two-dimensional orbital environment.
- Represent asteroid positions.
- Visualize orbital paths.
- Display movement direction.
- Support interactive exploration of orbital locations and asteroid information.

### 7.2 math_engine.py

This file contains mathematical functionality used by the main application.

Its role includes the mathematical calculations and coordinate operations required by the implemented visualization.

It connects applied mathematical concepts with the computational representation of asteroid movement and positions.

### 7.3 data_loader_g1.py

This file contains the Streamlit-based interactive data-loading and exploration application.

Its role is to:

- Load asteroid datasets.
- Support CSV file uploads.
- Process asteroid information.
- Provide an interactive interface for exploring dataset information and visualizations.

## 8. Two-Dimensional Visualization

The final system uses a two-dimensional visualization rather than a three-dimensional simulation.

The 2D environment represents asteroid orbital paths and positions on a coordinate plane.

The visualization is intended to make orbital information easier to explore and understand.

Interactive functionality includes exploring orbital locations and inspecting relevant asteroid information, according to the implemented application features.

## 9. Project Workflow

1. Obtain NASA Near-Earth Asteroid data.
2. Load and prepare the dataset.
3. Explore asteroid measurements and orbital characteristics.
4. Apply mathematical computations.
5. Use matrix and vector operations where required.
6. Calculate and represent orbital positions.
7. Display asteroid trajectories in a 2D environment.
8. Explore the results through interactive visualization.

## 10. Technologies Used

- Python
- NumPy
- Pandas
- Matplotlib
- Streamlit
- Plotly (if used in the application)
- Jupyter Notebook
- NASA Near-Earth Asteroid data
- Applied Mathematics
- Matrix and Vector Operations

## 11. Mathematical and Scientific Limitations

The project is an educational data analysis and visualization system.

A two-dimensional orbital representation is a simplified visualization of astronomical motion. It does not fully represent three-dimensional orbital mechanics, gravitational perturbations, measurement uncertainties, or professional impact prediction.

Visualized orbital paths and calculated positions should not be treated as official NASA predictions.

## 12. Learning Outcomes

This project demonstrates the practical connection between:

- Data Science and astronomical datasets.
- Applied Mathematics and programming.
- Matrix transformations and coordinate systems.
- Vector mathematics and movement representation.
- Python programming and scientific visualization.
- Interactive data exploration and computational modeling.

## 13. Disclaimer

This project is developed for educational and academic purposes. It is not an official NASA monitoring system, professional orbital determination tool, or planetary defense system.
