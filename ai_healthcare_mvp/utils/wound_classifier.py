import tensorflow as tf
import numpy as np
from PIL import Image

model = tf.keras.models.load_model("models/wound_model.h5")

label_map = {
    0: "Recovery",
    1: "Worsening",
    2: "Infection"
}

def predict_wound_stage(image_path):
    img = Image.open(image_path).resize((180, 180))
    img = np.array(img) / 255.0
    img = np.expand_dims(img, axis=0)
    pred = model.predict(img)[0]
    class_id = np.argmax(pred)
    return label_map[class_id]
