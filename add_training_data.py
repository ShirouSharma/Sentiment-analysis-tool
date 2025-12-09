"""
Interactive script to add labeled training data to the sentiment analysis model.
"""

import pandas as pd
import os

def add_labeled_data():
    """Interactive script to add labeled data"""
    
    csv_path = 'data/sample_tweets.csv'
    
    # Load existing data
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        print(f"\n{'='*50}")
        print(f"Current dataset size: {len(df)} samples")
        print(f"{'='*50}")
        
        # Show distribution
        print("\nCurrent distribution:")
        print(df['sentiment'].value_counts())
    else:
        df = pd.DataFrame(columns=['text', 'sentiment'])
        print("Creating new dataset...")
    
    print("\n" + "="*50)
    print("Add New Training Data")
    print("="*50)
    print("Instructions:")
    print("- Enter text and its sentiment label")
    print("- Sentiment must be: positive, negative, or neutral")
    print("- Type 'quit' when done")
    print("- Type 'save' to save and continue later")
    print("="*50 + "\n")
    
    new_data = []
    
    while True:
        text = input("Enter text (or 'quit'/'save'): ").strip()
        
        if text.lower() == 'quit':
            break
        
        if text.lower() == 'save':
            if new_data:
                new_df = pd.DataFrame(new_data)
                df = pd.concat([df, new_df], ignore_index=True)
                df.to_csv(csv_path, index=False)
                print(f"\n✓ Saved! Dataset size: {len(df)} samples")
                new_data = []
            else:
                print("No new data to save.")
            continue
        
        if not text:
            print("⚠ Text cannot be empty!")
            continue
        
        sentiment = input("Sentiment (positive/negative/neutral): ").strip().lower()
        
        if sentiment not in ['positive', 'negative', 'neutral']:
            print("⚠ Invalid sentiment! Use: positive, negative, or neutral\n")
            continue
        
        new_data.append({'text': text, 'sentiment': sentiment})
        print(f"✓ Added! Total new: {len(new_data)}\n")
    
    # Save at the end
    if new_data:
        new_df = pd.DataFrame(new_data)
        df = pd.concat([df, new_df], ignore_index=True)
        df.to_csv(csv_path, index=False)
        
        print("\n" + "="*50)
        print(f"✓ Saved! New dataset size: {len(df)} samples")
        print("="*50)
        
        print("\nNew distribution:")
        print(df['sentiment'].value_counts())
        
        print("\n" + "="*50)
        print("Next Steps:")
        print("="*50)
        print("1. Retrain the model:")
        print("   python -c \"from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()\"")
        print("\n2. Restart the Flask app to use the new model")
        print("="*50)
    else:
        print("\nNo new data added.")

if __name__ == "__main__":
    add_labeled_data()
