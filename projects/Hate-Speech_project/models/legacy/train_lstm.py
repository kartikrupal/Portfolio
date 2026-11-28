"""
Production-Ready Model Training Script for Hate Speech Classification.

Improvements over main.ipynb:
1. Replaces SMOTE on integer token sequences with Class Weighting (balanced penalties).
2. Adds SpatialDropout1D and Dropout regularization to prevent the observed overfitting.
3. Incorporates EarlyStopping and ReduceLROnPlateau callbacks.
4. Saves both modern .keras format and legacy .h5 for broad backwards compatibility.
5. Can train on either 'labeled_data.csv' or the consolidated 'merged_labeled_data.csv'.
"""

import os
import re
import pickle
import numpy as np
import pandas as pd
import spacy
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
from sklearn.metrics import classification_report, confusion_matrix

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint

# Configuration
VOCAB_SIZE = 10000
EMBEDDING_DIM = 50
MAX_LEN = 20
BATCH_SIZE = 64
EPOCHS = 15
LABELS = ['Hate Speech', 'Offensive Language', 'Neither']

def get_preprocessor():
    nlp = spacy.load('en_core_web_sm', disable=['parser', 'ner'])
    def preprocess(text):
        if not isinstance(text, str):
            return ""
        text = re.sub(r'[^a-zA-Z]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip().lower()
        doc = nlp(text)
        tokens = [token.lemma_ for token in doc if not token.is_stop and len(token.lemma_.strip()) > 1]
        return " ".join(tokens)
    return preprocess

def train_hate_speech_model(data_path='merged_labeled_data.csv', output_model_path='hate_speech_model.h5', output_tokenizer_path='tokenizer.pickle'):
    if not os.path.exists(data_path):
        data_path = 'labeled_data.csv'
        print(f"⚠️ Consolidated data not found, falling back to '{data_path}'")

    print(f"📖 Loading data from '{data_path}'...")
    df = pd.read_csv(data_path)
    
    # Identify tweet and class columns
    tweet_col = 'tweet' if 'tweet' in df.columns else df.columns[-1]
    class_col = 'class' if 'class' in df.columns else 'label'

    df = df.dropna(subset=[tweet_col, class_col])
    print(f"Total valid samples: {len(df)}")
    print("Class distribution:\n", df[class_col].value_counts())

    print("🧹 Preprocessing text with spaCy...")
    preprocessor = get_preprocessor()
    df['clean_text'] = df[tweet_col].apply(preprocessor)
    df = df[df['clean_text'].str.strip().str.len() > 0]

    # Tokenizer
    print("🔤 Fitting Tokenizer...")
    tokenizer = Tokenizer(num_words=VOCAB_SIZE, oov_token="<OOV>")
    tokenizer.fit_on_texts(df['clean_text'])

    with open(output_tokenizer_path, 'wb') as handle:
        pickle.dump(tokenizer, handle, protocol=pickle.HIGHEST_PROTOCOL)
    print(f"✅ Tokenizer saved to '{output_tokenizer_path}'")

    sequences = tokenizer.texts_to_sequences(df['clean_text'])
    X = pad_sequences(sequences, maxlen=MAX_LEN, padding='pre')
    y = df[class_col].values

    # Train / Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Compute balanced class weights to solve imbalance naturally without synthetic token artifacts
    classes = np.unique(y_train)
    weights = compute_class_weight(class_weight='balanced', classes=classes, y=y_train)
    class_weight_dict = dict(zip(classes, weights))
    print("⚖️ Computed Class Weights:", {LABELS[k]: round(v, 3) for k, v in class_weight_dict.items()})

    # Model Architecture with Regularization
    print("🏗️ Building Regularized LSTM Network...")
    model = keras.Sequential([
        layers.Embedding(VOCAB_SIZE, EMBEDDING_DIM),
        layers.SpatialDropout1D(0.2), # Drops entire 1D feature maps to prevent co-adaptation
        layers.Bidirectional(layers.LSTM(64, return_sequences=True, dropout=0.2, recurrent_dropout=0.1)),
        layers.LSTM(32, dropout=0.2),
        layers.Dense(32, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(3, activation='softmax')
    ])

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=1e-3),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    model.summary()

    callbacks = [
        EarlyStopping(monitor='val_loss', patience=3, restore_best_weights=True, verbose=1),
        ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=2, verbose=1),
        ModelCheckpoint('best_hate_speech_model.keras', monitor='val_accuracy', save_best_only=True, verbose=1)
    ]

    print("🚀 Training model...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        class_weight=class_weight_dict,
        callbacks=callbacks
    )

    # Evaluate
    print("\n📊 Evaluating on test partition...")
    y_pred_probs = model.predict(X_test)
    y_pred = np.argmax(y_pred_probs, axis=1)

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=LABELS))

    # Save model in both formats
    model.save(output_model_path)
    model.save('hate_speech_model.keras')
    print(f"✅ Models saved successfully to '{output_model_path}' and 'hate_speech_model.keras'!")
    return model

if __name__ == '__main__':
    train_hate_speech_model()
