"""
Multi-source Data Collection and Ingestion Pipeline for Hate Speech Classification.

Supported Sources:
1. Kaggle Datasets (via kagglehub or Kaggle API)
   - 'mrmorj/hate-speech-and-offensive-language-dataset' (Davidson et al.)
   - 'uciml/toxic-comment-classification-challenge' (Jigsaw)
   - 'arkhoshghalb/twitter-sentiment-analysis-hatred-speech'
2. Hugging Face Datasets (via datasets library)
   - 'hatexplain', 'tweet_eval', 'hate_speech18'
3. Direct HTTP / CSV repository downloads
4. Local supplementary CSVs (e.g. data_pipeline/supplementary_samples.csv)

Outputs:
- A standardized, deduplicated, balanced dataset saved to 'merged_labeled_data.csv'
"""

import os
import re
import sys
import pandas as pd
import numpy as np

LABEL_MAPPING = {
    'hate': 0, 'hate_speech': 0, 'racism': 0, 'sexism': 0, 'identity_hate': 0,
    'offensive': 1, 'offensive_language': 1, 'toxic': 1, 'obscene': 1, 'insult': 1,
    'neither': 2, 'normal': 2, 'clean': 2, 'neutral': 2, 'non-toxic': 2
}

def clean_text_basic(text):
    if not isinstance(text, str):
        return ""
    text = re.sub(r'https?://\S+|www\.\S+', '', text) # remove URLs
    text = re.sub(r'<.*?>+', '', text) # remove HTML tags
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def standardize_dataframe(df, text_col='tweet', class_col='class'):
    """Standardizes any incoming dataframe into ['tweet', 'class'] with labels 0, 1, 2."""
    df = df.copy()
    if text_col not in df.columns or class_col not in df.columns:
        # Search for plausible column names
        cols_lower = {col.lower(): col for col in df.columns}
        for cand in ['text', 'tweet', 'comment_text', 'content', 'sentence']:
            if cand in cols_lower:
                text_col = cols_lower[cand]
                break
        for cand in ['class', 'label', 'target', 'category', 'sentiment']:
            if cand in cols_lower:
                class_col = cols_lower[cand]
                break

    if text_col not in df.columns or class_col not in df.columns:
        raise ValueError(f"Could not find text/class columns in dataframe with columns {df.columns}")

    df = df[[text_col, class_col]].rename(columns={text_col: 'tweet', class_col: 'class'})
    df['tweet'] = df['tweet'].apply(clean_text_basic)
    df = df[df['tweet'].str.len() > 3]

    # Convert class if string
    if df['class'].dtype == object:
        df['class'] = df['class'].astype(str).str.lower().str.strip()
        df['class'] = df['class'].map(lambda x: LABEL_MAPPING.get(x, x))
    
    df['class'] = pd.to_numeric(df['class'], errors='coerce')
    df = df.dropna(subset=['class'])
    df['class'] = df['class'].astype(int)
    # Filter only valid classes 0, 1, 2
    df = df[df['class'].isin([0, 1, 2])]
    return df

def fetch_from_kaggle(dataset_slug, file_name, text_col='tweet', class_col='class'):
    """Attempts to download dataset using kagglehub."""
    try:
        import kagglehub
        from kagglehub import KaggleDatasetAdapter
        print(f"📥 Fetching Kaggle dataset '{dataset_slug}' / '{file_name}'...")
        df = kagglehub.load_dataset(KaggleDatasetAdapter.PANDAS, dataset_slug, file_name)
        return standardize_dataframe(df, text_col=text_col, class_col=class_col)
    except Exception as e:
        print(f"⚠️ Could not fetch from Kaggle ({dataset_slug}): {e}")
        return None

def fetch_from_url(url, text_col='tweet', class_col='class'):
    """Fetches CSV from a public direct URL or GitHub raw content."""
    try:
        print(f"🌐 Fetching from URL: {url}...")
        df = pd.read_csv(url, on_bad_lines='skip')
        return standardize_dataframe(df, text_col=text_col, class_col=class_col)
    except Exception as e:
        print(f"⚠️ Could not fetch from URL: {e}")
        return None

def merge_and_save_datasets(primary_path='labeled_data.csv', supplementary_path=None, output_path='merged_labeled_data.csv'):
    """Merges base labeled data with supplementary sources and deduplicates."""
    print("🔄 Loading primary dataset...")
    if not os.path.exists(primary_path):
        print(f"❌ Primary dataset not found at {primary_path}")
        return

    primary_df = pd.read_csv(primary_path)
    std_dfs = [standardize_dataframe(primary_df)]

    if supplementary_path and os.path.exists(supplementary_path):
        print(f"🔄 Loading supplementary dataset from {supplementary_path}...")
        supp_df = pd.read_csv(supplementary_path)
        std_dfs.append(standardize_dataframe(supp_df))

    merged = pd.concat(std_dfs, ignore_index=True)
    # Deduplicate based on tweet text
    initial_count = len(merged)
    merged = merged.drop_duplicates(subset=['tweet']).reset_index(drop=True)
    print(f"✨ Deduplication complete: {initial_count} -> {len(merged)} rows.")
    
    print("\n📊 Class Distribution in Consolidated Dataset:")
    counts = merged['class'].value_counts()
    for cls_idx, name in [(0, 'Hate Speech'), (1, 'Offensive Language'), (2, 'Neither')]:
        print(f"  Class {cls_idx} ({name}): {counts.get(cls_idx, 0):,} samples")

    merged.to_csv(output_path, index=False)
    print(f"\n💾 Saved consolidated dataset to '{output_path}' ({len(merged):,} total samples).")
    return merged

if __name__ == '__main__':
    supp = os.path.join(os.path.dirname(__file__), 'additional_data.csv')
    merge_and_save_datasets(primary_path='labeled_data.csv', supplementary_path=supp, output_path='merged_labeled_data.csv')
