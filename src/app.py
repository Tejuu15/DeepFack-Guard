"""
Real-Time DeepFake Detection
============================

Streamlit production application.

Production model:
    deepfake_efficientnet_100k_best.keras

Production threshold:
    0.48

The application uses the same prediction function as
predict_efficientnet.py to keep inference consistent.
"""

import os
import sys
import tempfile

import streamlit as st


# ============================================================
# PROJECT PATH
# ============================================================

# Make the src directory importable.
SRC_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)


# Import the validated production predictor.
from predict_efficientnet import predict_image


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="DeepFake Detection",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* Main application */
    .stApp {
        background-color: #f7f8fa;
    }

    /* Main title */
    .main-title {
        text-align: center;
        font-size: 42px;
        font-weight: 800;
        margin-top: 10px;
        margin-bottom: 5px;
        color: #111827;
    }

    .subtitle {
        text-align: center;
        font-size: 17px;
        color: #6b7280;
        margin-bottom: 30px;
    }

    /* Cards */
    .card {
        background: white;
        padding: 25px;
        border-radius: 16px;
        border: 1px solid #e5e7eb;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-bottom: 20px;
    }

    .card-title {
        font-size: 22px;
        font-weight: 700;
        color: #111827;
        margin-bottom: 8px;
    }

    .card-description {
        color: #6b7280;
        font-size: 14px;
        margin-bottom: 15px;
    }

    /* Result */
    .result-real {
        background: #ecfdf5;
        border: 2px solid #10b981;
        border-radius: 14px;
        padding: 20px;
        text-align: center;
    }

    .result-fake {
        background: #fef2f2;
        border: 2px solid #ef4444;
        border-radius: 14px;
        padding: 20px;
        text-align: center;
    }

    .result-label {
        font-size: 14px;
        font-weight: 600;
        color: #6b7280;
        margin-bottom: 5px;
    }

    .result-value {
        font-size: 32px;
        font-weight: 800;
        color: #111827;
    }

    /* Metric cards */
    .metric {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 15px;
        text-align: center;
    }

    .metric-value {
        font-size: 24px;
        font-weight: 750;
        color: #111827;
    }

    .metric-label {
        font-size: 13px;
        color: #6b7280;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #9ca3af;
        font-size: 13px;
        margin-top: 35px;
        padding: 20px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">🔍 DeepFake Detection</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'AI-powered image authenticity detection using EfficientNet-B0'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# MODEL INFORMATION
# ============================================================

with st.expander("Model Information"):

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Architecture",
            "EfficientNet-B0"
        )

    with col2:
        st.metric(
            "Training Images",
            "100,000"
        )

    with col3:
        st.metric(
            "Test Accuracy",
            "86.50%"
        )

    with col4:
        st.metric(
            "ROC-AUC",
            "0.9405"
        )

    st.caption(
        "Production threshold: REAL probability ≥ 0.48 → REAL; "
        "below 0.48 → DEEPFAKE."
    )


# ============================================================
# MAIN COLUMNS
# ============================================================

left, right = st.columns(
    [1, 1],
    gap="large"
)


# ============================================================
# LEFT — UPLOAD
# ============================================================

with left:

    st.markdown(
        '<div class="card">',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="card-title">Upload Image</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="card-description">'
        'Upload a face image to analyze its authenticity.'
        '</div>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Choose an image",
        type=[
            "jpg",
            "jpeg",
            "png",
            "webp"
        ],
        label_visibility="collapsed"
    )

    st.markdown(
        '</div>',
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # IMAGE PREVIEW
    # --------------------------------------------------------

    if uploaded_file is not None:

        st.markdown(
            '<div class="card">',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="card-title">Uploaded Image</div>',
            unsafe_allow_html=True
        )

        st.image(
            uploaded_file,
            width=350
        )

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )


# ============================================================
# RIGHT — DETECTION
# ============================================================

