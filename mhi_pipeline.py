import pickle
import re
import datetime
import numpy as np
from gensim.models import Word2Vec, KeyedVectors
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# --- 1. LOAD YOUR TRAINED MODELS ---
print("🧠 Waking up AI Models... (GoogleNews might take 30-60 seconds to load)")
# A. Load Classification Models (Update these filenames!)
with open('models/pretrained_sentiment_analyzer.pkl', 'rb') as f:  
    sentiment_model = pickle.load(f)
with open('models/traind_emotion_detector.pkl', 'rb') as f:  
    emotion_model = pickle.load(f)
# B. Load Word2Vec Models
sentiment_w2v = KeyedVectors.load_word2vec_format('models/GoogleNews-vectors-negative300.bin.gz', binary=True)
# Your Custom Word2Vec model
custom_w2v_model = Word2Vec.load('models/My_Custom_Word2Vec.model')
emotion_w2v = custom_w2v_model.wv # Extracts just the vectors for faster processing
print("✅ All AI Models successfully loaded!")
# --- 2. TEXT PROCESSING ENGINE ---
lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))
# Keeping important context words 
words_to_keep = {'not', 'no', 'never', 'neither', 'nor', 'but', 'however', 'against'}
stop_words = stop_words - words_to_keep

def get_wordnet_pos(word):
    from nltk.corpus import wordnet
    from nltk import pos_tag
    tag = pos_tag([word])[0][1][0].upper()
    tag_dict = {"J": wordnet.ADJ,
                "N": wordnet.NOUN,
                "V": wordnet.VERB,
                "R": wordnet.ADV}

    return tag_dict.get(tag, wordnet.NOUN)

def clean_text(text):
    text_clean = re.sub('[^a-zA-Z]', ' ', text)
    text_clean = text_clean.lower()
    words = text_clean.split()       
    cleaned_words = [
        lemmatizer.lemmatize(word, get_wordnet_pos(word))
        for word in words
        if word not in stop_words and len(word) > 1
    ]
    return cleaned_words

def get_sentence_vector(word_list, w2v_model):
    """Converts a list of words into a single average vector using the chosen Word2Vec model."""
    valid_words = [word for word in word_list if word in w2v_model.key_to_index]
    
    if not valid_words:
        # If no words are recognized, return an array of zeros matching the model's dimension size
        return np.zeros(w2v_model.vector_size)
        
    # Average the vectors of all valid words in the sentence
    return np.mean([w2v_model[word] for word in valid_words], axis=0)


# --- 3. THE MORALE CALCULATION ---
def calculate_mhi(sent_num, emo_num):
    """
    Calculates MHI using the raw prediction numbers, completely bypassing emoji string issues!
    """
    # Sentiment weights mapped directly to model output numbers
    # (0: Negative, 1: Neutral, 2: Positive)
    sentiment_weights = {0: -5, 1: 0, 2: 5}
    
    # Emotion weights mapped directly to model output numbers
    # (0: Sad, 1: Neutral, 2: Fear, 3: Happy, 4: Angry, 5: Surprise)
    emotion_weights = {0: -8, 1: 0, 2: -9, 3: 10, 4: -10, 5: 2}
    
    # Look up the score using the integers (defaults to 0 if not found)
    sent_score = sentiment_weights.get(sent_num, 0)
    emo_score = emotion_weights.get(emo_num, 0)
    
    # Calculate Raw & Normalized Math
    raw_mhi = (sent_score * 0.4) + (emo_score * 0.6)
    MIN_POSSIBLE = -8.0
    MAX_POSSIBLE = 8.0
    
    normalized_mhi = ((raw_mhi - MIN_POSSIBLE) / (MAX_POSSIBLE - MIN_POSSIBLE)) * 100
    
    return round(normalized_mhi, 1)


# --- 5. THE MAIN PIPELINE FUNCTION (Called by Streamlit) ---
def process_live_feedback(raw_text):
    """Processes text through both models and outputs the final database dictionary."""
    
    # 1. Clean Text
    tokenized_text = clean_text(raw_text)
    cleaned_string = " ".join(tokenized_text)
    
    # 2. Vectorize with BOTH models
    sentiment_vector = get_sentence_vector(tokenized_text, sentiment_w2v)
    emotion_vector = get_sentence_vector(tokenized_text, emotion_w2v)
    
    # 3. Make Predictions (.reshape handles the 2D array requirement for sklearn)
    sent_pred_num = int(sentiment_model.predict(sentiment_vector.reshape(1, -1))[0])
    emo_pred_num = int(emotion_model.predict(emotion_vector.reshape(1, -1))[0])

    # 4. TRANSLATE NUMBERS TO UI LABELS
    # ** CHECK THESE NUMBERS against your original Jupyter Notebook! **
    sentiment_labels = {
        0: "Negative 🔴", 
        1: "Neutral 🟡", 
        2: "Positive 🟢"
    }

    emotion_labels = {0: "Sad 😢", 1: "Neutral 😐", 2: "Fear 😨", 3: "Happy 😊", 4: "Angry 😡", 5: "Surprise 😲"}

    # Get the beautiful string, default to "Unknown" if the number isn't found
    final_sentiment_label = sentiment_labels.get(sent_pred_num, "Unknown")
    final_emotion_label = emotion_labels.get(emo_pred_num, "Unknown")

    
    # 5. Calculate Final MHI Score
    mhi_score = calculate_mhi(sent_pred_num, emo_pred_num)
    
    # 5. Package for MongoDB
    return {
        "Date": datetime.datetime.now(),
        "Original_Text": raw_text,
        "Cleaned_text": cleaned_string,
        "Sentiment": final_sentiment_label,
        "Emotion": final_emotion_label,
        "MHI_Score": float(mhi_score)
    }


