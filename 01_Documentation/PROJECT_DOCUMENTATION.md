# NASA Near-Earth Asteroid Monitoring & Collision Simulator

## 1. Project Introduction

This project focuses on analyzing and monitoring Near-Earth Asteroids (NEAs) using NASA asteroid data, Python programming, data analysis, and applied mathematics.

The project combines asteroid data processing with mathematical modeling and interactive visualization to explore asteroid characteristics, orbital behavior, positions, and movement.

The objective is to connect theoretical mathematical concepts with practical applications in space science and computational simulation.

## 2. Problem Statement

NASA asteroid datasets contain numerous measurements and orbital characteristics. However, raw numerical data can be difficult to interpret without appropriate processing, analysis, and visualization.

This project addresses this challenge by developing a system that processes asteroid information and presents it through mathematical computations and interactive visual simulations.

## 3. Project Objectives

- Analyze NASA Near-Earth Asteroid data.
- Process and organize asteroid measurements.
- Explore important physical and orbital characteristics.
- Apply matrices and vectors to computational modeling.
- Calculate asteroid positions and movement.
- Visualize asteroid orbital paths.
- Develop an interactive asteroid monitoring and simulation environment.
- Explore potential close-approach and collision scenarios through simplified mathematical models.

## 4. Dataset Description

The project uses NASA Near-Earth Asteroid information.

The processed dataset includes asteroid identifiers, physical measurements, close-approach information, and orbital properties.

Important fields used or considered in the analysis include:

| Column | Description |
|---|---|
| des | Asteroid designation |
| cd | Close-approach date |
| dist | Close-approach distance |
| v_rel | Relative velocity |
| diameter | Estimated asteroid diameter |
| pha | Potentially hazardous asteroid indicator |
| a | Orbital semi-major axis |
| e | Orbital eccentricity |

The exact columns depend on the selected NASA dataset and merged CSV.

Dataset location: `02_Data/`

## 5. Data Processing and Analysis

The project uses Python Pandas and NumPy for working with asteroid information.

The processing workflow includes:

1. Loading the asteroid dataset.
2. Cleaning and standardizing column names.
3. Handling missing or unavailable values.
4. Converting relevant measurements into numerical formats.
5. Extracting asteroid characteristics.
6. Selecting asteroid records for monitoring and visualization.

## 6. Applied Mathematics

Applied mathematics is an important part of this project.

### 6.1 Vectors

Vectors represent quantities that have both magnitude and direction.

In the simulation, vectors are used to represent:

- Asteroid position.
- Movement direction.
- Velocity.
- Changes in position over time.

A simplified position update is:

P(t + Δt) = P(t) + VΔt

Where:

- P(t) = Current position.
- V = Velocity vector.
- Δt = Time interval.

### 6.2 Matrices

Matrices are used to organize numerical transformations and calculations.

The simulation uses transformation matrices to manipulate asteroid coordinates.

A two-dimensional rotation around the Z-axis can be represented by:

Rz(θ) =

[ cos θ  -sin θ  0  0 ]

[ sin θ   cos θ  0  0 ]

[   0       0    1  0 ]

[   0       0    0  1 ]

A translation matrix represents movement in three-dimensional space.

These transformations can be combined through matrix multiplication:

T = Translation × Rotation

The homogeneous 4 × 4 matrix representation makes it possible to combine rotation and translation into a single transformation.

### 6.3 Distance Calculation

Euclidean distance is used to measure the separation between two positions.

For two three-dimensional points:

A = (x1, y1, z1)

B = (x2, y2, z2)

Distance = √[(x2-x1)² + (y2-y1)² + (z2-z1)²]

### 6.4 Collision Threshold

A simplified collision condition compares the distance between two objects with their combined radii.

Collision threshold = Earth radius + Asteroid radius

This is an educational simulation condition, not a complete real-world impact prediction.

## 7. Simulation Development

The project includes a three-dimensional simulation developed using Python and VPython.

The simulation represents:

- Earth.
- Atmospheric visualization.
- Asteroid position.
- Asteroid trajectory.
- Movement direction.
- Live simulation status.
- Start and pause controls.
- Reset functionality.
- Adjustable simulation parameters.

The simulation also uses numerical calculations to update object positions over time.

## 8. Interactive Asteroid Visualization

The project also includes a two-dimensional asteroid orbital visualization developed using Streamlit and Plotly.

Its functionality includes:

- Loading the processed asteroid dataset.
- Supporting dataset upload.
- Selecting asteroid records.
- Displaying orbital paths using orbital characteristics.
- Visualizing asteroid positions.
- Displaying selected asteroid properties.

## 9. Mathematical Limitations

The simulation is an educational computational model.

Its simplified calculations do not represent a complete professional orbital propagation system.

Accurate asteroid impact prediction requires more advanced orbital mechanics, gravitational modeling, uncertainty analysis, and validated observational data.

## 10. Technologies Used

- Python
- NumPy
- Pandas
- Matplotlib
- VPython
- Streamlit
- Plotly
- Jupyter Notebook
- NASA Near-Earth Asteroid Data

## 11. Project Workflow

1. NASA asteroid data collection.
2. Dataset preparation and preprocessing.
3. Exploratory data analysis.
4. Mathematical modeling.
5. Matrix and vector computations.
6. Simulation development.
7. Interactive orbital visualization.
8. Results and interpretation.

## 12. Expected Learning Outcomes

- Practical application of matrices and vectors.
- Understanding numerical computation.
- Experience with scientific visualization.
- Working with real-world astronomical datasets.
- Connecting data science with applied mathematics.
- Understanding the fundamentals of computational simulation.

## 13. Disclaimer

This project is developed for educational and academic purposes. It is not an official NASA planetary defense system and must not be used to determine actual asteroid impact probabilities or predict real-world collisions.
