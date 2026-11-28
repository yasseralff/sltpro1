---
# Technical Documentation — **Sigra** (Sign Language Recognition Assistant)
---

## 1. General Project Information

**Project Purpose:**  
Sigra is a Streamlit web application for recognizing American Sign Language (ASL) letters from an uploaded image or camera snapshot. It uses the **Google Gemini API** to interpret hand signs and displays responses in an interactive chat interface.

---


### Key Functionalities

- **Image upload & camera capture** for sign recognition.
- **Automatic ASL letter recognition** powered by Google Gemini.
- **Privacy protection** via automatic face detection and blurring before sending images to Gemini.
- **Gesture training mode** — interactive ASL letter practice with live feedback and scoring.
- **Alphabet quiz mode** — guess the letter from ASL reference images.
- **Structured response format**: `The detected letter is {letter}`.
- **Interactive chat interface** with preserved message history.

---

### Architecture Overview

- **Front-end:**  
  Streamlit Web UI
  - Image upload & camera input
  - Detected letter display & chat history
  - Mode selection (`Translate`, `Train`, `Train with Alphabet`)

- **Back-end:**  
  Google Gemini (via `google.generativeai`)
  - Multimodal image analysis
  - ASL letter recognition

- **Image Processing:**  
  OpenCV + Pillow + MediaPipe for:
  - Hand detection (MediaPipe Hands)
  - Contrast enhancement (CLAHE)
  - Face detection and blurring (Haar Cascade)

---

## 2. Project Setup and Execution


### Installation

```bash
git clone https://github.com/yasseralff/sltpro1.git
cd sltpro1
pip install -r requirements.txt
```


### API Configuration

Create `.streamlit/secrets.toml` (or add it in **Secrets** on Streamlit Community Cloud):

```toml
api_key = "your-gemini-api-key"
```

Alternatively, set the `GEMINI_API_KEY` environment variable.


### Running the App

```bash
streamlit run gemini_app.py
```

---

## 3. Error Troubleshooting


### Common Errors

| Error                                                       | Solution                                                                              |
| -------                                                     | ----------                                                                            |
| `ModuleNotFoundError`                                       | Install missing dependencies with `pip install -r requirements.txt`                   |
| `ImportError` on `cv2` (Linux / Streamlit Cloud)            | Ensure `packages.txt` includes `libgl1` and `libglib2.0-0`                            |
| `No hand detected`                                          | Retake the photo with your hand clearly visible and well-lit                          |
| `Face detected`                                             | Faces are automatically blurred for privacy before sending the image to Gemini        |
| `Gemini error`                                              | Verify your API key, model name, and supported image format                           |

### Debugging

- Use `st.error`, `st.warning`, and `st.write()` to inspect intermediate states.
- Check `uploaded_file`, `camera_input`, and `image_to_use` handling in `gemini_app.py`.

---

## 4. External Libraries and Tools

Install via `pip`:

```bash
pip install -r requirements.txt
```

For Linux / Streamlit Cloud deployment, `packages.txt` provides the required system libraries (`libgl1`, `libglib2.0-0`).

Libraries used:

- `Streamlit` — web interface
- `Google Generative AI` — multimodal sign recognition
- `OpenCV` (`opencv-python-headless`) — image preprocessing and face blurring
- `Pillow` — image loading, EXIF orientation, and resizing
- `MediaPipe` — hand landmark detection

---

## 5. Limitations and Future Improvements

### Limitations

- Recognizes individual ASL letters only (not full phrases).
- Requires a stable internet connection for Gemini API calls.
- Recognition accuracy depends on lighting, framing, and image clarity.

### Future Improvements

- Add support for **ASL phrases** (e.g., "Hello", "My name is...").
- Improve **hand cropping** using MediaPipe + OpenCV.
- Interactive **learning mode with progress tracking**.
- Integration with **Telegram bot** or **email notifications**.
- Add **video / live stream** ASL support.
- Train a dedicated custom model.

---

### Project Structure

```
/sltpro1
├── gemini_app.py         # Main Streamlit UI
├── function.py           # Gemini inference + image preprocessing (MediaPipe/OpenCV)
├── requirements.txt      # Python dependencies
├── packages.txt          # System libraries for Streamlit Cloud (libgl1, libglib2.0-0)
├── images/               # Reference images for ASL alphabet letters
└── .streamlit/secrets.toml
```

---

* **Live App**:
  - [Streamlit](https://sltpro1-s7z8ezajzbja3fqej4b39v.streamlit.app/)

Sigra — built for learning, inclusivity, and improving sign language accessibility through AI.
