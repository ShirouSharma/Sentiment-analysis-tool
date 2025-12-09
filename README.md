# Sentiment Analysis Tool

AI-powered sentiment analysis tool for analyzing text sentiment from social media data using NLP techniques and machine learning.

## Features

- 🤖 **Machine Learning Model**: Logistic Regression with TF-IDF vectorization
- 📊 **Data Visualization**: Interactive charts and word clouds using Matplotlib
- 🌐 **Web Interface**: Modern Flask web application with glassmorphism design
- 📁 **Batch Processing**: Analyze multiple texts from CSV/TXT files
- 📈 **Real-time Analysis**: Instant sentiment prediction with confidence scores
- ☁️ **Cloud Ready**: Deployment guide for AWS EC2

## Tech Stack

- **Backend**: Python, Flask, Scikit-learn
- **NLP**: NLTK, TF-IDF Vectorization
- **Data Processing**: Pandas, NumPy
- **Visualization**: Matplotlib, WordCloud
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Deployment**: Gunicorn, Nginx, AWS EC2

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Local Setup

1. **Clone or download the repository**

```bash
cd sentiment-analysis-tool
```

2. **Create virtual environment**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Download NLTK data**

```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('punkt_tab')"
```

5. **Train the model**

```bash
python -c "from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()"
```

6. **Run the application**

```bash
python app.py
```

7. **Open your browser**

Navigate to: `http://localhost:5000`

## Usage

### Single Text Analysis

1. Navigate to the "Single Text Analysis" tab
2. Enter or paste your text
3. Click "Analyze Sentiment"
4. View the sentiment result with confidence score

### Batch Analysis

1. Navigate to the "Batch Analysis" tab
2. Upload a CSV or TXT file containing texts
3. Click "Analyze Batch"
4. View visualizations and download results

### CSV Format

For batch analysis, your CSV should have a column named `text`, `content`, or similar:

```csv
text
This product is amazing!
Terrible experience.
It's okay, nothing special.
```

## Project Structure

```
sentiment-analysis-tool/
├── app.py                      # Flask application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── model/
│   ├── __init__.py
│   ├── preprocessor.py        # Text preprocessing
│   ├── sentiment_model.py     # ML model
│   └── visualizer.py          # Visualization functions
├── data/
│   ├── sample_tweets.csv      # Training dataset
│   └── trained_model.pkl      # Saved model
├── static/
│   ├── css/
│   │   └── style.css         # Styling
│   └── js/
│       └── main.js           # Frontend logic
├── templates/
│   └── index.html            # Main page
└── deployment/
    ├── deploy_guide.md       # AWS deployment guide
    └── startup.sh            # Startup script
```

## Model Details

- **Algorithm**: Logistic Regression
- **Vectorization**: TF-IDF (max 5000 features, bigrams)
- **Classes**: Positive, Negative, Neutral
- **Training Data**: 500+ labeled social media texts
- **Preprocessing**: Tokenization, lemmatization, stop word removal

## API Endpoints

### POST /analyze
Analyze single text sentiment

**Request:**
```json
{
  "text": "This is amazing!"
}
```

**Response:**
```json
{
  "sentiment": "positive",
  "confidence": 0.95,
  "probabilities": {
    "positive": 0.95,
    "neutral": 0.03,
    "negative": 0.02
  }
}
```

### POST /analyze_batch
Analyze multiple texts from uploaded file

**Request:** Multipart form data with file

**Response:**
```json
{
  "results": [...],
  "visualizations": {...},
  "total_analyzed": 100
}
```

### GET /download_results
Download last batch analysis results as CSV

### GET /health
Health check endpoint

## Deployment

See [deployment/deploy_guide.md](deployment/deploy_guide.md) for detailed AWS EC2 deployment instructions.

### Quick Deploy to AWS EC2

1. Launch Ubuntu EC2 instance (t2.medium recommended)
2. Configure security groups (ports 22, 80, 5000)
3. Upload project files
4. Run deployment commands (see deploy_guide.md)
5. Access via `http://your-ec2-ip`

## Development

### Adding Training Data

Add more labeled data to `data/sample_tweets.csv`:

```csv
text,sentiment
Your text here,positive
```

Then retrain:

```bash
python -c "from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()"
```

### Customizing the Model

Edit `model/sentiment_model.py` to:
- Change model parameters
- Use different algorithms (SVM, Naive Bayes, etc.)
- Adjust feature extraction

## Performance

- **Accuracy**: ~85% on test set (varies with training data)
- **Inference Time**: <100ms per text
- **Batch Processing**: Up to 1000 texts per request
- **File Size Limit**: 16MB

## Troubleshooting

### Model not found error
```bash
python -c "from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()"
```

### NLTK data not found
```bash
python -c "import nltk; nltk.download('all')"
```

### Port already in use
Change port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8000)
```

## Contributing

Contributions are welcome! Areas for improvement:
- Add more training data
- Implement deep learning models
- Add more visualization types
- Improve UI/UX
- Add authentication
- API rate limiting

## License

This project is open source and available for educational and personal use.

## Acknowledgments

- Scikit-learn for machine learning tools
- NLTK for NLP preprocessing
- Flask for web framework
- Matplotlib for visualizations

## Contact

For questions or support, please open an issue or contact the maintainer.

---

**Built with ❤️ using Python, Flask, and Scikit-learn**
