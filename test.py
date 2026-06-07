import os
import sys
import numpy as np
from PIL import Image

def load_source_panorama(file_path):
    """
    Loads a PNG image using Pillow and converts it to a NumPy array.
    Ensures color formats match standard RGB profiles.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Could not find the file: {file_path}")

    pil_img = Image.open(file_path)

    # Force conversion to standard 8-bit RGB if grayscale or RGBA
    if pil_img.mode != "RGB":
        pil_img = pil_img.convert("RGB")

    img_array = np.array(pil_img)
    h, w, c = img_array.shape
    print(f"Successfully loaded panorama: {w}x{h} pixels ({c} channels)")
    return img_array

def sample_from_panorama(src_img, x, y, z):
    """
    Trigonometric Core Engine:
    Maps custom 3D vector grids directly onto 2D equirectangular pixels.
    """
    h_pan, w_pan, _ = src_img.shape

    # Step 1: Cartesian (X,Y,Z) to Spherical Coordinate Angles (Radians)
    # phi maps horizontal rotation (longitude): range -pi to +pi
    phi = np.arctan2(x, z)

    # theta maps vertical elevation (latitude): range -pi/2 to +pi/2
    radius = np.sqrt(x**2 + y**2 + z**2)
    theta = np.arcsin(y / radius)

    # Step 2: Normalize Angles to UV Space (Range: 0.0 to 1.0)
    u_norm = 0.5 + (phi / (2.0 * np.pi))
    v_norm = 0.5 - (theta / np.pi) # Inverted so up matches top of image

    # Step 3: Convert UV to Discrete Pixel Integer Indices
    # Use modulo (%) on X to seamlessly wrap pixels horizontally at the 360 seam
    map_x = (u_norm * w_pan).astype(np.int32) % w_pan
    # Clamp Y to protect against floating-point edge rounding out-of-bounds
    map_y = np.clip(v_norm * h_pan, 0, h_pan - 1).astype(np.int32)

    # Step 4: Extract array matrix values
    output_array = src_img[map_y, map_x]
    return output_array

def flatten_panorama_view(src_img, out_w=1280, out_h=720, fov=90):
    """
    Calculates a single flat perspective snapshot view from the sphere
    simulating a standard, distortion-free camera view.
    """
    print(f"Flattening image to rectilinear view ({out_w}x{out_h}, FOV: {fov}°)...")

    # Calculate focal lens distance along the Z axis from FOV angle
    fov_rad = np.radians(fov)
    focal_length = 0.5 * out_w / np.tan(fov_rad / 2.0)

    # Build destination pixel grids
    u_indices = np.arange(out_w)
    v_indices = np.arange(out_h)
    u_grid, v_grid = np.meshgrid(u_indices, v_indices)

    # Offset grid coordinates so origin (0,0) is centered on the lens
    x_vectors = u_grid - (out_w / 2.0)
    y_vectors = (out_h / 2.0) - v_grid # Invert Y axis
    z_vectors = np.ones_like(x_vectors) * focal_length

    # Remap vectors using core algorithm
    flat_view_array = sample_from_panorama(src_img, x_vectors, y_vectors, z_vectors)
    return flat_view_array

def generate_cubemap_faces(src_img, face_size=1024):
    """
    Calculates 6 separate coordinate grids facing the cardinal axes
    to extract native cubemap sides for 3D engine layouts.
    """
    print(f"Generating 6 cubemap faces at {face_size}x{face_size} resolution...")

    # Create normalized square face grid ranging from -1.0 to 1.0
    linspace_range = np.linspace(-1.0, 1.0, face_size)
    u, v = np.meshgrid(linspace_range, -linspace_range)
    ones = np.ones_like(u)

    # Define distinct vector maps representing each target cube face direction
    face_vectors = {
        "px": (ones, v, -u),   # Right (+X)
        "nx": (-ones, v, u),   # Left (-X)
        "py": (u, ones, -v),   # Top (+Y)
        "ny": (u, -ones, v),   # Bottom (-Y)
        "pz": (u, v, ones),    # Front (+Z)
        "nz": (-u, v, -ones)   # Back (-Z)
    }

    cubemap_results = {}
    for face_name, (x, y, z) in face_vectors.items():
        print(f" Processing face matrix: {face_name}...")
        face_array = sample_from_panorama(src_img, x, y, z)
        cubemap_results[face_name] = face_array

    return cubemap_results

if __name__ == "__main__":
    # Check if the user passed a filename via the command line argument
    if len(sys.argv) < 2:
        print("Usage: python3 skybox_tool.py <your_panorama_image.png>")
        print("Attempting to look for default file 'grasslands_sunset_1k.png'...")
        input_filename = "grasslands_sunset_1k.png"
    else:
        input_filename = sys.argv[1]

    try:
        # 1. Initialize data pipeline
        panorama_matrix = load_source_panorama(input_filename)

        # 2. Pipeline Execution: Flatten single preview camera frame
        flat_array = flatten_panorama_view(panorama_matrix, out_w=1920, out_h=1080, fov=90)
        flat_image = Image.fromarray(flat_array)
        flat_image.save("flat_view_preview.png")
        print(" Saved file: flat_view_preview.png")

        # 3. Pipeline Execution: Process 6 separate environment directions
        cubemap_faces = generate_cubemap_faces(panorama_matrix, face_size=1024)
        for face_name, face_array in cubemap_faces.items():
            output_path = f"skybox_{face_name}.png"
            face_image = Image.fromarray(face_array)
            face_image.save(output_path)
            print(f" Saved file: {output_path}")

        print("\nAll conversions finished successfully!")

    except Exception as e:
        print(f"\nExecution terminated due to error: {e}")
