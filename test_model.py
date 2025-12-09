from model.sentiment_model import SentimentModel

# Load model
model = SentimentModel()
model.load_model()

# Test texts
tests = [
    'This is amazing! I love it!',
    'Terrible product. Very disappointed.',
    'It works fine, nothing special.'
]

print("\n=== Testing Model Predictions ===\n")
for text in tests:
    result = model.predict(text)
    print(f"Text: {text}")
    print(f"Sentiment: {result['sentiment']} (Confidence: {result['confidence']:.2%})")
    print(f"Probabilities: Pos={result['probabilities']['positive']:.2%}, "
          f"Neu={result['probabilities']['neutral']:.2%}, "
          f"Neg={result['probabilities']['negative']:.2%}")
    print()
