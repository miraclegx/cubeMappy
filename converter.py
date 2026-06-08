import os
import sys
import numpy as np
from PIL import Image

def load_source_panorama(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Could not find the file: {file_path}")

    pil_img = Image.open(file_path)

    if pil_img.mode != "RGB":
        pil_img = pil_img.convert("RGB")

    img_array = np.array(pil_img)
    h, w, c = img_array.shape
    print(f"Successfully loaded panorama: {w}x{h} pixels ({c} channels)")
    return img_array

def sample_from_panorama(src_img, x, y, z):
    h_pan, w_pan, _ = src_img.shape

    phi = np.arctan2(x, z)

    radius = np.sqrt(x**2 + y**2 + z**2)
    theta = np.arcsin(y / radius)

    u_norm = 0.5 + (phi / (2.0 * np.pi))
    v_norm = 0.5 - (theta / np.pi)

    map_x = (u_norm * w_pan).astype(np.int32) % w_pan
    map_y = np.clip(v_norm * h_pan, 0, h_pan - 1).astype(np.int32)

    output_array = src_img[map_y, map_x]
    return output_array

def flatten_panorama_view(src_img, out_w=1280, out_h=720, fov=90):
    print(f"Flattening image to rectilinear view ({out_w}x{out_h}, FOV: {fov}°)...")

    fov_rad = np.radians(fov)
    focal_length = 0.5 * out_w / np.tan(fov_rad / 2.0)

    u_indices = np.arange(out_w)
    v_indices = np.arange(out_h)
    u_grid, v_grid = np.meshgrid(u_indices, v_indices)

    x_vectors = u_grid - (out_w / 2.0)
    y_vectors = (out_h / 2.0) - v_grid
    z_vectors = np.ones_like(x_vectors) * focal_length

    flat_view_array = sample_from_panorama(src_img, x_vectors, y_vectors, z_vectors)
    return flat_view_array

def generate_cubemap_faces(src_img, face_size=1024):
    print(f"Generating 6 cubemap faces at {face_size}x{face_size} resolution...")

    linspace_range = np.linspace(-1.0, 1.0, face_size)
    u, v = np.meshgrid(linspace_range, -linspace_range)
    ones = np.ones_like(u)

    face_vectors = {
        "right": (ones, v, -u),
        "left": (-ones, v, u),
        "top": (u, ones, -v),
        "bottom": (u, -ones, v),
        "front": (u, v, ones),
        "back": (-u, v, -ones)
    }

    cubemap_results = {}
    for face_name, (x, y, z) in face_vectors.items():
        print(f" Processing face matrix: {face_name}...")
        face_array = sample_from_panorama(src_img, x, y, z)
        cubemap_results[face_name] = face_array

    return cubemap_results

def calculate_ideal_sizes(sourceImage):
    with Image.open(sourceImage) as img:
        input_w, input_h = img.size
    
    calculated_face_size = int(round(input_w / np.pi))
    
    powers_of_two = [128, 256, 512, 1024, 2048, 4096, 8192]
    face_size = min(powers_of_two, key=lambda x: abs(x - calculated_face_size))
    
    preview_w = int(round(face_size * 16 / 9))
    preview_h = int(round(face_size * 9 / 9))
    
    return face_size, preview_w, preview_h

def generateImages(sourceImage, fov=90):
    face_size, preview_w, preview_h = calculate_ideal_sizes(sourceImage)
    
    panorama_matrix = load_source_panorama(sourceImage)

    flat_array = flatten_panorama_view(panorama_matrix, out_w=preview_w, out_h=preview_h, fov=fov)
    flat_image = Image.fromarray(flat_array)
    flat_image.save("flat_view_preview.png")
    print(" Saved file: flat_view_preview.png")

    cubemap_faces = generate_cubemap_faces(panorama_matrix, face_size=face_size)
    for face_name, face_array in cubemap_faces.items():
        output_path = f"skybox_{face_name}.png"
        face_image = Image.fromarray(face_array)
        face_image.save(output_path)
        print(f" Saved file: {output_path}")
