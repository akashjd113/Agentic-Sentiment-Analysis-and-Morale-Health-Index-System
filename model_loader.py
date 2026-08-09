import pickle
from pathlib import Path

import streamlit as st
from gensim.models import Word2Vec, KeyedVectors
from huggingface_hub import hf_hub_download


# ==========================================================
# CONFIGURATION
# ==========================================================

HF_REPO_ID = "akashjd113/morale-ai-models"

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"


# ==========================================================
# HUGGING FACE MODEL DOWNLOADER
# ==========================================================

def download_model_file(filename):
    """
    Download a model file from Hugging Face.

    Hugging Face automatically caches downloaded files,
    so the file will not be downloaded again unnecessarily.
    """

    print(f"⬇️ Checking Hugging Face: {filename}")

    file_path = hf_hub_download(
        repo_id=HF_REPO_ID,
        filename=filename
    )

    print(f"✅ Available: {filename}")

    return Path(file_path)


# ==========================================================
# GET MODEL PATH
# ==========================================================

def get_model_path(filename):
    """
    Use the local model if it exists.

    Otherwise download it from Hugging Face.
    """

    local_path = MODELS_DIR / filename

    # ------------------------------------------------------
    # LOCAL DEVELOPMENT
    # ------------------------------------------------------

    if local_path.exists():

        print(f"📁 Using local model: {filename}")

        return local_path

    # ------------------------------------------------------
    # DEPLOYMENT
    # ------------------------------------------------------

    print(f"☁️ Local model not found: {filename}")
    print("☁️ Downloading from Hugging Face...")

    return download_model_file(filename)


# ==========================================================
# LOAD ALL MODELS ONLY ONCE
# ==========================================================

@st.cache_resource(
    show_spinner="🧠 Loading AI Models... Please wait..."
)
def load_models():

    print("\n")
    print("=" * 60)
    print("🧠 INITIALIZING MORALE AI MODELS")
    print("=" * 60)

    # ======================================================
    # 1. SENTIMENT CLASSIFIER
    # ======================================================

    sentiment_model_path = get_model_path(
        "pretrained_sentiment_analyzer.pkl"
    )

    print("🧠 Loading sentiment classifier...")

    with open(sentiment_model_path, "rb") as f:
        sentiment_model = pickle.load(f)

    print("✅ Sentiment classifier loaded")


    # ======================================================
    # 2. EMOTION CLASSIFIER
    # ======================================================

    emotion_model_path = get_model_path(
        "traind_emotion_detector.pkl"
    )

    print("🧠 Loading emotion classifier...")

    with open(emotion_model_path, "rb") as f:
        emotion_model = pickle.load(f)

    print("✅ Emotion classifier loaded")


    # ======================================================
    # 3. GOOGLE NEWS WORD2VEC
    # ======================================================

    google_news_path = get_model_path(
        "GoogleNews-vectors-negative300.bin.gz"
    )

    print("🧠 Loading GoogleNews Word2Vec...")
    print("⏳ This can take some time because the model is large...")

    sentiment_w2v = KeyedVectors.load_word2vec_format(
        str(google_news_path),
        binary=True
    )

    print("✅ GoogleNews Word2Vec loaded")


    # ======================================================
    # 4. CUSTOM WORD2VEC
    # ======================================================

    custom_model_path = get_model_path(
        "My_Custom_Word2Vec.model"
    )

    # ------------------------------------------------------
    # IMPORTANT:
    #
    # The following two files must also be downloaded because
    # Gensim's Word2Vec model depends on them.
    # ------------------------------------------------------

    custom_syn1neg_path = get_model_path(
        "My_Custom_Word2Vec.model.syn1neg.npy"
    )

    custom_vectors_path = get_model_path(
        "My_Custom_Word2Vec.model.wv.vectors.npy"
    )

    print("🧠 Loading custom Word2Vec model...")

    custom_model = Word2Vec.load(
        str(custom_model_path)
    )

    emotion_w2v = custom_model.wv

    print("✅ Custom Word2Vec loaded")


    # ======================================================
    # DONE
    # ======================================================

    print("=" * 60)
    print("🎉 ALL AI MODELS READY!")
    print("=" * 60)
    print("\n")

    return (
        sentiment_model,
        emotion_model,
        sentiment_w2v,
        emotion_w2v,
    )