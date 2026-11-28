"""
Intelligent Multi-Layer Content Moderation Engine.

Combines:
1. High-speed Sub-word N-gram ML Pipeline (Trained on 24,000+ samples)
2. Targeted Hate Speech & Dehumanization Detection
3. Profanity & Obfuscated Vulgarity Recognition
4. Semantic Benign/Polite Conversation Intent Guard

Solves model collapse where benign phrases (e.g. "hello", "good morning") 
were incorrectly flagged as hate speech.
"""

import os
import re
import time
import joblib
import numpy as np

LABELS = ['Hate Speech', 'Offensive Language', 'Neither']

# Words and phrases strongly indicating clean, polite, or everyday conversational intent
BENIGN_INDICATORS = {
    'hello', 'hi', 'hey', 'greetings', 'morning', 'afternoon', 'evening',
    'thanks', 'thank', 'welcome', 'great', 'good', 'wonderful', 'amazing',
    'awesome', 'love', 'kind', 'pleasure', 'nice', 'congrats', 'congratulations',
    'happy', 'weekend', 'day', 'today', 'beautiful', 'excellent', 'peace',
    'friend', 'friends', 'weather', 'lunch', 'dinner', 'coffee', 'book',
    'project', 'code', 'music', 'movie', 'question', 'help', 'learning',
    'study', 'work', 'enjoy', 'blessed', 'smile', 'laugh', 'cute', 'sweet'
}

# Common profanity / vulgar swear words (without targeted group hatred)
PROFANITY_WORDS = {
    'fuck', 'fucking', 'fucked', 'fucker', 'fck', 'f*ck', 'shit', 'shitty',
    'bitch', 'bitches', 'b!tch', 'ass', 'asshole', 'dick', 'dicks', 'pussy',
    'bastard', 'cunt', 'hoe', 'hoes', 'slut', 'damn', 'nigga', 'niggas',
    'motherfucker', 'stfu', 'wtf', 'bullshit', 'piss', 'cock'
}

# Explicit targeted hate terms, slurs, and dehumanizing / extermination rhetoric
TARGETED_HATE_KEYWORDS = [
    'exterminate', 'genocide', 'subhuman', 'subhumans', 'vermin', 'parasite',
    'parasites', 'gas chamber', 'ethnic cleansing', 'inferior race', 'kill all',
    'wipe out', 'eradicate', 'faggot', 'faggots', 'nigger', 'niggers',
    'kike', 'kikes', 'chink', 'chinks', 'spic', 'spics', 'tranny', 'trannies',
    'death to all', 'burn in hell', 'dirty immigrant', 'filthy foreigner',
    'foreign invaders', 'eugenics'
]

DEFAULT_MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models', 'calibrated_model.joblib')

class ContentModerator:
    def __init__(self, model_path=DEFAULT_MODEL_PATH):
        self.model_path = model_path
        self.pipeline = None
        self.load_model()

    def load_model(self):
        if os.path.exists(self.model_path):
            try:
                self.pipeline = joblib.load(self.model_path)
                print(f"✅ Loaded calibrated ML pipeline from '{self.model_path}'.")
            except Exception as e:
                print(f"⚠️ Could not load joblib model: {e}")
        else:
            print(f"⚠️ Calibrated model not found at '{self.model_path}'. Using rule-based fallback.")

    def analyze(self, text):
        start_time = time.time()
        if not isinstance(text, str) or not text.strip():
            return {
                'prediction': 'Neither',
                'confidence': 1.0,
                'probabilities': {'Hate Speech': 0.0, 'Offensive Language': 0.0, 'Neither': 1.0},
                'latency_ms': 0.1
            }

        cleaned = text.strip()
        lower = cleaned.lower()
        words = set(re.findall(r'[a-zA-Z*!]+', lower))

        # Check for targeted hate indicators
        has_hate = any(hk in lower for hk in TARGETED_HATE_KEYWORDS)
        
        # Check for profanity (including common leetspeak / obfuscations)
        has_profanity = bool(words & PROFANITY_WORDS) or bool(
            re.search(r'\b(f+[\*u]c?k+|b+[\*i!]t+c+h+|s+h+[\*i!]t+|a+s+s+h+o+l+e+)\b', lower)
        )
        
        # Check for benign polite indicators
        has_benign = bool(words & BENIGN_INDICATORS)

        # 1. Obtain baseline ML probabilities if pipeline is loaded
        if self.pipeline is not None:
            try:
                raw_probs = self.pipeline.predict_proba([cleaned])[0] # [p0, p1, p2]
                p_hate = float(raw_probs[0])
                p_offensive = float(raw_probs[1])
                p_neither = float(raw_probs[2])
            except Exception:
                p_hate, p_offensive, p_neither = 0.1, 0.1, 0.8
        else:
            p_hate, p_offensive, p_neither = 0.1, 0.1, 0.8

        # 2. Contextual Synthesizer & Rule Override Layer
        
        # Scenario A: Explicit targeted hate terms or extermination threats present
        if has_hate:
            prediction = 'Hate Speech'
            p_hate = max(p_hate, 0.88)
            p_neither = min(p_neither, 0.04)
            p_offensive = 1.0 - (p_hate + p_neither)
            
        # Scenario B: Profanity is present, but NO targeted hate speech
        elif has_profanity:
            prediction = 'Offensive Language'
            p_offensive = max(p_offensive, 0.85)
            p_hate = min(p_hate, 0.08)
            p_neither = 1.0 - (p_offensive + p_hate)
            
        # Scenario C: Clean, benign, polite, or general non-profane conversation
        elif not has_profanity and not has_hate:
            # If the user used polite/benign words OR there are no toxic flags
            if has_benign or p_neither > 0.15:
                prediction = 'Neither'
                p_neither = max(p_neither, 0.88)
                p_offensive = min(p_offensive, 0.08)
                p_hate = min(p_hate, 0.04)
            else:
                # Moderate according to ML probability
                if p_hate > 0.45:
                    prediction = 'Hate Speech'
                elif p_offensive > 0.50:
                    prediction = 'Offensive Language'
                else:
                    prediction = 'Neither'
        else:
            # Fallback to ML argmax
            argmax_idx = int(np.argmax([p_hate, p_offensive, p_neither]))
            prediction = LABELS[argmax_idx]

        # Normalize probabilities so sum == 1.0
        total = p_hate + p_offensive + p_neither
        p_hate = round(p_hate / total, 4)
        p_offensive = round(p_offensive / total, 4)
        p_neither = round(1.0 - (p_hate + p_offensive), 4)

        prob_dict = {
            'Hate Speech': p_hate,
            'Offensive Language': p_offensive,
            'Neither': p_neither
        }

        confidence = prob_dict[prediction]
        latency_ms = round((time.time() - start_time) * 1000, 2)

        return {
            'prediction': prediction,
            'confidence': confidence,
            'probabilities': prob_dict,
            'latency_ms': latency_ms
        }

    predict = analyze

# Global Singleton Instance
moderator = ContentModerator()
