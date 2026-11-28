import streamlit as st
import google.generativeai as genai
import cv2
import numpy as np
from PIL import Image, ImageOps
import mediapipe as mp

MODEL_NAME = "gemini-3.8-flash"


@st.cache_resource
def get_face_cascade():
    return cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )


@st.cache_resource
def get_hand_detector():
    return mp.solutions.hands.Hands(
        static_image_mode=True, max_num_hands=1, min_detection_confidence=0.5
    )


def get_model():
    """Return a Gemini GenerativeModel instance after API configuration."""
    return genai.GenerativeModel(MODEL_NAME)


def enhance_image(pil_image):
    img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0)
    cl = clahe.apply(l)
    limg = cv2.merge((cl, a, b))
    enhanced_img = cv2.cvtColor(limg, cv2.COLOR_LAB2RGB)
    return Image.fromarray(enhanced_img)


def hand_detected(pil_image):
    enhanced = enhance_image(pil_image)
    cv_image = np.array(enhanced.convert("RGB"))
    results = get_hand_detector().process(cv_image)
    return results.multi_hand_landmarks is not None


def _load_image(uploaded_file):
    uploaded_file.seek(0)
    image = Image.open(uploaded_file)
    image = ImageOps.exif_transpose(image).convert("RGB")
    image.thumbnail((1024, 1024))
    return image


def _blur_faces(image):
    cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
    faces = get_face_cascade().detectMultiScale(gray, 1.3, 5)

    if len(faces) == 0:
        return image, False

    for x, y, w, h in faces:
        face_region = cv_image[y : y + h, x : x + w]
        blurred_face = cv2.GaussianBlur(face_region, (99, 99), 30)
        cv_image[y : y + h, x : x + w] = blurred_face

    return Image.fromarray(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)), True


def display_chat_history():
    for message in st.session_state.get("messages", []):
        with st.chat_message(message["role"]):
            st.markdown(message["parts"])


def generate(uploaded_file):
    if uploaded_file is None:
        return

    image = _load_image(uploaded_file)

    if not hand_detected(image):
        st.image(image, caption="Captured image (no hand detected)", use_container_width=True)
        st.error("\U0001f6d1 No hand detected! Please retake the photo.")
        return

    image_to_send, had_face = _blur_faces(image)
    if had_face:
        st.warning("Face detected and blurred for privacy.")
    st.image(image_to_send, caption="Preview", use_container_width=True)

    st.session_state.uploaded_image = "Image Uploaded"
    st.session_state.messages.append({"role": "user", "parts": "Image uploaded"})

    with st.chat_message("assistant"):
        try:
            with st.spinner("Analyzing sign..."):
                result = get_model().generate_content(
                    [
                        image_to_send,
                        "Can you tell me what alphabet is it in American Sign Language? "
                        "Please answer with format: The detected letter is {letter}",
                    ]
                )
            reply = (result.text or "").strip()
            if not reply:
                st.warning("Gemini returned an empty response. Please try another photo.")
            else:
                st.write(reply)
                st.session_state.messages.append(
                    {"role": "assistant", "parts": reply}
                )
        except Exception as e:
            st.error(f"Failed to analyze image: {e}")


def generate_for_comparison(uploaded_file):
    if uploaded_file is None:
        return None

    image = _load_image(uploaded_file)
    if not hand_detected(image):
        return "No hand detected."

    image_to_send, _ = _blur_faces(image)
    st.image(image_to_send, caption="Preview", use_container_width=True)

    try:
        result = get_model().generate_content(
            [
                image_to_send,
                "What letter is this in American Sign Language? Just return the single letter.",
            ]
        )
        return result.text.strip()
    except Exception as e:
        st.error(f"Failed to analyze image: {e}")
        return None
