"""
Visualization module for sentiment analysis results.
Creates charts and word clouds using Matplotlib.
"""

import io
import base64
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
from wordcloud import WordCloud
from collections import Counter

# Set style for better-looking plots
plt.style.use('seaborn-v0_8-darkgrid')


class SentimentVisualizer:
    """Creates visualizations for sentiment analysis results."""
    
    def __init__(self):
        self.colors = {
            'positive': '#10b981',  # Green
            'neutral': '#6b7280',   # Gray
            'negative': '#ef4444'   # Red
        }
    
    def plot_to_base64(self, fig):
        """
        Convert matplotlib figure to base64 string for web display.
        
        Args:
            fig: Matplotlib figure object
            
        Returns:
            str: Base64 encoded image
        """
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', dpi=100, facecolor='white')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        buf.close()
        plt.close(fig)
        return img_base64
    
    def create_sentiment_pie_chart(self, results):
        """
        Create a pie chart showing sentiment distribution.
        
        Args:
            results (list): List of prediction results
            
        Returns:
            str: Base64 encoded image
        """
        # Count sentiments
        sentiment_counts = Counter([r['sentiment'] for r in results if r['sentiment'] != 'error'])
        
        if not sentiment_counts:
            return None
        
        labels = list(sentiment_counts.keys())
        sizes = list(sentiment_counts.values())
        colors = [self.colors.get(label, '#999999') for label in labels]
        
        fig, ax = plt.subplots(figsize=(8, 6))
        wedges, texts, autotexts = ax.pie(
            sizes,
            labels=labels,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 12, 'weight': 'bold'}
        )
        
        # Enhance text
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(11)
        
        ax.set_title('Sentiment Distribution', fontsize=16, weight='bold', pad=20)
        
        return self.plot_to_base64(fig)
    
    def create_sentiment_bar_chart(self, results):
        """
        Create a bar chart showing sentiment counts.
        
        Args:
            results (list): List of prediction results
            
        Returns:
            str: Base64 encoded image
        """
        sentiment_counts = Counter([r['sentiment'] for r in results if r['sentiment'] != 'error'])
        
        if not sentiment_counts:
            return None
        
        sentiments = ['positive', 'neutral', 'negative']
        counts = [sentiment_counts.get(s, 0) for s in sentiments]
        colors = [self.colors[s] for s in sentiments]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.bar(sentiments, counts, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=12, weight='bold')
        
        ax.set_xlabel('Sentiment', fontsize=14, weight='bold')
        ax.set_ylabel('Count', fontsize=14, weight='bold')
        ax.set_title('Sentiment Analysis Results', fontsize=16, weight='bold', pad=20)
        ax.grid(axis='y', alpha=0.3)
        
        return self.plot_to_base64(fig)
    
    def create_confidence_distribution(self, results):
        """
        Create a histogram showing confidence score distribution.
        
        Args:
            results (list): List of prediction results
            
        Returns:
            str: Base64 encoded image
        """
        confidences = [r['confidence'] for r in results if r['sentiment'] != 'error']
        
        if not confidences:
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.hist(confidences, bins=20, color='#3b82f6', alpha=0.7, edgecolor='black')
        
        ax.set_xlabel('Confidence Score', fontsize=14, weight='bold')
        ax.set_ylabel('Frequency', fontsize=14, weight='bold')
        ax.set_title('Confidence Score Distribution', fontsize=16, weight='bold', pad=20)
        ax.grid(axis='y', alpha=0.3)
        
        # Add mean line
        mean_conf = np.mean(confidences)
        ax.axvline(mean_conf, color='red', linestyle='--', linewidth=2, 
                   label=f'Mean: {mean_conf:.2f}')
        ax.legend()
        
        return self.plot_to_base64(fig)
    
    def create_word_cloud(self, results, sentiment_filter=None):
        """
        Create a word cloud from texts.
        
        Args:
            results (list): List of prediction results
            sentiment_filter (str): Filter by sentiment ('positive', 'negative', 'neutral')
            
        Returns:
            str: Base64 encoded image
        """
        # Filter results by sentiment if specified
        if sentiment_filter:
            filtered_results = [r for r in results if r['sentiment'] == sentiment_filter]
        else:
            filtered_results = results
        
        # Combine all texts
        text = ' '.join([r.get('text', '') for r in filtered_results if r['sentiment'] != 'error'])
        
        if not text.strip():
            return None
        
        # Create word cloud
        wordcloud = WordCloud(
            width=800,
            height=400,
            background_color='white',
            colormap='viridis' if not sentiment_filter else (
                'Greens' if sentiment_filter == 'positive' else
                'Reds' if sentiment_filter == 'negative' else 'Greys'
            ),
            max_words=100,
            relative_scaling=0.5,
            min_font_size=10
        ).generate(text)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        
        title = f'Word Cloud - {sentiment_filter.title()}' if sentiment_filter else 'Word Cloud - All Sentiments'
        ax.set_title(title, fontsize=16, weight='bold', pad=20)
        
        return self.plot_to_base64(fig)
    
    def create_sentiment_timeline(self, results):
        """
        Create a timeline showing sentiment progression (for batch results).
        
        Args:
            results (list): List of prediction results
            
        Returns:
            str: Base64 encoded image
        """
        if len(results) < 2:
            return None
        
        # Map sentiments to numeric values
        sentiment_values = {
            'positive': 1,
            'neutral': 0,
            'negative': -1
        }
        
        indices = list(range(len(results)))
        values = [sentiment_values.get(r['sentiment'], 0) for r in results]
        colors_list = [self.colors.get(r['sentiment'], '#999999') for r in results]
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.scatter(indices, values, c=colors_list, s=100, alpha=0.6, edgecolors='black')
        ax.plot(indices, values, color='gray', alpha=0.3, linewidth=1)
        
        ax.set_xlabel('Text Index', fontsize=14, weight='bold')
        ax.set_ylabel('Sentiment', fontsize=14, weight='bold')
        ax.set_title('Sentiment Timeline', fontsize=16, weight='bold', pad=20)
        ax.set_yticks([-1, 0, 1])
        ax.set_yticklabels(['Negative', 'Neutral', 'Positive'])
        ax.grid(True, alpha=0.3)
        
        return self.plot_to_base64(fig)


