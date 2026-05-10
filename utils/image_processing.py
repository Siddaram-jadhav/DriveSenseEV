import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from PIL import Image

# Load trained model
model = load_model("models/road_model.h5")

# Class labels
classes = {
    0: "Normal",
    1: "Rough",
    2: "Smooth"
}

def get_road_condition(uploaded_image):

    # Open image
    img = Image.open(uploaded_image).convert("RGB")
    img = img.resize((224, 224))

    # Convert to array
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = img_array / 255.0

    # Prediction
    prediction = model.predict(img_array)

    predicted_class = np.argmax(prediction)

    road_type = classes[predicted_class]

    confidence = float(np.max(prediction)) * 100

    return road_type, confidence