with right:

    st.markdown(
        '<div class="card">',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="card-title">Detection Result</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="card-description">'
        'The model analyzes the uploaded image and estimates '
        'REAL and DEEPFAKE probabilities.'
        '</div>',
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # ANALYZE BUTTON
    # --------------------------------------------------------

    analyze = st.button(
        "🔎 Analyze Image",
        type="primary",
        use_container_width=True,
        disabled=uploaded_file is None
    )


    if analyze and uploaded_file is not None:

        temp_path = None

        try:

            # Save uploaded file temporarily.
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=os.path.splitext(
                    uploaded_file.name
                )[1]
            ) as temp_file:

                temp_file.write(
                    uploaded_file.getbuffer()
                )

                temp_path = temp_file.name


            # Run the SAME production predictor
            # used by predict_efficientnet.py.
            prediction = predict_image(
                temp_path
            )


            result = prediction["result"]

            real_probability = (
                prediction["real_probability"]
            )

            fake_probability = (
                prediction["fake_probability"]
            )

            confidence = (
                prediction["confidence"]
            )

            threshold = (
                prediction["threshold"]
            )


            # ------------------------------------------------
            # RESULT CARD
            # ------------------------------------------------

            if result == "REAL":

                st.markdown(
                    f"""
                    <div class="result-real">
                        <div class="result-label">
                            DETECTION RESULT
                        </div>
                        <div class="result-value">
                            ✅ REAL
                        </div>
                        <div>
                            Confidence:
                            <strong>
                                {confidence * 100:.2f}%
                            </strong>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            else:

                st.markdown(
                    f"""
                    <div class="result-fake">
                        <div class="result-label">
                            DETECTION RESULT
                        </div>
                        <div class="result-value">
                            ⚠️ DEEPFAKE
                        </div>
                        <div>
                            Confidence:
                            <strong>
                                {confidence * 100:.2f}%
                            </strong>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )


            st.write("")


            # ------------------------------------------------
            # PROBABILITIES
            # ------------------------------------------------

            st.markdown(
                "### Probability Analysis"
            )

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "REAL",
                    f"{real_probability * 100:.2f}%"
                )

                st.progress(
                    real_probability
                )

            with col2:

                st.metric(
                    "DEEPFAKE",
                    f"{fake_probability * 100:.2f}%"
                )

                st.progress(
                    fake_probability
                )


            # ------------------------------------------------
            # DECISION INFORMATION
            # ------------------------------------------------

            st.info(
                f"Decision threshold: {threshold:.2f}"
            )


        except Exception as error:

            st.error(
                f"Unable to analyze image: {error}"
            )


        finally:

            # Remove temporary uploaded file.
            if temp_path and os.path.exists(
                temp_path
            ):

                try:
                    os.remove(temp_path)

                except OSError:
                    pass


    elif uploaded_file is None:

        st.info(
            "Upload an image to enable detection."
        )


    st.markdown(
        '</div>',
        unsafe_allow_html=True
    )


# ============================================================
# PERFORMANCE SECTION
# ============================================================

st.markdown(
    "### Validated Model Performance"
)

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.markdown(
        """
        <div class="metric">
            <div class="metric-value">86.50%</div>
            <div class="metric-label">Accuracy</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:

    st.markdown(
        """
        <div class="metric">
            <div class="metric-value">84.88%</div>
            <div class="metric-label">Precision</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col3:

    st.markdown(
        """
        <div class="metric">
            <div class="metric-value">85.75%</div>
            <div class="metric-label">Recall</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col4:

    st.markdown(
        """
        <div class="metric">
            <div class="metric-value">85.31%</div>
            <div class="metric-label">F1 Score</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# METHODOLOGY
# ============================================================

with st.expander("Methodology"):

    st.write(
        """
        The system uses a fine-tuned EfficientNet-B0 convolutional
        neural network for binary image classification.

        The model was trained using a balanced 100,000-image
        dataset containing REAL and FAKE face images.

        During inference, the model produces a REAL probability.

        A production threshold of 0.48 was selected using the
        validation dataset.

        Decision rule:

        • REAL probability ≥ 0.48 → REAL

        • REAL probability < 0.48 → DEEPFAKE
        """
    )


# ============================================================
# DISCLAIMER
# ============================================================

st.warning(
    "This system is an AI-based detection tool and should not "
    "be treated as definitive proof of image authenticity. "
    "Performance can vary for images from domains or generators "
    "not represented in the training data."
)


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        Real-Time DeepFake Detection Using Artificial Intelligence
        <br>
        EfficientNet-B0 • 100K Training Dataset
    </div>
    """,
    unsafe_allow_html=True
)