"""
Download and prepare the Sentiment140 dataset (1.6M tweets) for training.
This script downloads a subset of the dataset and formats it for use.
"""

import pandas as pd
import os

def download_sentiment140_subset():
    """
    Download and prepare Sentiment140 dataset.
    Note: Full dataset is ~80MB. This uses a smaller subset.
    """
    
    print("="*60)
    print("Sentiment140 Dataset Downloader")
    print("="*60)
    
    print("\nNote: The full Sentiment140 dataset is 1.6M tweets (~80MB)")
    print("For this demo, we'll create a balanced subset.\n")
    
    # Ask user for size
    while True:
        try:
            size = input("How many samples do you want? (recommended: 5000-50000): ").strip()
            size = int(size)
            if size < 100:
                print("⚠ Too small! Minimum 100 samples.")
                continue
            if size > 1600000:
                print("⚠ Maximum is 1,600,000 samples.")
                continue
            break
        except ValueError:
            print("⚠ Please enter a valid number.")
    
    print(f"\n{'='*60}")
    print("Manual Download Instructions")
    print("="*60)
    print("\nThe Sentiment140 dataset needs to be downloaded manually:")
    print("\n1. Visit: http://help.sentiment140.com/for-students")
    print("2. Download: 'training.1600000.processed.noemoticon.csv'")
    print("3. Place it in the current directory")
    print(f"4. Run this script again\n")
    print("="*60)
    
    csv_file = 'training.1600000.processed.noemoticon.csv'
    
    if not os.path.exists(csv_file):
        print(f"\n⚠ File not found: {csv_file}")
        print("Please download it first following the instructions above.")
        return
    
    print(f"\n✓ Found {csv_file}")
    print("Processing...")
    
    # Load the dataset
    df = pd.read_csv(csv_file, 
                     encoding='latin-1',
                     names=['sentiment', 'id', 'date', 'query', 'user', 'text'])
    
    print(f"Loaded {len(df)} tweets")
    
    # Convert labels (0=negative, 4=positive)
    df['sentiment'] = df['sentiment'].map({0: 'negative', 4: 'positive'})
    
    # Remove any neutral (shouldn't be any, but just in case)
    df = df[df['sentiment'].notna()]
    
    # Sample the requested size (balanced)
    n_per_class = size // 2
    
    df_negative = df[df['sentiment'] == 'negative'].sample(n=min(n_per_class, len(df[df['sentiment'] == 'negative'])), random_state=42)
    df_positive = df[df['sentiment'] == 'positive'].sample(n=min(n_per_class, len(df[df['sentiment'] == 'positive'])), random_state=42)
    
    df_sample = pd.concat([df_negative, df_positive], ignore_index=True)
    
    # Shuffle
    df_sample = df_sample.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Keep only needed columns
    df_sample = df_sample[['text', 'sentiment']]
    
    # Save
    output_file = 'data/sample_tweets.csv'
    df_sample.to_csv(output_file, index=False)
    
    print("\n" + "="*60)
    print("✓ Dataset Prepared Successfully!")
    print("="*60)
    print(f"Total samples: {len(df_sample)}")
    print(f"Saved to: {output_file}")
    print("\nDistribution:")
    print(df_sample['sentiment'].value_counts())
    
    print("\n" + "="*60)
    print("Next Steps:")
    print("="*60)
    print("1. Train the model with new data:")
    print("   python -c \"from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()\"")
    print("\n2. Restart Flask app to use the improved model")
    print("="*60)

if __name__ == "__main__":
    download_sentiment140_subset()
