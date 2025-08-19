#!/usr/bin/env python3
"""
Clickbait Analysis for TikTok Algorithm Auditor
Focuses specifically on clickbait patterns and trends over time.
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np

def load_clickbait_data():
    """Load clickbait data from database."""
    db_path = Path("tiktok_data.db")
    conn = sqlite3.connect(db_path)
    
    df = pd.read_sql_query("""
        SELECT 
            scraped_timestamp,
            title,
            category,
            is_clickbait,
            clickbait_score,
            view_count,
            like_count,
            username
        FROM demo_videos 
        WHERE is_demo_data = 1 
        ORDER BY scraped_timestamp
    """, conn)
    
    conn.close()
    
    # Convert timestamp
    df['scraped_timestamp'] = pd.to_datetime(df['scraped_timestamp'])
    df['date'] = df['scraped_timestamp'].dt.date
    
    return df

def analyze_clickbait_trends(df):
    """Analyze clickbait trends over time."""
    print("🔍 CLICKBAIT ANALYSIS REPORT")
    print("=" * 50)
    
    # Overall statistics
    total_videos = len(df)
    clickbait_videos = df[df['is_clickbait'] == True]
    clickbait_rate = len(clickbait_videos) / total_videos * 100
    
    print(f"\n📊 OVERALL STATISTICS:")
    print(f"   Total Videos: {total_videos}")
    print(f"   Clickbait Videos: {len(clickbait_videos)}")
    print(f"   Clickbait Rate: {clickbait_rate:.1f}%")
    print(f"   Average Clickbait Score: {df['clickbait_score'].mean():.3f}")
    
    # Daily trends
    daily_stats = df.groupby('date').agg({
        'is_clickbait': ['count', 'sum', 'mean'],
        'clickbait_score': 'mean'
    }).round(3)
    
    daily_stats.columns = ['total_videos', 'clickbait_count', 'clickbait_rate', 'avg_score']
    daily_stats['clickbait_rate_pct'] = daily_stats['clickbait_rate'] * 100
    
    print(f"\n📅 DAILY CLICKBAIT TRENDS:")
    for date, row in daily_stats.iterrows():
        print(f"   {date}: {row['clickbait_count']}/{row['total_videos']} videos ({row['clickbait_rate_pct']:.1f}%) - Avg Score: {row['avg_score']:.3f}")
    
    # Category analysis
    category_stats = df.groupby('category').agg({
        'is_clickbait': ['count', 'sum', 'mean'],
        'clickbait_score': 'mean'
    }).round(3)
    
    category_stats.columns = ['total_videos', 'clickbait_count', 'clickbait_rate', 'avg_score']
    category_stats['clickbait_rate_pct'] = category_stats['clickbait_rate'] * 100
    
    print(f"\n🏷️ CLICKBAIT BY CATEGORY:")
    for category, row in category_stats.iterrows():
        print(f"   {category}: {row['clickbait_count']}/{row['total_videos']} videos ({row['clickbait_rate_pct']:.1f}%) - Avg Score: {row['avg_score']:.3f}")
    
    return daily_stats, category_stats

def plot_clickbait_trends(daily_stats, category_stats):
    """Create visualizations for clickbait trends."""
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Clickbait Analysis - TikTok Algorithm Auditor', fontsize=16, fontweight='bold')
    
    # 1. Daily clickbait rate trend
    ax1 = axes[0, 0]
    ax1.plot(daily_stats.index, daily_stats['clickbait_rate_pct'], marker='o', linewidth=2, markersize=6)
    ax1.axhline(y=30, color='red', linestyle='--', alpha=0.7, label='Target Rate (30%)')
    ax1.set_title('Daily Clickbait Rate Trend')
    ax1.set_ylabel('Clickbait Rate (%)')
    ax1.set_xlabel('Date')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Category clickbait rates
    ax2 = axes[0, 1]
    categories = category_stats.index
    rates = category_stats['clickbait_rate_pct']
    colors = plt.cm.Set3(np.linspace(0, 1, len(categories)))
    
    bars = ax2.bar(categories, rates, color=colors)
    ax2.axhline(y=30, color='red', linestyle='--', alpha=0.7, label='Target Rate (30%)')
    ax2.set_title('Clickbait Rate by Category')
    ax2.set_ylabel('Clickbait Rate (%)')
    ax2.set_xlabel('Category')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # Add value labels on bars
    for bar, rate in zip(bars, rates):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                f'{rate:.1f}%', ha='center', va='bottom', fontweight='bold')
    
    # 3. Daily clickbait score trend
    ax3 = axes[1, 0]
    ax3.plot(daily_stats.index, daily_stats['avg_score'], marker='s', linewidth=2, markersize=6, color='orange')
    ax3.set_title('Daily Average Clickbait Score')
    ax3.set_ylabel('Average Clickbait Score')
    ax3.set_xlabel('Date')
    ax3.grid(True, alpha=0.3)
    
    # 4. Category average scores
    ax4 = axes[1, 1]
    scores = category_stats['avg_score']
    bars = ax4.bar(categories, scores, color=colors)
    ax4.set_title('Average Clickbait Score by Category')
    ax4.set_ylabel('Average Clickbait Score')
    ax4.set_xlabel('Category')
    ax4.grid(True, alpha=0.3)
    
    # Add value labels on bars
    for bar, score in zip(bars, scores):
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{score:.3f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('clickbait_analysis.png', dpi=300, bbox_inches='tight')
    print(f"\n📊 Clickbait analysis plots saved to: clickbait_analysis.png")
    
    return fig

def main():
    """Main function to run clickbait analysis."""
    print("🎯 TikTok Algorithm Auditor - Clickbait Analysis")
    print("=" * 60)
    
    # Load data
    df = load_clickbait_data()
    print(f"✅ Loaded {len(df)} videos from database")
    
    # Analyze trends
    daily_stats, category_stats = analyze_clickbait_trends(df)
    
    # Create visualizations
    fig = plot_clickbait_trends(daily_stats, category_stats)
    
    # Summary
    overall_rate = df['is_clickbait'].mean() * 100
    print(f"\n🎯 SUMMARY:")
    print(f"   Overall Clickbait Rate: {overall_rate:.1f}%")
    print(f"   Target Rate: 30.0%")
    print(f"   Difference: {overall_rate - 30:.1f} percentage points")
    
    if abs(overall_rate - 30) <= 5:
        print(f"   ✅ Clickbait rate is close to target (within 5%)")
    else:
        print(f"   ⚠️ Clickbait rate needs adjustment")
    
    plt.show()

if __name__ == "__main__":
    main() 