"""
Text preprocessing module for sentiment analysis.
Handles cleaning, tokenization, and feature extraction.
"""

import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)

# Note: punkt_tab is optional and can cause issues on some systems
# The punkt tokenizer works fine without it


class TextPreprocessor:
    """Handles all text preprocessing operations."""
    
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        # Keep some sentiment-bearing words that are typically stop words
        self.stop_words -= {'not', 'no', 'nor', 'but', 'against', 'up', 'down'}
    
    def clean_text(self, text):
        """
        Clean text by removing URLs, mentions, hashtags, and special characters.
        
        Args:
            text (str): Raw text to clean
            
        Returns:
            str: Cleaned text
        """
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)
        
        # Remove emojis and special characters (keep basic punctuation for now)
        text = re.sub(r'[^\w\s.,!?]', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def tokenize_and_lemmatize(self, text):
        """
        Tokenize text and apply lemmatization.
        
        Args:
            text (str): Cleaned text
            
        Returns:
            list: List of processed tokens
        """
        # Tokenize - use simple split as fallback if NLTK fails
        try:
            tokens = word_tokenize(text)
        except:
            # Fallback to simple tokenization
            tokens = text.split()
        
        # Remove punctuation and stop words, then lemmatize
        processed_tokens = []
        for token in tokens:
            if token not in string.punctuation and token not in self.stop_words:
                try:
                    lemmatized = self.lemmatizer.lemmatize(token)
                except:
                    lemmatized = token  # Fallback to original token
                if len(lemmatized) > 2:  # Filter very short words
                    processed_tokens.append(lemmatized)
        
        return processed_tokens
    
    def preprocess(self, text):
        """
        Complete preprocessing pipeline.
        
        Args:
            text (str): Raw text
            
        Returns:
            str: Preprocessed text ready for vectorization
        """
        cleaned = self.clean_text(text)
        tokens = self.tokenize_and_lemmatize(cleaned)
        return ' '.join(tokens)
    
    def preprocess_batch(self, texts):
        """
        Preprocess a batch of texts.
        
        Args:
            texts (list): List of raw texts
            
        Returns:
            list: List of preprocessed texts
        """
        return [self.preprocess(text) for text in texts]


def preprocess_text(text):
    """
    Convenience function for preprocessing a single text.
    
    Args:
        text (str): Raw text
        
    Returns:
        str: Preprocessed text
    """
    preprocessor = TextPreprocessor()
    return preprocessor.preprocess(text)


if __name__ == "__main__":
    # Test the preprocessor
    sample_text = "This is AMAZING! 😊 Check out https://example.com #happy @user123"
    preprocessor = TextPreprocessor()
    result = preprocessor.preprocess(sample_text)
    print(f"Original: {sample_text}")
    print(f"Processed: {result}")
