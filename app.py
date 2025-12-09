"""
Flask web application for sentiment analysis.
Provides web interface and API endpoints for text sentiment analysis.
"""

import os
import io
import pandas as pd
from flask import Flask, render_template, request, jsonify, session, send_file
from werkzeug.utils import secure_filename
from model.sentiment_model import SentimentModel
from model.visualizer import create_all_visualizations

app = Flask(__name__)
app.secret_key = 'sentiment-analysis-secret-key-2024'  # Change in production
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'data/uploads'

# Initialize model
model = SentimentModel()

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'csv', 'txt'}


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze_text():
    """
    Analyze sentiment of a single text.
    
    Expected JSON: {"text": "text to analyze"}
    Returns: {"sentiment": "positive/negative/neutral", "confidence": 0.95, ...}
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        text = data['text'].strip()
        
        if not text:
            return jsonify({'error': 'Empty text provided'}), 400
        
        # Predict sentiment
        result = model.predict(text)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/analyze_batch', methods=['POST'])
def analyze_batch():
    """
    Analyze sentiment of multiple texts from uploaded file.
    
    Expected: CSV or TXT file with texts
    Returns: JSON with results and visualizations
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload CSV or TXT'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Read texts from file
        texts = []
        
        if filename.endswith('.csv'):
            df = pd.read_csv(filepath)
            # Try to find text column
            text_column = None
            for col in ['text', 'Text', 'content', 'Content', 'message', 'Message']:
                if col in df.columns:
                    text_column = col
                    break
            
            if text_column is None:
                # Use first column
                text_column = df.columns[0]
            
            texts = df[text_column].astype(str).tolist()
        
        elif filename.endswith('.txt'):
            with open(filepath, 'r', encoding='utf-8') as f:
                texts = [line.strip() for line in f if line.strip()]
        
        if not texts:
            return jsonify({'error': 'No texts found in file'}), 400
        
        # Limit to 1000 texts for performance
        if len(texts) > 1000:
            texts = texts[:1000]
        
        # Predict sentiments
        results = model.predict_batch(texts)
        
        # Create visualizations
        visualizations = create_all_visualizations(results)
        
        # Store results in session for download
        session['last_results'] = results
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify({
            'results': results,
            'visualizations': visualizations,
            'total_analyzed': len(results)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/download_results')
def download_results():
    """Download the last batch analysis results as CSV."""
    try:
        if 'last_results' not in session:
            return jsonify({'error': 'No results to download'}), 400
        
        results = session['last_results']
        
        # Create DataFrame
        df = pd.DataFrame(results)
        
        # Create CSV in memory
        output = io.StringIO()
        df.to_csv(output, index=False)
        output.seek(0)
        
        # Convert to bytes
        mem = io.BytesIO()
        mem.write(output.getvalue().encode('utf-8'))
        mem.seek(0)
        
        return send_file(
            mem,
            mimetype='text/csv',
            as_attachment=True,
            download_name='sentiment_analysis_results.csv'
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model.is_trained
    })


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error."""
    return jsonify({'error': 'File too large. Maximum size is 16MB'}), 413


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # Load or train model
    if not os.path.exists('data/trained_model.pkl'):
        print("No trained model found. Training new model...")
        if os.path.exists('data/sample_tweets.csv'):
            model.train()
        else:
            print("WARNING: No training data found. Please add data/sample_tweets.csv")
    else:
        model.load_model()
        print("Model loaded successfully!")
    
    # Run Flask app
    print("\n" + "="*50)
    print("Sentiment Analysis Tool - Web Application")
    print("="*50)
    print("Starting server at http://127.0.0.1:5000")
    print("Press CTRL+C to quit")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
