# --- 1. LOAD YOUR TRAINED MODELS ---
# print("🧠 Waking up AI Models... (GoogleNews might take 30-60 seconds to load)")

# # A. Load Classification Models (Update these filenames!)
# with open('models/pretrained_sentiment_analyzer.pkl', 'rb') as f:  # <-- UPDATE EXACT NAME
#     sentiment_model = pickle.load(f)

# with open('models/traind_emotion_detector.pkl', 'rb') as f:  # <-- UPDATE EXACT NAME
#     emotion_model = pickle.load(f)

# # B. Load Word2Vec Models
# # GoogleNews is usually saved as a .bin file and loaded with KeyedVectors
# sentiment_w2v = KeyedVectors.load_word2vec_format('models/GoogleNews-vectors-negative300.bin.gz', binary=True)

# # Your Custom Word2Vec model
# custom_w2v_model = Word2Vec.load('models/My_Custom_Word2Vec.model')
# emotion_w2v = custom_w2v_model.wv # Extracts just the vectors for faster processing

# print("✅ All AI Models successfully loaded!")