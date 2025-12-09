"""
Sentiment analysis model using Scikit-learn.
Implements training, prediction, and evaluation functionality.
"""

import os
import pickle
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from .preprocessor import TextPreprocessor


class SentimentModel:
    """Sentiment analysis model with training and prediction capabilities."""
    
    def __init__(self, model_path='data/trained_model.pkl'):
        """
        Initialize the sentiment model.
        
        Args:
            model_path (str): Path to save/load the trained model
        """
        self.model_path = model_path
        self.preprocessor = TextPreprocessor()
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.8
        )
        self.classifier = LogisticRegression(
            max_iter=1000,
            C=1.0,
            random_state=42,
            class_weight='balanced'
        )
        self.is_trained = False
        self.label_mapping = {'negative': 0, 'neutral': 1, 'positive': 2}
        self.reverse_label_mapping = {0: 'negative', 1: 'neutral', 2: 'positive'}
    
    def train(self, data_path='data/sample_tweets.csv'):
        """
        Train the sentiment model on provided data.
        
        Args:
            data_path (str): Path to training data CSV
            
        Returns:
            dict: Training metrics
        """
        print("Loading training data...")
        df = pd.read_csv(data_path)
        
        # Preprocess texts
        print("Preprocessing texts...")
        df['processed_text'] = self.preprocessor.preprocess_batch(df['text'].values)
        
        # Detect unique sentiments in the data
        unique_sentiments = sorted(df['sentiment'].unique())
        print(f"Detected sentiments: {unique_sentiments}")
        
        # Update label mappings based on actual data
        self.label_mapping = {sentiment: idx for idx, sentiment in enumerate(unique_sentiments)}
        self.reverse_label_mapping = {idx: sentiment for sentiment, idx in self.label_mapping.items()}
        
        # Map labels to integers
        df['label'] = df['sentiment'].map(self.label_mapping)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            df['processed_text'],
            df['label'],
            test_size=0.2,
            random_state=42,
            stratify=df['label']
        )
        
        # Vectorize
        print("Vectorizing texts...")
        X_train_vec = self.vectorizer.fit_transform(X_train)
        X_test_vec = self.vectorizer.transform(X_test)
        
        # Train classifier
        print("Training classifier...")
        self.classifier.fit(X_train_vec, y_train)
        
        # Evaluate
        y_pred = self.classifier.predict(X_test_vec)
        
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, average='weighted'),
            'recall': recall_score(y_test, y_pred, average='weighted'),
            'f1_score': f1_score(y_test, y_pred, average='weighted')
        }
        
        print("\n=== Training Results ===")
        print(f"Accuracy: {metrics['accuracy']:.4f}")
        print(f"Precision: {metrics['precision']:.4f}")
        print(f"Recall: {metrics['recall']:.4f}")
        print(f"F1 Score: {metrics['f1_score']:.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=unique_sentiments))
        
        self.is_trained = True
        
        # Save model
        self.save_model()
        
        return metrics
    
    def predict(self, text):
        """
        Predict sentiment for a single text.
        
        Args:
            text (str): Input text
            
        Returns:
            dict: Prediction results with sentiment and confidence
        """
        if not self.is_trained:
            self.load_model()
        
        # Preprocess
        processed = self.preprocessor.preprocess(text)
        
        # Vectorize
        vectorized = self.vectorizer.transform([processed])
        
        # Predict
        prediction = self.classifier.predict(vectorized)[0]
        probabilities = self.classifier.predict_proba(vectorized)[0]
        
        sentiment = self.reverse_label_mapping[prediction]
        confidence = float(probabilities[prediction])
        
        # Build probabilities dict for all classes in the model
        prob_dict = {}
        for idx, prob in enumerate(probabilities):
            class_name = self.reverse_label_mapping[idx]
            prob_dict[class_name] = float(prob)
        
        # Add missing classes with 0 probability for backward compatibility
        for class_name in ['negative', 'neutral', 'positive']:
            if class_name not in prob_dict:
                prob_dict[class_name] = 0.0
        
        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'probabilities': prob_dict
        }
    
    def predict_batch(self, texts):
        """
        Predict sentiment for multiple texts.
        
        Args:
            texts (list): List of input texts
            
        Returns:
            list: List of prediction results
        """
        if not self.is_trained:
            self.load_model()
        
        results = []
        for text in texts:
            try:
                result = self.predict(text)
                result['text'] = text
                results.append(result)
            except Exception as e:
                results.append({
                    'text': text,
                    'sentiment': 'error',
                    'confidence': 0.0,
                    'error': str(e)
                })
        
        return results
    
    def save_model(self):
        """Save the trained model to disk."""
        model_data = {
            'vectorizer': self.vectorizer,
            'classifier': self.classifier,
            'label_mapping': self.label_mapping,
            'reverse_label_mapping': self.reverse_label_mapping
        }
        
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"\nModel saved to {self.model_path}")
    
    def load_model(self):
        """Load a trained model from disk."""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Model file not found at {self.model_path}. "
                "Please train the model first."
            )
        
        with open(self.model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.vectorizer = model_data['vectorizer']
        self.classifier = model_data['classifier']
        self.label_mapping = model_data['label_mapping']
        self.reverse_label_mapping = model_data['reverse_label_mapping']
        self.is_trained = True
        
        print(f"Model loaded from {self.model_path}")


if __name__ == "__main__":
    # Test the model
    model = SentimentModel()
    
    # Check if model exists, otherwise train
    if os.path.exists('data/sample_tweets.csv'):
        model.train()
        
        # Test predictions
        test_texts = [
            "I love this product! It's amazing!",
            "This is terrible. Worst experience ever.",
            "It's okay, nothing special."
        ]
        
        print("\n=== Test Predictions ===")
        for text in test_texts:
            result = model.predict(text)
            print(f"\nText: {text}")
            print(f"Sentiment: {result['sentiment']} (confidence: {result['confidence']:.2f})")
    else:
        print("Training data not found. Please create data/sample_tweets.csv first.")