def create_all_visualizations(results):
    """
    Create all available visualizations for a set of results.
    
    Args:
        results (list): List of prediction results
        
    Returns:
        dict: Dictionary of visualization names to base64 images
    """
    visualizer = SentimentVisualizer()
    
    visualizations = {}
    
    # Pie chart
    pie_chart = visualizer.create_sentiment_pie_chart(results)
    if pie_chart:
        visualizations['pie_chart'] = pie_chart
    
    # Bar chart
    bar_chart = visualizer.create_sentiment_bar_chart(results)
    if bar_chart:
        visualizations['bar_chart'] = bar_chart
    
    # Confidence distribution
    conf_dist = visualizer.create_confidence_distribution(results)
    if conf_dist:
        visualizations['confidence_distribution'] = conf_dist
    
    # Word clouds
    word_cloud_all = visualizer.create_word_cloud(results)
    if word_cloud_all:
        visualizations['word_cloud_all'] = word_cloud_all
    
    word_cloud_pos = visualizer.create_word_cloud(results, 'positive')
    if word_cloud_pos:
        visualizations['word_cloud_positive'] = word_cloud_pos
    
    word_cloud_neg = visualizer.create_word_cloud(results, 'negative')
    if word_cloud_neg:
        visualizations['word_cloud_negative'] = word_cloud_neg
    
    # Timeline
    timeline = visualizer.create_sentiment_timeline(results)
    if timeline:
        visualizations['timeline'] = timeline
    
    return visualizations


if __name__ == "__main__":
    # Test visualizations
    sample_results = [
        {'text': 'Great product!', 'sentiment': 'positive', 'confidence': 0.95},
        {'text': 'Terrible service', 'sentiment': 'negative', 'confidence': 0.88},
        {'text': 'It is okay', 'sentiment': 'neutral', 'confidence': 0.72},
        {'text': 'Love it!', 'sentiment': 'positive', 'confidence': 0.91},
        {'text': 'Not bad', 'sentiment': 'neutral', 'confidence': 0.65},
    ]
    
    viz = create_all_visualizations(sample_results)
    print(f"Created {len(viz)} visualizations")
