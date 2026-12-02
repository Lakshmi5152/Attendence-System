import cv2
import numpy as np
from PIL import Image
import os

recognizer = cv2.face.LBPHFaceRecognizer_create()
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

path = "student_images"

def get_images_labels(path):
    image_paths = [os.path.join(path, f) for f in os.listdir(path)]
    faces = []
    ids = []

    for img_path in image_paths:
        img = Image.open(img_path).convert('L')  # grayscale
        img_np = np.array(img, 'uint8')
        user_id = int(os.path.split(img_path)[-1].split('.')[1])

        faces_detected = face_cascade.detectMultiScale(img_np)
        for (x,y,w,h) in faces_detected:
            faces.append(img_np[y:y+h, x:x+w])
            ids.append(user_id)

    return faces, ids

faces, ids = get_images_labels(path)
recognizer.train(faces, np.array(ids))
recognizer.save("trained_model.yml")
print("✅ Training completed.")
