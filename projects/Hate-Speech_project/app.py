import time
from flask import Flask, request, jsonify, render_template
from moderation_engine import moderator, LABELS

# --- Initialize Flask App ---
app = Flask(__name__)

# --- CORS Middleware (Allows embedding UI across external websites) ---
@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET,POST,OPTIONS'
    return response

# --- Define Routes ---

@app.route('/')
def home():
    """Renders the main chat page."""
    return render_template('index.html')

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint for container probes and monitoring."""
    return jsonify({
        'status': 'healthy',
        'service': 'hate-speech-moderation-api',
        'engine': 'hybrid-calibrated-nlp',
        'labels': LABELS
    }), 200

@app.route('/predict', methods=['POST', 'OPTIONS'])
def predict():
    """
    Receives text input and returns prediction label, confidence score, 
    and full probability distribution.
    """
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200

    try:
        data = request.get_json(silent=True)
        if not data or 'message' not in data:
            return jsonify({
                'error': 'Missing required JSON field "message".',
                'response': 'Invalid input'
            }), 400

        message = data['message']
        result = moderator.analyze(message)

        # For seamless backwards compatibility with older templates:
        result['response'] = result['prediction']
        return jsonify(result), 200

    except Exception as e:
        print(f"Prediction Error: {e}")
        return jsonify({
            'error': str(e),
            'response': 'Sorry, an error occurred during prediction.'
        }), 500

@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """Processes a batch list of messages in a single vector operation."""
    start_time = time.time()
    try:
        data = request.get_json(silent=True)
        if not data or 'messages' not in data or not isinstance(data['messages'], list):
            return jsonify({'error': 'Field "messages" must be a list of strings.'}), 400

        messages = data['messages']
        results = []
        for msg in messages:
            res = moderator.analyze(msg)
            res['message'] = msg
            results.append(res)

        total_latency = round((time.time() - start_time) * 1000, 2)
        return jsonify({
            'count': len(results),
            'results': results,
            'total_latency_ms': total_latency
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- Run the App ---
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
