import re
import datetime
import numpy as np
import nltk

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

from model_loader import load_models


# ==========================================================
# NLTK RESOURCE SETUP
# ==========================================================

def setup_nltk():

    required_resources = {
        "corpora/stopwords": "stopwords",
        "corpora/wordnet": "wordnet",
        "taggers/averaged_perceptron_tagger_eng": "averaged_perceptron_tagger_eng",
    }

    for resource_path, download_name in required_resources.items():

        try:
            nltk.data.find(resource_path)

        except LookupError:
            print(f"⬇️ Downloading NLTK resource: {download_name}")
            nltk.download(download_name, quiet=True)

    print("✅ NLTK resources ready")


setup_nltk()


# ==========================================================
# TEXT PREPROCESSING
# ==========================================================

lemmatizer = WordNetLemmatizer()

stop_words = set(
    stopwords.words("english")
)

# Keep important context words
words_to_keep = {
    "not",
    "no",
    "never",
    "neither",
    "nor",
    "but",
    "however",
    "against",
}

stop_words = stop_words - words_to_keep


# ==========================================================
# WORDNET POS
# ==========================================================

def get_wordnet_pos(word):

    from nltk import pos_tag
    from nltk.corpus import wordnet

    tag = pos_tag([word])[0][1][0].upper()

    tag_dict = {
        "J": wordnet.ADJ,
        "N": wordnet.NOUN,
        "V": wordnet.VERB,
        "R": wordnet.ADV,
    }

    return tag_dict.get(
        tag,
        wordnet.NOUN
    )


# ==========================================================
# TEXT CLEANING
# ==========================================================

def clean_text(text):

    text = re.sub(
        r"[^a-zA-Z]",
        " ",
        text
    )

    text = text.lower()

    words = text.split()

    cleaned_words = [
        lemmatizer.lemmatize(
            word,
            get_wordnet_pos(word)
        )
        for word in words
        if word not in stop_words
        and len(word) > 1
    ]

    return cleaned_words


# ==========================================================
# WORD2VEC SENTENCE VECTOR
# ==========================================================

def get_sentence_vector(
    word_list,
    w2v_model
):

    """
    Convert a list of words into
    one averaged Word2Vec vector.
    """

    valid_words = [
        word
        for word in word_list
        if word in w2v_model.key_to_index
    ]

    # No recognized words
    if not valid_words:

        return np.zeros(
            w2v_model.vector_size
        )

    vectors = [
        w2v_model[word]
        for word in valid_words
    ]

    return np.mean(
        vectors,
        axis=0
    )


# ==========================================================
# MORALE HEALTH INDEX
# ==========================================================

def calculate_mhi(
    sent_num,
    emo_num
):

    # ------------------------------------------------------
    # SENTIMENT WEIGHTS
    # ------------------------------------------------------

    sentiment_weights = {
        0: -5,   # Negative
        1: 0,    # Neutral
        2: 5,    # Positive
    }


    # ------------------------------------------------------
    # EMOTION WEIGHTS
    # ------------------------------------------------------

    emotion_weights = {
        0: -8,   # Sad
        1: 0,    # Neutral
        2: -9,   # Fear
        3: 10,   # Happy
        4: -10,  # Angry
        5: 2,    # Surprise
    }


    sent_score = sentiment_weights.get(
        sent_num,
        0
    )

    emo_score = emotion_weights.get(
        emo_num,
        0
    )


    # ------------------------------------------------------
    # WEIGHTED MHI
    # ------------------------------------------------------

    raw_score = (
        sent_score * 0.4
    ) + (
        emo_score * 0.6
    )


    # ------------------------------------------------------
    # NORMALIZATION
    # ------------------------------------------------------

    MIN_SCORE = -8
    MAX_SCORE = 8

    normalized = (
        (raw_score - MIN_SCORE)
        /
        (MAX_SCORE - MIN_SCORE)
    ) * 100


    return round(
        normalized,
        1
    )


# ==========================================================
# MAIN PIPELINE
# ==========================================================

def process_live_feedback(
    raw_text
):

    # ======================================================
    # LOAD MODELS
    # ======================================================

    (
        sentiment_model,
        emotion_model,
        sentiment_w2v,
        emotion_w2v,
    ) = load_models()


    # ======================================================
    # CLEAN TEXT
    # ======================================================

    tokenized_text = clean_text(
        raw_text
    )

    cleaned_string = " ".join(
        tokenized_text
    )


    # ======================================================
    # SENTIMENT VECTOR
    # ======================================================

    sentiment_vector = get_sentence_vector(
        tokenized_text,
        sentiment_w2v
    )


    # ======================================================
    # EMOTION VECTOR
    # ======================================================

    emotion_vector = get_sentence_vector(
        tokenized_text,
        emotion_w2v
    )


    # ======================================================
    # SENTIMENT PREDICTION
    # ======================================================

    sent_pred_num = int(
        sentiment_model.predict(
            sentiment_vector.reshape(
                1,
                -1
            )
        )[0]
    )


    # ======================================================
    # EMOTION PREDICTION
    # ======================================================

    emo_pred_num = int(
        emotion_model.predict(
            emotion_vector.reshape(
                1,
                -1
            )
        )[0]
    )


    # ======================================================
    # SENTIMENT LABELS
    # ======================================================

    sentiment_labels = {

        0: "Negative 🔴",

        1: "Neutral 🟡",

        2: "Positive 🟢",
    }


    # ======================================================
    # EMOTION LABELS
    # ======================================================

    emotion_labels = {

        0: "Sad 😢",

        1: "Neutral 😐",

        2: "Fear 😨",

        3: "Happy 😊",

        4: "Angry 😡",

        5: "Surprise 😲",
    }


    final_sentiment = sentiment_labels.get(
        sent_pred_num,
        "Unknown"
    )

    final_emotion = emotion_labels.get(
        emo_pred_num,
        "Unknown"
    )


    # ======================================================
    # MHI
    # ======================================================

    mhi_score = calculate_mhi(
        sent_pred_num,
        emo_pred_num
    )


    # ======================================================
    # DATABASE DOCUMENT
    # ======================================================

    result = {

        "Date": datetime.datetime.now(),

        "Original_Text": raw_text,

        "Cleaned_text": cleaned_string,

        "Sentiment": final_sentiment,

        "Emotion": final_emotion,

        "MHI_Score": float(
            mhi_score
        ),
    }


    return result