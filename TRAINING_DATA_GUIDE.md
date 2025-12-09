# Guide: Adding More Training Data to Improve Model Accuracy

This guide explains how to expand your training dataset and retrain the sentiment analysis model for better accuracy.

## Current Status

- **Current Dataset**: 500 labeled tweets
- **Current Accuracy**: 91.89%
- **Recommended Dataset Size**: 5,000 - 50,000+ samples for production

## Option 1: Add Data to Existing CSV (Simplest)

### Step 1: Open the Dataset File

Open `data/sample_tweets.csv` in Excel, Google Sheets, or any text editor.

### Step 2: Add New Rows

The CSV format is simple:
```csv
text,sentiment
Your new text here,positive
Another text example,negative
A neutral example,neutral
```

**Important Rules:**
- Column 1: `text` - The actual text/tweet
- Column 2: `sentiment` - Must be exactly: `positive`, `negative`, or `neutral`
- Keep the header row (`text,sentiment`)
- Use commas as separators
- If text contains commas, wrap it in quotes: `"Text with, commas",positive`

### Step 3: Retrain the Model

```bash
cd C:\Users\shiva\.gemini\antigravity\scratch\sentiment-analysis-tool
python -c "from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()"
```

The model will automatically:
- Load the updated CSV
- Retrain with new data
- Save the improved model
- Show new accuracy metrics

---

## Option 2: Use Public Datasets (Recommended for Scale)

### Popular Sentiment Analysis Datasets

#### 1. **Twitter Sentiment140** (1.6 million tweets)
- **Source**: http://help.sentiment140.com/for-students
- **Format**: CSV with sentiment labels
- **Size**: ~80 MB
- **Labels**: Positive (4), Negative (0), Neutral (2)

**How to Use:**
```python
import pandas as pd

# Download and load Sentiment140
df = pd.read_csv('sentiment140.csv', encoding='latin-1', 
                 names=['sentiment', 'id', 'date', 'query', 'user', 'text'])

# Convert sentiment labels (0=negative, 2=neutral, 4=positive)
df['sentiment'] = df['sentiment'].map({0: 'negative', 2: 'neutral', 4: 'positive'})

# Keep only text and sentiment columns
df = df[['text', 'sentiment']]

# Save in your format
df.to_csv('data/sample_tweets.csv', index=False)
```

#### 2. **IMDB Movie Reviews** (50,000 reviews)
- **Source**: https://ai.stanford.edu/~amaas/data/sentiment/
- **Format**: Text files with positive/negative labels
- **Great for**: Product reviews, longer texts

#### 3. **Amazon Product Reviews**
- **Source**: https://nijianmo.github.io/amazon/index.html
- **Size**: Millions of reviews
- **Labels**: Star ratings (convert to sentiment)

#### 4. **Yelp Reviews**
- **Source**: https://www.yelp.com/dataset
- **Size**: Millions of restaurant reviews
- **Labels**: Star ratings

---

## Option 3: Create a Data Collection Script

I can create a script to help you collect and label your own data:

```python
# data_collector.py
import pandas as pd
import os

def add_labeled_data():
    """Interactive script to add labeled data"""
    
    csv_path = 'data/sample_tweets.csv'
    
    # Load existing data
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        print(f"Current dataset size: {len(df)} samples")
    else:
        df = pd.DataFrame(columns=['text', 'sentiment'])
    
    print("\n=== Add New Training Data ===")
    print("Enter 'quit' to stop\n")
    
    new_data = []
    
    while True:
        text = input("Enter text: ").strip()
        if text.lower() == 'quit':
            break
        
        if not text:
            continue
        
        sentiment = input("Sentiment (positive/negative/neutral): ").strip().lower()
        
        if sentiment not in ['positive', 'negative', 'neutral']:
            print("Invalid sentiment! Use: positive, negative, or neutral")
            continue
        
        new_data.append({'text': text, 'sentiment': sentiment})
        print(f"✓ Added! Total new: {len(new_data)}\n")
    
    if new_data:
        new_df = pd.DataFrame(new_data)
        df = pd.concat([df, new_df], ignore_index=True)
        df.to_csv(csv_path, index=False)
        print(f"\n✓ Saved! New dataset size: {len(df)} samples")
    else:
        print("No new data added.")

if __name__ == "__main__":
    add_labeled_data()
```

---

## Option 4: Use Data Augmentation

Expand your dataset by creating variations of existing texts:

