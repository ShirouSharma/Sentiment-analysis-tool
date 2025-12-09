# Data Setup Guide

This project requires large training datasets that are **not included** in the Git repository due to GitHub's file size limits.

## Required Data Files

The following files need to be downloaded separately:

### 1. Sentiment140 Dataset
- **File**: `training.1600000.processed.noemoticon.csv` (227 MB)
- **Source**: [Sentiment140](http://help.sentiment140.com/for-students)
- **Download Method**: Run the automated script:
  ```bash
  python download_sentiment140.py
  ```

### 2. Test Data (Optional)
- **File**: `testdata.manual.2009.06.14.csv`
- **Source**: Included with Sentiment140 dataset
- **Note**: Downloaded automatically with the script above

## Quick Setup

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Download NLTK data:
   ```bash
   python download_nltk.py
   ```
4. Download training data:
   ```bash
   python download_sentiment140.py
   ```
5. Train or upgrade the model:
   ```bash
   python auto_upgrade_model.py
   ```

## File Structure After Setup

```
sentiment-analysis-tool/
├── data/
│   ├── trained_model.pkl          # Generated after training
│   └── sample_tweets.csv           # Included in repo
├── training.1600000.processed.noemoticon.csv  # Downloaded
├── testdata.manual.2009.06.14.csv             # Downloaded
└── sentiment140.zip                           # Downloaded (temp)
```

## Note for Contributors

**Do not commit large data files!** The `.gitignore` file is configured to exclude:
- All `.csv` files (training data)
- `.pkl` files (trained models)
- `.zip` files (compressed datasets)

These files should be downloaded locally using the provided scripts.
