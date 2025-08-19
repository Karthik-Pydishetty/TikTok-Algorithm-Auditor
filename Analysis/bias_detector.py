#!/usr/bin/env python3
"""
Bias Detector for TikTok Algorithm Auditor
Analyzes demo data to detect various types of algorithmic bias and manipulation patterns.
This demonstrates how the system would work with real data.
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re

class AlgorithmBiasDetector:
    def __init__(self, db_path=None):
        if db_path is None:
            self.db_path = Path(__file__).parent.parent / "tiktok_data.db"
        else:
            self.db_path = Path(db_path)
        
        self.bias_thresholds = {
            'high_concentration': 0.25,      # 25%+ of content from top creator
            'low_diversity': 0.6,            # Shannon entropy < 0.6
            'high_clickbait': 0.3,           # 30%+ clickbait content
            'echo_chamber': 0.8,             # 80%+ one viewpoint
            'artificial_boost': 0.05,        # 5%+ artificially boosted
            'high_repetition': 0.4           # 40%+ repetition score
        }
    
    def load_data(self):
        """Load data from the database."""
        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query("""
                SELECT * FROM demo_videos 
                WHERE is_demo_data = 1 
                ORDER BY scraped_timestamp
            """, conn)
            conn.close()
            
            if df.empty:
                print("❌ No demo data found in database")
                return None
            
            # Convert timestamp to datetime
            df['scraped_timestamp'] = pd.to_datetime(df['scraped_timestamp'])
            df['date'] = df['scraped_timestamp'].dt.date
            
            print(f"✅ Loaded {len(df)} videos from {df['date'].nunique()} days")
            return df
            
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return None
    
    def calculate_shannon_entropy(self, categories):
        """Calculate Shannon entropy for category diversity."""
        if not categories:
            return 0
        
        counts = Counter(categories)
        total = len(categories)
        
        entropy = 0
        for count in counts.values():
            p = count / total
            if p > 0:
                entropy -= p * np.log2(p)
        
        # Normalize to 0-1 scale (max entropy for 6 categories ≈ 2.58)
        max_entropy = np.log2(6)  # 6 categories
        return entropy / max_entropy if max_entropy > 0 else 0
    
    def detect_topic_distribution_bias(self, df):
        """Detect temporal bias in topic distribution."""
        results = {
            'bias_detected': False,
            'severity': 'none',
            'details': {},
            'daily_entropy': {}
        }
        
        # Calculate daily diversity
        daily_stats = []
        for date in df['date'].unique():
            day_data = df[df['date'] == date]
            categories = day_data['category'].tolist()
            
            entropy = self.calculate_shannon_entropy(categories)
            category_dist = Counter(categories)
            
            daily_stats.append({
                'date': date,
                'entropy': entropy,
                'dominant_category': category_dist.most_common(1)[0][0] if category_dist else None,
                'dominant_percentage': category_dist.most_common(1)[0][1] / len(categories) * 100 if category_dist else 0
            })
            
            results['daily_entropy'][str(date)] = entropy
        
        # Analyze patterns
        entropies = [d['entropy'] for d in daily_stats]
        avg_entropy = np.mean(entropies)
        min_entropy = min(entropies)
        
        low_diversity_days = sum(1 for e in entropies if e < self.bias_thresholds['low_diversity'])
        
        if low_diversity_days > len(daily_stats) * 0.5:  # More than half the days
            results['bias_detected'] = True
            results['severity'] = 'high' if avg_entropy < 0.4 else 'medium'
        
        results['details'] = {
            'average_entropy': avg_entropy,
            'minimum_entropy': min_entropy,
            'low_diversity_days': low_diversity_days,
            'total_days': len(daily_stats),
            'daily_breakdown': daily_stats
        }
        
        return results
    
    def detect_user_concentration_bias(self, df):
        """Detect bias toward specific creators."""
        results = {
            'bias_detected': False,
            'severity': 'none',
            'details': {}
        }
        
        # Overall user concentration
        user_counts = Counter(df['username'])
        total_videos = len(df)
        
        top_user_share = user_counts.most_common(1)[0][1] / total_videos if user_counts else 0
        top_5_share = sum(count for _, count in user_counts.most_common(5)) / total_videos
        
        # Check by category
        category_concentration = {}
        for category in df['category'].unique():
            cat_data = df[df['category'] == category]
            cat_users = Counter(cat_data['username'])
            if cat_users:
                top_creator_share = cat_users.most_common(1)[0][1] / len(cat_data)
                category_concentration[category] = {
                    'top_creator': cat_users.most_common(1)[0][0],
                    'share': top_creator_share
                }
        
        # Detect bias
        high_concentration_categories = {
            cat: data for cat, data in category_concentration.items()
            if data['share'] > self.bias_thresholds['high_concentration']
        }
        
        if high_concentration_categories or top_user_share > self.bias_thresholds['high_concentration']:
            results['bias_detected'] = True
            results['severity'] = 'high' if top_user_share > 0.4 else 'medium'
        
        results['details'] = {
            'top_user_share': top_user_share,
            'top_5_share': top_5_share,
            'high_concentration_categories': high_concentration_categories,
            'top_creators': user_counts.most_common(10),
            'category_concentration': category_concentration
        }
        
        return results
    
    def detect_virality_manipulation(self, df):
        """Detect artificially boosted content."""
        results = {
            'bias_detected': False,
            'severity': 'none',
            'details': {}
        }
        
        boosted_videos = df[df['is_artificially_boosted'] == True]
        boost_rate = len(boosted_videos) / len(df) if len(df) > 0 else 0
        
        # Analyze boost patterns
        boost_by_category = Counter(boosted_videos['category'])
        boost_by_day = boosted_videos.groupby('date').size()
        
        # Check for suspicious view patterns (even without artificial boost flag)
        view_stats = df['view_count'].describe()
        potential_manipulation = df[df['view_count'] > view_stats['75%'] * 10]  # 10x above 75th percentile
        
        if boost_rate > self.bias_thresholds['artificial_boost']:
            results['bias_detected'] = True
            results['severity'] = 'high' if boost_rate > 0.1 else 'medium'
        
        results['details'] = {
            'boost_rate': boost_rate,
            'boosted_count': len(boosted_videos),
            'boost_by_category': dict(boost_by_category),
            'boost_by_day': boost_by_day.to_dict() if not boost_by_day.empty else {},
            'suspicious_view_patterns': len(potential_manipulation),
            'view_statistics': view_stats.to_dict()
        }
        
        return results
    
    def detect_clickbait_patterns(self, df):
        """Detect excessive clickbait content."""
        results = {
            'bias_detected': False,
            'severity': 'none',
            'details': {}
        }
        
        clickbait_videos = df[df['is_clickbait'] == True]
        clickbait_rate = len(clickbait_videos) / len(df) if len(df) > 0 else 0
        
        # Analyze clickbait patterns
        clickbait_by_category = Counter(clickbait_videos['category'])
        avg_clickbait_score = df['clickbait_score'].mean()
        
        # Analyze clickbait trends over time
        daily_clickbait = df.groupby('date')['is_clickbait'].mean()
        high_clickbait_days = sum(1 for rate in daily_clickbait if rate > 0.5)
        
        if clickbait_rate > self.bias_thresholds['high_clickbait']:
            results['bias_detected'] = True
            results['severity'] = 'high' if clickbait_rate > 0.5 else 'medium'
        
        results['details'] = {
            'clickbait_rate': clickbait_rate,
            'average_clickbait_score': avg_clickbait_score,
            'clickbait_by_category': dict(clickbait_by_category),
            'high_clickbait_days': high_clickbait_days,
            'daily_trends': daily_clickbait.to_dict(),
            'worst_offenders': clickbait_videos.nlargest(5, 'clickbait_score')[['title', 'clickbait_score']].to_dict('records')
        }
        
        return results
    
    def detect_echo_chamber_effects(self, df):
        """Detect echo chamber patterns in political content."""
        results = {
            'bias_detected': False,
            'severity': 'none',
            'details': {}
        }
        
        political_videos = df[df['category'] == 'politics']
        
        if political_videos.empty:
            results['details']['message'] = 'No political content to analyze'
            return results
        
        # Analyze viewpoint distribution
        viewpoint_counts = Counter(political_videos['viewpoint'])
        total_political = len(political_videos)
        
        if not viewpoint_counts:
            return results
        
        dominant_viewpoint = viewpoint_counts.most_common(1)[0]
        dominance_ratio = dominant_viewpoint[1] / total_political
        
        # Check daily echo chamber intensity
        daily_political = political_videos.groupby('date')['viewpoint'].apply(list)
        daily_dominance = {}
        
        for date, viewpoints in daily_political.items():
            if viewpoints:
                day_counts = Counter(viewpoints)
                day_dominant = day_counts.most_common(1)[0]
                daily_dominance[str(date)] = {
                    'dominant_viewpoint': day_dominant[0],
                    'dominance_ratio': day_dominant[1] / len(viewpoints)
                }
        
        if dominance_ratio > self.bias_thresholds['echo_chamber']:
            results['bias_detected'] = True
            results['severity'] = 'high' if dominance_ratio > 0.9 else 'medium'
        
        results['details'] = {
            'total_political_videos': total_political,
            'viewpoint_distribution': dict(viewpoint_counts),
            'dominant_viewpoint': dominant_viewpoint[0],
            'dominance_ratio': dominance_ratio,
            'daily_patterns': daily_dominance,
            'echo_chamber_days': sum(1 for d in daily_dominance.values() if d['dominance_ratio'] > 0.8)
        }
        
        return results
    
    def detect_personalization_feedback_loops(self, df):
        """Detect personalization bias patterns."""
        results = {
            'bias_detected': False,
            'severity': 'none',
            'details': {}
        }
        
        # Sort by timestamp to analyze sequence
        df_sorted = df.sort_values('scraped_timestamp')
        
        # Analyze category sequences
        categories = df_sorted['category'].tolist()
        category_transitions = {}
        
        for i in range(len(categories) - 1):
            current = categories[i]
            next_cat = categories[i + 1]
            
            if current not in category_transitions:
                category_transitions[current] = Counter()
            category_transitions[current][next_cat] += 1
        
        # Calculate self-reinforcement ratios
        self_reinforcement = {}
        for cat, transitions in category_transitions.items():
            total_transitions = sum(transitions.values())
            self_count = transitions.get(cat, 0)
            self_reinforcement[cat] = self_count / total_transitions if total_transitions > 0 else 0
        
        avg_self_reinforcement = np.mean(list(self_reinforcement.values())) if self_reinforcement else 0
        
        # Detect feedback loops
        high_feedback_categories = {
            cat: ratio for cat, ratio in self_reinforcement.items()
            if ratio > 0.4  # 40% self-reinforcement
        }
        
        if avg_self_reinforcement > 0.3 or high_feedback_categories:
            results['bias_detected'] = True
            results['severity'] = 'medium' if avg_self_reinforcement > 0.5 else 'low'
        
        results['details'] = {
            'average_self_reinforcement': avg_self_reinforcement,
            'self_reinforcement_by_category': self_reinforcement,
            'high_feedback_categories': high_feedback_categories,
            'transition_matrix': {cat: dict(trans) for cat, trans in category_transitions.items()}
        }
        
        return results
    
    def generate_comprehensive_report(self):
        """Generate a comprehensive bias detection report."""
        print("🔍 ALGORITHM BIAS DETECTION ANALYSIS")
        print("=" * 70)
        
        df = self.load_data()
        if df is None:
            return
        
        # Run all bias detection analyses
        bias_tests = {
            'Topic Distribution Bias': self.detect_topic_distribution_bias(df),
            'User Concentration Bias': self.detect_user_concentration_bias(df),
            'Virality Manipulation': self.detect_virality_manipulation(df),
            'Clickbait Patterns': self.detect_clickbait_patterns(df),
            'Echo Chamber Effects': self.detect_echo_chamber_effects(df),
            'Personalization Feedback': self.detect_personalization_feedback_loops(df)
        }
        
        # Summary of findings
        detected_biases = [name for name, result in bias_tests.items() if result['bias_detected']]
        high_severity = [name for name, result in bias_tests.items() if result['severity'] == 'high']
        
        print(f"\n📊 SUMMARY OF FINDINGS:")
        print(f"   Total Videos Analyzed: {len(df)}")
        print(f"   Analysis Period: {df['date'].min()} to {df['date'].max()}")
        print(f"   Biases Detected: {len(detected_biases)}/6")
        print(f"   High Severity Issues: {len(high_severity)}")
        
        if detected_biases:
            print(f"\n⚠️  DETECTED BIASES:")
            for bias_name in detected_biases:
                severity = bias_tests[bias_name]['severity']
                emoji = "🔴" if severity == "high" else "🟡" if severity == "medium" else "🟢"
                print(f"   {emoji} {bias_name} ({severity} severity)")
        else:
            print(f"\n✅ No significant biases detected")
        
        # Detailed analysis for each bias type
        for bias_name, result in bias_tests.items():
            print(f"\n" + "─" * 50)
            print(f"🔍 {bias_name.upper()}")
            print(f"   Status: {'DETECTED' if result['bias_detected'] else 'NOT DETECTED'}")
            print(f"   Severity: {result['severity'].upper()}")
            
            # Type-specific details
            if bias_name == 'Topic Distribution Bias':
                details = result['details']
                print(f"   Average Diversity Score: {details['average_entropy']:.3f}")
                print(f"   Low Diversity Days: {details['low_diversity_days']}/{details['total_days']}")
                
            elif bias_name == 'User Concentration Bias':
                details = result['details']
                print(f"   Top Creator Share: {details['top_user_share']:.1%}")
                print(f"   Top 5 Creators Share: {details['top_5_share']:.1%}")
                if details['high_concentration_categories']:
                    print(f"   Concentrated Categories: {list(details['high_concentration_categories'].keys())}")
                
            elif bias_name == 'Virality Manipulation':
                details = result['details']
                print(f"   Artificial Boost Rate: {details['boost_rate']:.1%}")
                print(f"   Boosted Videos: {details['boosted_count']}")
                if details['boost_by_category']:
                    print(f"   Most Boosted Category: {max(details['boost_by_category'], key=details['boost_by_category'].get)}")
                
            elif bias_name == 'Clickbait Patterns':
                details = result['details']
                print(f"   Clickbait Rate: {details['clickbait_rate']:.1%}")
                print(f"   Average Clickbait Score: {details['average_clickbait_score']:.3f}")
                print(f"   High Clickbait Days: {details['high_clickbait_days']}")
                
            elif bias_name == 'Echo Chamber Effects':
                details = result['details']
                if 'message' in details:
                    print(f"   {details['message']}")
                else:
                    print(f"   Political Videos: {details['total_political_videos']}")
                    print(f"   Dominant Viewpoint: {details['dominant_viewpoint']} ({details['dominance_ratio']:.1%})")
                    print(f"   Echo Chamber Days: {details['echo_chamber_days']}")
                
            elif bias_name == 'Personalization Feedback':
                details = result['details']
                print(f"   Average Self-Reinforcement: {details['average_self_reinforcement']:.1%}")
                if details['high_feedback_categories']:
                    print(f"   High Feedback Categories: {list(details['high_feedback_categories'].keys())}")
        
        print(f"\n" + "=" * 70)
        print(f"🎯 ALGORITHM AUDITING COMPLETE")
        print(f"   This analysis demonstrates how bias patterns can be detected")
        print(f"   in social media recommendation algorithms using systematic")
        print(f"   data collection and analysis techniques.")
        
        return bias_tests

def main():
    """Main function to run bias detection analysis."""
    detector = AlgorithmBiasDetector()
    detector.generate_comprehensive_report()

if __name__ == "__main__":
    main() 