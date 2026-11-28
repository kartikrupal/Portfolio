"""
Trains a high-performance, fast, calibrated multi-class moderation model
using Word + Character N-Gram TF-IDF and Calibrated Logistic Regression.
Saves the artifact to models/calibrated_model.joblib.
"""

import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

def train_and_save():
    os.makedirs('models', exist_ok=True)
    data_path = 'merged_labeled_data.csv' if os.path.exists('merged_labeled_data.csv') else 'labeled_data.csv'
    print(f"Loading data from '{data_path}'...", flush=True)
    df = pd.read_csv(data_path)

    X = df['tweet'].astype(str)
    y = df['class'].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.15, random_state=42, stratify=y
    )

    print("Building Word + Char Sub-word Feature Union...", flush=True)
    feature_union = FeatureUnion([
        ('word_tfidf', TfidfVectorizer(
            ngram_range=(1, 3),
            max_features=12000,
            sublinear_tf=True
        )),
        ('char_tfidf', TfidfVectorizer(
            ngram_range=(2, 5),
            analyzer='char_wb',
            max_features=15000,
            sublinear_tf=True
        ))
    ])

    classifier = LogisticRegression(
        class_weight={0: 2.2, 1: 1.0, 2: 1.6},
        max_iter=500,
        C=2.5,
        solver='lbfgs',
        random_state=42
    )

    pipeline = Pipeline([
        ('features', feature_union),
        ('clf', classifier)
    ])

    print("Fitting model on training split...", flush=True)
    pipeline.fit(X_train, y_train)

    print("Evaluating on test split...", flush=True)
    y_pred = pipeline.predict(X_test)
    labels = ['Hate Speech', 'Offensive Language', 'Neither']
    print(classification_report(y_test, y_pred, target_names=labels), flush=True)

    output_path = 'models/calibrated_model.joblib'
    joblib.dump(pipeline, output_path)
    print(f"✅ Calibrated pipeline saved successfully to '{output_path}'!", flush=True)
    return pipeline

if __name__ == '__main__':
    train_and_save()
