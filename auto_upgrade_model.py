"""
Automated script to download, prepare, and train with Sentiment140 dataset.
This script handles the entire workflow automatically.
"""

import os
import sys
import urllib.request
import zipfile
import pandas as pd
from pathlib import Path

def download_file(url, filename):
    """Download file with progress indicator"""
    print(f"\nDownloading {filename}...")
    print("This may take a few minutes (file is ~80 MB)...\n")
    
    def progress_hook(count, block_size, total_size):
        percent = int(count * block_size * 100 / total_size)
        sys.stdout.write(f"\rProgress: {percent}% ")
        sys.stdout.flush()
    
    try:
        urllib.request.urlretrieve(url, filename, progress_hook)
        print("\n✓ Download complete!")
        return True
    except Exception as e:
        print(f"\n✗ Download failed: {e}")
        return False

def extract_zip(zip_file, extract_to='.'):
    """Extract ZIP file"""
    print(f"\nExtracting {zip_file}...")
    try:
        with zipfile.ZipFile(zip_file, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print("✓ Extraction complete!")
        return True
    except Exception as e:
        print(f"✗ Extraction failed: {e}")
        return False

def prepare_dataset(csv_file, output_file, sample_size):
    """Process and prepare the dataset"""
    print(f"\nProcessing dataset...")
    print(f"Target size: {sample_size:,} samples")
    
    try:
        # Load the full dataset
        print("Loading CSV (this may take a minute)...")
        df = pd.read_csv(csv_file, 
                         encoding='latin-1',
                         names=['sentiment', 'id', 'date', 'query', 'user', 'text'])
        
        print(f"✓ Loaded {len(df):,} tweets")
        
        # Convert labels (0=negative, 4=positive)
        df['sentiment'] = df['sentiment'].map({0: 'negative', 4: 'positive'})
        
        # Remove any rows with missing sentiment
        df = df[df['sentiment'].notna()]
        
        # Sample balanced dataset
        n_per_class = sample_size // 2
        
        print(f"Sampling {n_per_class:,} negative and {n_per_class:,} positive tweets...")
        
        df_negative = df[df['sentiment'] == 'negative'].sample(
            n=min(n_per_class, len(df[df['sentiment'] == 'negative'])), 
            random_state=42
        )
        df_positive = df[df['sentiment'] == 'positive'].sample(
            n=min(n_per_class, len(df[df['sentiment'] == 'positive'])), 
            random_state=42
        )
        
        # Combine and shuffle
        df_sample = pd.concat([df_negative, df_positive], ignore_index=True)
        df_sample = df_sample.sample(frac=1, random_state=42).reset_index(drop=True)
        
        # Keep only needed columns
        df_sample = df_sample[['text', 'sentiment']]
        
        # Save
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        df_sample.to_csv(output_file, index=False)
        
        print(f"\n✓ Dataset prepared successfully!")
        print(f"  Total samples: {len(df_sample):,}")
        print(f"  Saved to: {output_file}")
        print("\n  Distribution:")
        print(df_sample['sentiment'].value_counts())
        
        return True
        
    except Exception as e:
        print(f"✗ Processing failed: {e}")
        return False

def train_model():
    """Train the sentiment model"""
    print("\n" + "="*60)
    print("Training Model")
    print("="*60)
    print("\nThis will take several minutes depending on dataset size...")
    print("Please wait...\n")
    
    try:
        from model.sentiment_model import SentimentModel
        
        model = SentimentModel()
        metrics = model.train()
        
        print("\n" + "="*60)
        print("✓ Training Complete!")
        print("="*60)
        print(f"\nFinal Accuracy: {metrics['accuracy']:.2%}")
        print(f"Precision: {metrics['precision']:.2%}")
        print(f"Recall: {metrics['recall']:.2%}")
        print(f"F1 Score: {metrics['f1_score']:.2%}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Training failed: {e}")
        return False

def cleanup_files(*files):
    """Remove temporary files"""
    print("\nCleaning up temporary files...")
    for file in files:
        try:
            if os.path.exists(file):
                os.remove(file)
                print(f"  ✓ Removed {file}")
        except Exception as e:
            print(f"  ⚠ Could not remove {file}: {e}")

def main():
    """Main automation workflow"""
    print("="*60)
    print("Sentiment Analysis - Automated Dataset Setup & Training")
    print("="*60)
    
    # Configuration
    DATASET_URL = "http://cs.stanford.edu/people/alecmgo/trainingandtestdata.zip"
    ZIP_FILE = "sentiment140.zip"
    CSV_FILE = "training.1600000.processed.noemoticon.csv"
    OUTPUT_FILE = "data/sample_tweets.csv"
    
    # Ask for sample size
    print("\nHow many samples do you want to use for training?")
    print("Recommendations:")
    print("  - 5,000-10,000: Quick training (2-3 min), good accuracy (93-94%)")
    print("  - 20,000-50,000: Moderate training (5-12 min), better accuracy (95-96%)")
    print("  - 100,000+: Longer training (15-30 min), best accuracy (96-97%)")
    
    while True:
        try:
            sample_size = input("\nEnter sample size (or press Enter for 20,000): ").strip()
            if not sample_size:
                sample_size = 20000
            else:
                sample_size = int(sample_size)
            
            if sample_size < 1000:
                print("⚠ Minimum recommended: 1,000 samples")
                continue
            if sample_size > 1600000:
                print("⚠ Maximum available: 1,600,000 samples")
                continue
            break
        except ValueError:
            print("⚠ Please enter a valid number")
    
    print(f"\n✓ Will prepare {sample_size:,} samples")
    
    # Estimate training time
    time_estimate = {
        5000: "2-3 minutes",
        10000: "3-5 minutes",
        20000: "5-8 minutes",
        50000: "10-15 minutes",
        100000: "15-25 minutes",
        500000: "1-2 hours"
    }
    
    closest_size = min(time_estimate.keys(), key=lambda x: abs(x - sample_size))
    print(f"Estimated training time: ~{time_estimate[closest_size]}")
    
    # Confirm
    confirm = input("\nProceed with download and training? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Cancelled.")
        return
    
    print("\n" + "="*60)
    print("Starting Automated Workflow")
    print("="*60)
    
    # Step 1: Check if CSV already exists
    if os.path.exists(CSV_FILE):
        print(f"\n✓ Found existing dataset file: {CSV_FILE}")
        print("Skipping download...")
    else:
        # Download
        if not download_file(DATASET_URL, ZIP_FILE):
            print("\n✗ Workflow failed at download step")
            print("\nManual alternative:")
            print(f"1. Download from: {DATASET_URL}")
            print(f"2. Extract and place '{CSV_FILE}' in current directory")
            print("3. Run this script again")
            return
        
        # Extract
        if not extract_zip(ZIP_FILE):
            print("\n✗ Workflow failed at extraction step")
            return
    
    # Step 2: Prepare dataset
    if not prepare_dataset(CSV_FILE, OUTPUT_FILE, sample_size):
        print("\n✗ Workflow failed at dataset preparation step")
        return
    
    # Step 3: Train model
    if not train_model():
        print("\n✗ Workflow failed at training step")
        return
    
    # Step 4: Cleanup
    cleanup_files(ZIP_FILE, CSV_FILE)
    
    # Success!
    print("\n" + "="*60)
    print("✓ ALL STEPS COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("\nYour model has been upgraded with new training data!")
    print("\nNext steps:")
    print("1. Restart your Flask app (if running):")
    print("   - Press Ctrl+C in the Flask window")
    print("   - Run: python app.py")
    print("\n2. Test the improved model at http://localhost:5000")
    print("\n3. Compare accuracy with previous version")
    print("="*60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
