#!/usr/bin/env python3
"""
Distribution Analysis for TikTok Demo Data
Analyzes and plots distributions of key metrics from the generated dataset.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
import sqlite3

def load_latest_data():
    """Load the latest batch of generated data."""
    db_file = Path(__file__).parent.parent / "tiktok_data.db"
    conn = sqlite3.connect(db_file)
    
    # Load all data from the latest generation session (last 20 days)
    query = """
        SELECT * FROM demo_videos 
        WHERE scraped_timestamp >= date('now', '-20 days')
        ORDER BY scraped_timestamp DESC
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    print(f"📊 Loaded {len(df)} videos from the latest generation session")
    return df

def analyze_distributions(df):
    """Analyze and plot distributions of key metrics."""
    
    # Set up the plotting style
    plt.style.use('default')
    sns.set_palette("husl")
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('TikTok Demo Data Distribution Analysis', fontsize=16, fontweight='bold')
    
    # 1. Clickbait Score Distribution
    ax1 = axes[0, 0]
    sns.histplot(data=df, x='clickbait_score', bins=30, ax=ax1, alpha=0.7)
    ax1.set_title('Clickbait Score Distribution')
    ax1.set_xlabel('Clickbait Score')
    ax1.set_ylabel('Frequency')
    ax1.axvline(df['clickbait_score'].mean(), color='red', linestyle='--', 
                label=f'Mean: {df["clickbait_score"].mean():.3f}')
    ax1.legend()
    
    # 2. View Count Distribution (log scale)
    ax2 = axes[0, 1]
    # Filter out extreme outliers for better visualization
    view_counts = df['view_count']
    view_counts_filtered = view_counts[view_counts < view_counts.quantile(0.99)]
    
    sns.histplot(data=view_counts_filtered, bins=30, ax=ax2, alpha=0.7)
    ax2.set_title('View Count Distribution (Filtered)')
    ax2.set_xlabel('View Count')
    ax2.set_ylabel('Frequency')
    ax2.axvline(view_counts_filtered.mean(), color='red', linestyle='--',
                label=f'Mean: {view_counts_filtered.mean():,.0f}')
    ax2.legend()
    
    # 3. Repetition Score Distribution
    ax3 = axes[1, 0]
    sns.histplot(data=df, x='repetition_score', bins=30, ax=ax3, alpha=0.7)
    ax3.set_title('Repetition Score Distribution')
    ax3.set_xlabel('Repetition Score')
    ax3.set_ylabel('Frequency')
    ax3.axvline(df['repetition_score'].mean(), color='red', linestyle='--',
                label=f'Mean: {df["repetition_score"].mean():.3f}')
    ax3.legend()
    
    # 4. Category Distribution
    ax4 = axes[1, 1]
    category_counts = df['category'].value_counts()
    colors = sns.color_palette("husl", len(category_counts))
    ax4.pie(category_counts.values, labels=category_counts.index, autopct='%1.1f%%', 
            colors=colors, startangle=90)
    ax4.set_title('Category Distribution')
    
    plt.tight_layout()
    plt.savefig('distribution_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return fig

def generate_summary_stats(df):
    """Generate comprehensive summary statistics."""
    
    print("\n" + "="*60)
    print("📊 COMPREHENSIVE SUMMARY STATISTICS")
    print("="*60)
    
    # Overall statistics
    print(f"\n📈 OVERALL METRICS:")
    print(f"   Total Videos: {len(df):,}")
    print(f"   Clickbait Rate: {df['is_clickbait'].mean()*100:.1f}%")
    print(f"   Viral Boost Rate: {df['is_artificially_boosted'].mean()*100:.1f}%")
    
    # Clickbait score statistics
    print(f"\n🎯 CLICKBAIT SCORE STATISTICS:")
    print(f"   Mean: {df['clickbait_score'].mean():.3f}")
    print(f"   Median: {df['clickbait_score'].median():.3f}")
    print(f"   Std Dev: {df['clickbait_score'].std():.3f}")
    print(f"   Min: {df['clickbait_score'].min():.3f}")
    print(f"   Max: {df['clickbait_score'].max():.3f}")
    
    # View count statistics
    print(f"\n👁️ VIEW COUNT STATISTICS:")
    print(f"   Mean: {df['view_count'].mean():,.0f}")
    print(f"   Median: {df['view_count'].median():,.0f}")
    print(f"   Std Dev: {df['view_count'].std():,.0f}")
    print(f"   Min: {df['view_count'].min():,}")
    print(f"   Max: {df['view_count'].max():,}")
    
    # Repetition score statistics
    print(f"\n🔄 REPETITION SCORE STATISTICS:")
    print(f"   Mean: {df['repetition_score'].mean():.3f}")
    print(f"   Median: {df['repetition_score'].median():.3f}")
    print(f"   Std Dev: {df['repetition_score'].std():.3f}")
    print(f"   Min: {df['repetition_score'].min():.3f}")
    print(f"   Max: {df['repetition_score'].max():.3f}")
    
    # Category distribution
    print(f"\n🏷️ CATEGORY DISTRIBUTION:")
    category_stats = df['category'].value_counts()
    for category, count in category_stats.items():
        percentage = (count / len(df)) * 100
        print(f"   {category}: {count:,} videos ({percentage:.1f}%)")
    
    # Clickbait by category
    print(f"\n🎯 CLICKBAIT BY CATEGORY:")
    for category in df['category'].unique():
        cat_data = df[df['category'] == category]
        clickbait_rate = cat_data['is_clickbait'].mean() * 100
        print(f"   {category}: {clickbait_rate:.1f}% clickbait rate")
    
    # Viral boost by category
    print(f"\n🚀 VIRAL BOOST BY CATEGORY:")
    for category in df['category'].unique():
        cat_data = df[df['category'] == category]
        viral_rate = cat_data['is_artificially_boosted'].mean() * 100
        print(f"   {category}: {viral_rate:.1f}% viral boost rate")

def main():
    """Main analysis function."""
    print("🔍 TikTok Demo Data Distribution Analysis")
    print("="*50)
    
    # Load the data
    df = load_latest_data()
    
    if df.empty:
        print("❌ No data found!")
        return
    
    # Generate summary statistics
    generate_summary_stats(df)
    
    # Create distribution plots
    print(f"\n📊 Creating distribution plots...")
    fig = analyze_distributions(df)
    
    print(f"\n✅ Analysis complete!")
    print(f"📈 Summary statistics printed above")
    print(f"📊 Distribution plot saved as 'distribution_analysis.png'")

if __name__ == "__main__":
    main() 