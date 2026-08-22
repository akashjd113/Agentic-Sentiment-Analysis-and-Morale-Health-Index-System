import pickle
from pathlib import Path

from gensim.models import Word2Vec, KeyedVectors


# ==========================================================
# PATHS
# ==========================================================

# backend/model_loader.py
# parent.parent = project root

BASE_DIR = Path(__file__).resolve().parent.parent

MODELS_DIR = BASE_DIR / "models"

print(f"📁 Models directory: {MODELS_DIR}")


# ==========================================================
# LOAD ALL MODELS
# ==========================================================

def load_models():

    print("🚀 Initializing AI Models...")

    # ------------------------------------------------------
    # Check models directory
    # ------------------------------------------------------

    if not MODELS_DIR.exists():
        raise FileNotFoundError(
            f"Models directory not found: {MODELS_DIR}"
        )

    print("✅ Models directory found")

    # ------------------------------------------------------
    # Sentiment Classifier
    # ------------------------------------------------------

    sentiment_path = MODELS_DIR / "pretrained_sentiment_analyzer.pkl"

    if not sentiment_path.exists():
        raise FileNotFoundError(
            f"Sentiment model not found: {sentiment_path}"
        )

    with open(sentiment_path, "rb") as f:
        sentiment_model = pickle.load(f)

    print("✅ Sentiment model loaded")

    # ------------------------------------------------------
    # Emotion Classifier
    # ------------------------------------------------------

    emotion_path = MODELS_DIR / "train_emotion_detector.pkl"

    if not emotion_path.exists():

        # Your earlier filename may have "traind"
        emotion_path = MODELS_DIR / "traind_emotion_detector.pkl"

    if not emotion_path.exists():
        raise FileNotFoundError(
            f"Emotion model not found in: {MODELS_DIR}"
        )

    with open(emotion_path, "rb") as f:
        emotion_model = pickle.load(f)

    print("✅ Emotion model loaded")

    # ------------------------------------------------------
    # Google News Word2Vec - Reduced 200K model
    # ------------------------------------------------------

    google_w2v_path = MODELS_DIR / "GoogleNews-vectors-200k.kv"

    if not google_w2v_path.exists():
        raise FileNotFoundError(
            f"GoogleNews Word2Vec model not found: {google_w2v_path}"
        )

    sentiment_w2v = KeyedVectors.load(
        str(google_w2v_path),
        mmap="r"
    )

    print("✅ GoogleNews Word2Vec loaded")
    print(f"   Vocabulary: {len(sentiment_w2v.key_to_index)}")
    print(f"   Vector size: {sentiment_w2v.vector_size}")

    # ------------------------------------------------------
    # Custom Word2Vec
    # ------------------------------------------------------

    custom_w2v_path = MODELS_DIR / "My_Custom_Word2Vec.model"

    if not custom_w2v_path.exists():
        raise FileNotFoundError(
            f"Custom Word2Vec model not found: {custom_w2v_path}"
        )

    custom_model = Word2Vec.load(
        str(custom_w2v_path)
    )

    emotion_w2v = custom_model.wv

    print("✅ Custom Word2Vec loaded")

    print("🎉 ALL AI MODELS READY!")

    return (
        sentiment_model,
        emotion_model,
        sentiment_w2v,
        emotion_w2v,
    )