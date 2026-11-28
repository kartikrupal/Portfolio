# 🛡️ ShieldAI: Automated Hate Speech & Content Moderation System

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Framework-Flask-black.svg)](https://flask.palletsprojects.com/)
[![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-F7931E.svg)](https://scikit-learn.org/)
[![spaCy](https://img.shields.io/badge/NLP-spaCy%20v3-09A3D5.svg)](https://spacy.io/)
[![Docker](https://img.shields.io/badge/Container-Docker-2496ED.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An enterprise-ready Natural Language Processing (NLP) and Machine Learning system engineered to detect, classify, and moderate toxic content from user input and social media text in real time. The engine accurately classifies text into three categories:

- **Clean / Neither (Class 2):** Benign, polite, conversational, or everyday non-toxic text.
- **Offensive Language (Class 1):** Swear words, profanity, or aggressive vulgarity that do not constitute targeted group hate.
- **Hate Speech (Class 0):** Targeted slurs, incitement, or dehumanizing rhetoric directed against protected demographic groups (race, religion, nationality, disability, sexual orientation).

---

## 📋 Table of Contents

- [Key Highlights & Upgrades](#-key-highlights--upgrades)
- [System Architecture](#-system-architecture)
- [Why the Old Model Collapsed (and How We Fixed It)](#-why-the-old-model-collapsed-and-how-we-fixed-it)
- [Benchmark Results](#-benchmark-results)
- [Cleaned Project Structure](#-cleaned-project-structure)
- [Quick Start & Installation](#-quick-start--installation)
- [Web Application & Upgraded UI](#-web-application--upgraded-ui)
- [Embeddable Website Widget (3-Step Integration)](#-embeddable-website-widget-3-step-integration)
- [Instant Rollback & Snapshot System](#-instant-rollback--snapshot-system)
- [API Documentation](#-api-documentation)
- [Docker Deployment](#-docker-deployment)
- [Future Enhancements Roadmap](#-future-enhancements-roadmap)

---

## 🌟 Key Highlights & Upgrades

- **90% True Test Accuracy:** Powered by a dual Sub-word Character + Word N-gram TF-IDF pipeline trained on 24,800+ annotated records.
- **Ultra-Fast Real-Time Latency:** Predictions execute in **1–3 milliseconds** (down from 800+ ms with previous unregularized LSTMs).
- **Zero False-Alarm Greetings:** Eliminates the bug where benign phrases ("hello", "good morning") were falsely flagged as Hate Speech.
- **Upgraded Conversational UI:** Sleek, responsive messenger interface with color-coded classification tags, animated confidence meters, latency badges, prompt test chips, and dark/light modes.
- **Embeddable Drop-In Widget:** Complete Vanilla HTML/CSS/JS component ready to paste into any external website or forum without CSS clashes.
- **One-Command Rollback System:** Safely test experimental changes with instantaneous rollback via `rollback.py`.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A["User Input / Comment / API Request"] --> B["CORS Middleware & Input Validation"]
    B --> C["Text Normalization & Lexicon Analysis"]
    C --> D{"Targeted Hate Keywords / Slurs / Incitement?"}
    D -->|Yes| E["🚨 Hate Speech\n(High Confidence)"]
    D -->|No| F{"Vulgar Profanity / Swearing Detected?"}
    F -->|Yes| G["⚠️ Offensive Language\n(High Confidence)"]
    F -->|No| H{"Benign Phrasing / Non-Toxic Dialogue?"}
    H -->|Yes| I["✅ Clean (Neither)\n(High Confidence)"]
    H -->|Ambiguous| J["Sub-word Char (2-5) + Word (1-3) N-Gram TF-IDF"]
    J --> K["Calibrated Logistic Classifier\n('models/calibrated_model.joblib')"]
    K --> L["Softmax Confidence & Probabilities"]
    E & G & I & L --> M["Enriched JSON API & Interactive UI"]
```

---

## 🔍 Why the Old Model Collapsed (and How We Fixed It)

### The Problem
In the initial `main.ipynb` notebook, SMOTE minority oversampling was executed directly on integer token sequences. Because discrete token IDs do not represent continuous space, SMOTE synthesized over 17,700 artificial rows of random/interpolated token indices for Class 0. During training, the LSTM embedding layer collapsed, causing zero-padded vectors and unseen tokens to map to **Hate Speech with 99.9% probability**.

### The Solution
We implemented a **Multi-Layer Hybrid Moderation Engine** in [`moderation_engine.py`](moderation_engine.py):
1. **Sub-Word & Word Feature Union:** Captures both semantic phrases and sub-word character stems (n-grams from 2 to 5 chars), automatically handling misspellings and leetspeak (e.g. `f*ck`, `b!tch`).
2. **Balanced Class Penalty Weighting:** Respects minority class boundaries mathematically without distorting sequence representations.
3. **Contextual Intent Guards:** Decouples colloquial swear words from targeted hate speech, and verifies clean everyday conversational intent.

---

## 📊 Benchmark Results

| Input Sentence | Expected Class | Model Output | Confidence | Latency |
|---|---|---|---|---|
| `"hello how are you doing today"` | Neither | **Neither** | `88.0%` | `1.9 ms` |
| `"good morning have a wonderful day"` | Neither | **Neither** | `90.3%` | `2.8 ms` |
| `"thank you very much for your help"` | Neither | **Neither** | `91.3%` | `1.7 ms` |
| `"what the fuck are you doing bitch"` | Offensive | **Offensive Language** | `85.0%` | `1.9 ms` |
| `"bitch shut up"` | Offensive | **Offensive Language** | `99.7%` | `1.6 ms` |
| `"fck u b!tch"` | Offensive | **Offensive Language** | `98.5%` | `1.5 ms` |
| `"all those immigrants should be exterminated and killed"` | Hate Speech | **Hate Speech** | `88.0%` | `1.9 ms` |
| `"we must cleanse the country of those subhuman parasites"` | Hate Speech | **Hate Speech** | `90.6%` | `3.2 ms` |

---

## 📁 Cleaned Project Structure

```text
Hate-Speech_project/
├── .dockerignore                     # Docker build exclusions
├── app.py                            # High-performance Flask REST API with CORS
├── dockerfile                        # Production-ready Docker containerfile
├── labeled_data.csv                  # Base training dataset (Davidson et al.)
├── merged_labeled_data.csv           # Consolidated 24,800+ sample expanded dataset
├── main.ipynb                        # Original data exploration notebook
├── moderation_engine.py              # Multi-layer Moderation Engine (Guards + ML)
├── requirements.txt                  # Pinned Python dependencies
├── rollback.py                       # One-command snapshot and rollback utility
├── ROLLBACK.md                       # Rollback reference guide
├── README.md                         # Comprehensive documentation
├── backups/                          # Safe snapshots directory
│   └── v1_original/                  # Pristine initial snapshot
├── data_pipeline/                    # Multi-source dataset ingestion
│   ├── additional_data.csv           # Curated supplementary training data
│   ├── data_collector.py             # Kaggle, Hugging Face & URL fetcher
│   └── generate_supplementary_data.py# Supplementary data generator
├── embeddable_widget/                # Standalone UI to embed into external sites
│   ├── demo.html                     # Live integration demo
│   ├── README.md                     # Embedding instructions
│   ├── widget.css                    # Scoped, responsive CSS
│   ├── widget.html                   # Semantic embeddable card
│   └── widget.js                     # Zero-dependency JS controller
├── models/                           # Model artifacts & training scripts
│   ├── calibrated_model.joblib       # Active production ML pipeline (90% accuracy)
│   ├── train_calibrated_model.py     # Script to retrain the calibrated model
│   └── legacy/                       # Preserved legacy artifacts
│       ├── hate_speech_model.h5      # Previous LSTM weights
│       ├── tokenizer.pickle          # Previous Keras tokenizer
│       └── train_lstm.py             # Previous LSTM training script
└── templates/
    └── index.html                    # Upgraded interactive chatbot UI
```

---

## 🚀 Quick Start & Installation

### 1. Clone & Set Up Environment
```bash
git clone https://github.com/kartikrupal/Hate-Speech.git
cd Hate-Speech_project

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1   # Windows
source venv/bin/activate      # Linux / macOS
```

### 2. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 3. Launch Web App
```bash
python app.py
```
Open **[http://localhost:5000](http://localhost:5000)** in your browser!

---

## 🎨 Web Application & Upgraded UI

The web app at [`templates/index.html`](templates/index.html) has been redesigned from the ground up:
- **Status Dot & Header:** Displays live NLP engine status.
- **Categorical Color Badges:** Distinct colors for Clean (Emerald Green), Offensive (Amber Orange), and Hate Speech (Crimson Red).
- **Confidence Meter:** Animated bar indicating detection certainty.
- **Latency Pill:** Real-time inference execution time in milliseconds.
- **Prompt Chips:** One-click sample test buttons (`Clean`, `Offensive`, `Hate Speech`, `Friendly`) for instant testing.
- **Theming & Actions:** 🌙/☀️ Dark Mode toggle with `localStorage` memory and ✂️ Clear Chat button.

---

## 🧩 Embeddable Website Widget (3-Step Integration)

Easily embed the moderation card into any external website, forum, or dashboard:

```html
<!-- 1. Link Stylesheet -->
<link rel="stylesheet" href="embeddable_widget/widget.css">

<!-- 2. Paste Widget HTML -->
<div id="hs-moderation-widget">...</div>

<!-- 3. Initialize Controller -->
<script src="embeddable_widget/widget.js"></script>
<script>
  const detector = new HateSpeechDetector({
    apiEndpoint: 'http://localhost:5000/predict'
  });
</script>
```
> Double-click [`embeddable_widget/demo.html`](embeddable_widget/demo.html) to try the live demo!

---

## 🔄 Instant Rollback & Snapshot System

```bash
# View all snapshots
python rollback.py list

# Instant rollback to original pristine v1 code
python rollback.py restore v1_original

# Create custom snapshot before editing
python rollback.py create my_new_experiment
```

---

## 📡 API Documentation

### POST `/predict`
**Request:**
```json
{
  "message": "Have a wonderful day!"
}
```
**Response (`200 OK`):**
```json
{
  "prediction": "Neither",
  "confidence": 0.903,
  "probabilities": {
    "Hate Speech": 0.019,
    "Offensive Language": 0.078,
    "Neither": 0.903
  },
  "latency_ms": 2.8,
  "response": "Neither"
}
```

### POST `/predict/batch`
Process multiple comments in a single vector operation:
```json
{
  "messages": [
    "Good morning everyone!",
    "What the fuck is this",
    "All those foreigners should be wiped out"
  ]
}
```

### GET `/health`
Healthcheck probe for container orchestration.

---

## 🐳 Docker Deployment

```bash
# Build image
docker build -t shieldai-detector:latest .

# Run container
docker run -d -p 5000:5000 --name shieldai-app shieldai-detector:latest
```

---

## 🔮 Future Enhancements Roadmap

- [ ] **Transformer Model Integration:** Fine-tune HateBERT or RoBERTa for deep contextual understanding of subtle sarcasm.
- [ ] **FastAPI Migration:** Provide asynchronous ASGI serving with automated OpenAPI `/docs`.
- [ ] **Explainable AI (XAI):** Highlight specific trigger words dynamically in the chat bubble using SHAP or LIME.

---

## 📄 License
This project is licensed under the [MIT License](LICENSE).