```python
# data_augmentation.py
import pandas as pd
import random

def augment_data(input_csv, output_csv, multiplier=2):
    """
    Augment dataset by creating variations
    """
    df = pd.read_csv(input_csv)
    
    augmented = []
    
    for _, row in df.iterrows():
        text = row['text']
        sentiment = row['sentiment']
        
        # Original
        augmented.append({'text': text, 'sentiment': sentiment})
        
        # Variations (simple examples)
        # 1. Add emphasis
        if random.random() > 0.5:
            augmented.append({
                'text': text + '!',
                'sentiment': sentiment
            })
        
        # 2. Change case
        if random.random() > 0.5:
            augmented.append({
                'text': text.upper(),
                'sentiment': sentiment
            })
    
    aug_df = pd.DataFrame(augmented)
    aug_df.to_csv(output_csv, index=False)
    print(f"Augmented dataset: {len(df)} → {len(aug_df)} samples")

if __name__ == "__main__":
    augment_data('data/sample_tweets.csv', 'data/augmented_tweets.csv')
```

---

## Option 5: Combine Multiple Datasets

```python
# combine_datasets.py
import pandas as pd

# Load multiple datasets
df1 = pd.read_csv('data/sample_tweets.csv')
df2 = pd.read_csv('data/new_data.csv')
df3 = pd.read_csv('data/sentiment140_subset.csv')

# Combine
combined = pd.concat([df1, df2, df3], ignore_index=True)

# Remove duplicates
combined = combined.drop_duplicates(subset=['text'])

# Shuffle
combined = combined.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
combined.to_csv('data/sample_tweets.csv', index=False)
print(f"Combined dataset size: {len(combined)} samples")
```

---

## Best Practices for Training Data

### 1. **Balance Your Dataset**

Check class distribution:
```python
import pandas as pd

df = pd.read_csv('data/sample_tweets.csv')
print(df['sentiment'].value_counts())
```

Aim for roughly equal distribution:
- Positive: ~33%
- Negative: ~33%
- Neutral: ~33%

### 2. **Quality Over Quantity**

- ✅ Clear, unambiguous labels
- ✅ Diverse text sources
- ✅ Representative of real-world data
- ❌ Don't add mislabeled data
- ❌ Avoid duplicate texts

### 3. **Recommended Dataset Sizes**

| Use Case | Recommended Size | Expected Accuracy |
|----------|------------------|-------------------|
| Demo/Testing | 500-1,000 | 85-90% |
| Small Project | 1,000-5,000 | 90-93% |
| Production | 10,000-50,000 | 93-96% |
| Enterprise | 50,000+ | 96-98% |

---

## Quick Start: Download Sentiment140

Here's a ready-to-use script to download and prepare Sentiment140 dataset:

```python
# download_sentiment140.py
import pandas as pd
import urllib.request
import zipfile
import os

print("Downloading Sentiment140 dataset...")

# Download (warning: ~80MB)
url = "http://cs.stanford.edu/people/alecmgo/trainingandtestdata.zip"
urllib.request.urlretrieve(url, "sentiment140.zip")

print("Extracting...")
with zipfile.ZipFile("sentiment140.zip", 'r') as zip_ref:
    zip_ref.extractall(".")

print("Processing...")
# Load the dataset
df = pd.read_csv('training.1600000.processed.noemoticon.csv', 
                 encoding='latin-1',
                 names=['sentiment', 'id', 'date', 'query', 'user', 'text'])

# Convert labels
df['sentiment'] = df['sentiment'].map({0: 'negative', 4: 'positive'})

# Sample a subset (e.g., 10,000 samples)
df_sample = df.sample(n=10000, random_state=42)

# Keep only needed columns
df_sample = df_sample[['text', 'sentiment']]

# Save
df_sample.to_csv('data/sample_tweets.csv', index=False)

print(f"✓ Dataset ready! {len(df_sample)} samples saved to data/sample_tweets.csv")

# Cleanup
os.remove("sentiment140.zip")
os.remove("training.1600000.processed.noemoticon.csv")
```

---

## After Adding Data: Retrain and Compare

### 1. Train New Model

```bash
python -c "from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()"
```

### 2. Compare Performance

The training script will show:
- New accuracy score
- Precision, recall, F1 scores
- Per-class performance

### 3. Test with Real Examples

```python
from model.sentiment_model import SentimentModel

model = SentimentModel()
model.load_model()

tests = [
    "This is the best product ever!",
    "Terrible experience, very disappointed",
    "It's okay, nothing special"
]

for text in tests:
    result = model.predict(text)
    print(f"{text}\n→ {result['sentiment']} ({result['confidence']:.2%})\n")
```

---

## Expected Improvements

With more data, you should see:

| Dataset Size | Expected Accuracy | Training Time |
|--------------|-------------------|---------------|
| 500 | 90-92% | <1 minute |
| 5,000 | 92-94% | 1-2 minutes |
| 10,000 | 93-95% | 2-5 minutes |
| 50,000 | 95-97% | 5-15 minutes |

---

## Summary

**Easiest Method**: Add rows to `data/sample_tweets.csv` manually

**Best for Scale**: Download Sentiment140 dataset (10,000+ samples)

**For Custom Domain**: Collect your own labeled data

**After Adding Data**: Just run the training command again!

The model will automatically use all data in the CSV file and show you the new performance metrics.
