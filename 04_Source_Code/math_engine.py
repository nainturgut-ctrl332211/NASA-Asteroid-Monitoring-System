
import numpy as np


# ==========================================
# 1. EARTH AND ASTEROID SETTINGS
# ==========================================

EARTH_RADIUS = 1.0
ASTEROID_RADIUS = 0.06


# ==========================================
# 2. POSITION AND VELOCITY VECTORS
# ==========================================

def create_position(x, y, z):
    return np.array([x, y, z], dtype=float)


def create_velocity(vx, vy, vz):
    return np.array([vx, vy, vz], dtype=float)


# ==========================================
# 3. ROTATION MATRIX
# ==========================================

def rotation_matrix_z(angle_degrees):

    angle = np.radians(angle_degrees)

    rotation = np.array([
        [np.cos(angle), -np.sin(angle), 0],
        [np.sin(angle),  np.cos(angle), 0],
        [0,              0,             1]
    ])

    return rotation


# ==========================================
# 4. TRANSLATION MATRIX
# ==========================================

def translation_matrix(dx, dy, dz):

    translation = np.array([
        [1, 0, 0, dx],
        [0, 1, 0, dy],
        [0, 0, 1, dz],
        [0, 0, 0, 1]
    ])

    return translation


# ==========================================
# 5. COMBINED MATRIX TRANSFORMATION
# ==========================================

def transform_position(position, angle, dx, dy, dz):

    rotation = rotation_matrix_z(angle)

    # Convert rotation into homogeneous 4x4 form
    rotation_4d = np.eye(4)
    rotation_4d[:3, :3] = rotation

    translation = translation_matrix(dx, dy, dz)

    # Matrix multiplication: translation AFTER rotation
    combined = translation @ rotation_4d

    position_4d = np.append(position, 1)

    new_position = combined @ position_4d

    return new_position[:3]


# ==========================================
# 6. UPDATE ASTEROID POSITION
# ==========================================

def update_position(position, velocity, dt):

    new_position = position + velocity * dt

    return new_position


# ==========================================
# 7. DISTANCE FROM EARTH
# ==========================================

def calculate_distance(position):

    distance = np.linalg.norm(position)

    return distance


# ==========================================
# 8. COLLISION DETECTION
# ==========================================

def detect_collision(position):

    distance = calculate_distance(position)

    collision_distance = EARTH_RADIUS + ASTEROID_RADIUS

    return distance <= collision_distance


# ==========================================
# 9. CLOSEST APPROACH OF A STRAIGHT PATH
# ==========================================

def closest_approach(position, velocity):

    speed_squared = np.dot(velocity, velocity)

    if speed_squared == 0:
        return position.copy()

    time = -np.dot(position, velocity) / speed_squared

    time = max(0, time)

    closest_position = position + velocity * time

    return closest_position


# ==========================================
# 10. TEST OUR MATHEMATICS
# ==========================================

if __name__ == "__main__":

    position = create_position(5, 3, 2)

    velocity = create_velocity(-0.5, -0.3, -0.2)

    print("\nASTEROID MATHEMATICAL ENGINE")
    print("-" * 40)

    print("Initial Position:", position)

    print("Velocity:", velocity)

    rotated = rotation_matrix_z(45) @ position

    print("Position after 45-degree rotation:", rotated)

    transformed = transform_position(
        position, 45, 2, 1, 0
    )

    print("After rotation and translation:", transformed)

    new_position = update_position(position, velocity, 2)

    print("Position after 2 seconds:", new_position)

    distance = calculate_distance(position)

    print("Distance from Earth:", distance)

    closest = closest_approach(position, velocity)

    print("Closest approach position:", closest)

    collision = detect_collision(new_position)

    print("Collision detected:", collision)

    print("\nMATHEMATICAL ENGINE TEST COMPLETED")
