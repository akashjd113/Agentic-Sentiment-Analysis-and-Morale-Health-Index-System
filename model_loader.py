import os
import pickle
import streamlit as st

from huggingface_hub import hf_hub_download
from gensim.models import Word2Vec, KeyedVectors


# ==========================================================
# HUGGING FACE MODEL REPOSITORY
# ==========================================================

HF_REPO_ID = "akashjd113/morale-ai-models"
HF_TOKEN = os.getenv("HF_TOKEN")

# ==========================================================
# DOWNLOAD A MODEL FILE FROM HUGGING FACE
# ==========================================================

def download_model(filename):

    print(f"⬇️ Downloading {filename} from Hugging Face...")

    file_path = hf_hub_download(
        repo_id=HF_REPO_ID,
        filename=filename,
        token=HF_TOKEN
    )

    print(f"✅ {filename} downloaded")

    return file_path


# ==========================================================
# LOAD ALL MODELS ONLY ONCE
# ==========================================================

@st.cache_resource(show_spinner="🧠 Loading AI Models... Please wait.")
def load_models():

    print("🚀 Initializing AI Models...")

    # ======================================================
    # 1. DOWNLOAD SENTIMENT CLASSIFIER
    # ======================================================

    sentiment_path = download_model(
        "pretrained_sentiment_analyzer.pkl"
    )

    with open(sentiment_path, "rb") as f:
        sentiment_model = pickle.load(f)

    print("✅ Sentiment model loaded")


    # ======================================================
    # 2. DOWNLOAD EMOTION CLASSIFIER
    # ======================================================

    emotion_path = download_model(
        "traind_emotion_detector.pkl"
    )

    with open(emotion_path, "rb") as f:
        emotion_model = pickle.load(f)

    print("✅ Emotion model loaded")


    # ======================================================
    # 3. DOWNLOAD GOOGLE NEWS WORD2VEC
    # ======================================================

    google_news_path = download_model(
        "GoogleNews-vectors-negative300.bin.gz"
    )

    sentiment_w2v = KeyedVectors.load_word2vec_format(
        google_news_path,
        binary=True
    )

    print("✅ GoogleNews Word2Vec loaded")


    # ======================================================
    # 4. DOWNLOAD CUSTOM WORD2VEC FILE
    # ======================================================

    custom_model_path = download_model(
        "My_Custom_Word2Vec.model"
    )

    # These files are required by the saved Gensim model.
    # Download them before loading the model.

    download_model(
        "My_Custom_Word2Vec.model.syn1neg.npy"
    )

    download_model(
        "My_Custom_Word2Vec.model.wv.vectors.npy"
    )

    custom_model = Word2Vec.load(
        custom_model_path
    )

    emotion_w2v = custom_model.wv

    print("✅ Custom Word2Vec loaded")

    print("🎉 ALL AI MODELS READY!")

    return (
        sentiment_model,
        emotion_model,
        sentiment_w2v,
        emotion_w2v
    )