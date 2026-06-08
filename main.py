import tkinter as tk
from tkinter import filedialog, messagebox
import os
import converter

sourceImage = ""

def selectImage():
    global sourceImage
    file_path = filedialog.askopenfilename(
        title="Select Source Panorama",
        initialdir='/',
        filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp"), ("All Files", "*.*")]
    )
    
    if file_path:
        sourceImage = file_path
        display_name = os.path.basename(file_path)
        
        try:
            face_size, preview_w, preview_h = converter.calculate_ideal_sizes(sourceImage)
            sourceLabel.set(f"Selected: {display_name}\nDetected Target Size: {face_size}x{face_size} px per face")
        except Exception as e:
            sourceLabel.set(f"Selected: {display_name}")
            
        createButton.config(state=tk.NORMAL)
    else:
        sourceLabel.set("Hey, no Image has been selected")
        createButton.config(state=tk.DISABLED)

def createCubeMap():
    if not sourceImage:
        messagebox.showwarning("Missing File", "Please select a panorama image first!")
        return
    
    root.config(cursor="watch")
    root.update()
    
    try:
        converter.generateImages(sourceImage, fov=90)
        messagebox.showinfo("Success!", "Images generated successfully!\nCheck your folder for skybox_*.png files.")
    except Exception as e:
        messagebox.showerror("Engine Failure", f"Something went wrong inside the engine:\n{str(e)}")
    finally:
        root.config(cursor="")

root = tk.Tk()
root.geometry('500x250')
root.title('Pano to Cubemap Studio')

sourceLabel = tk.StringVar()
sourceLabel.set("Hey, no Image has been selected")

selectButton = tk.Button(root, text="Select Panorama Image", command=selectImage, bg="#e1e1e1")
selectButton.pack(pady=20)

imagePathLabel = tk.Label(root, textvariable=sourceLabel, font=("Arial", 10, "italic"), wraplength=450)
imagePathLabel.pack(pady=15)

createButton = tk.Button(root, text="Create Cubemap & Preview", command=createCubeMap, bg="#4CAF50", fg="white", state=tk.DISABLED)
createButton.pack(pady=20)

if __name__ == "__main__":
    root.mainloop()
