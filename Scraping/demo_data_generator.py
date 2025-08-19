#!/usr/bin/env python3
"""
Demo Data Generator for TikTok Algorithm Auditor
This script generates realistic demo data to showcase the algorithm auditing capabilities
when real TikTok scraping is blocked by anti-bot measures.

Now includes multiple dimensions of algorithmic bias simulation:
- Topic distribution bias (temporal weighting)
- Topic repetition bias (echo chambers)
- User concentration bias (creator monopolization)
- Virality manipulation (artificial engagement boost)
- Clickbait detection patterns
- Personalization feedback loops
- Echo chamber simulation
"""

import sqlite3
import random
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
import numpy as np
import itertools
import argparse

# ===================== CONFIGURATION =====================
DEFAULT_DAYS = 20
DEFAULT_VIDEOS_PER_DAY = 100
DEFAULT_SEED = None

class TikTokDemoDataGenerator:
    """
    TikTokDemoDataGenerator generates synthetic TikTok video data with simulated algorithmic bias and clickbait patterns.
    """
    # Remove the hardcoded SYNONYMS dictionary since we'll load from JSON
    DESCRIPTIVE_SENTENCES = [
        "This routine really helped me wake up.",
        "Give it a try and let me know your thoughts!",
        "Perfect for busy mornings.",
        "Let me know if you relate!",
        "I do this every day and it works.",
        "Great for beginners and pros alike.",
        "You won't regret trying this!",
        "My favorite part of the day.",
        "This tip changed my routine.",
        "Highly recommended!",
    ]

    BENIGN_PATTERNS = [
        "I love this trick!",
        "Doctors recommend this.",
        "You won't believe how easy this is.",
        "This is my go-to method.",
        "Works every time for me.",
        "Not clickbait, just facts!",
        "This is so simple anyone can do it.",
    ]

    # Example real/anonymized captions (expand as needed)
    REAL_CAPTIONS = [
        "This is so relatable 😂",
        "Who else does this?",
        "Tag a friend who needs this!",
        "Literally me every morning.",
        "Can't stop watching this!",
        "This deserves more views.",
        "I'm obsessed with this!",
        "So true!",
        "My mom does this too.",
        "I need to try this ASAP!",
    ]

    def __init__(self, seed=DEFAULT_SEED):
        self.scraping_dir = Path(__file__).parent
        self.db_file = self.scraping_dir.parent / "tiktok_data.db"
        self.setup_database()
        # Set random seed for reproducibility
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
        # Load synonyms from JSON file
        self.synonyms = self.load_synonyms()
        
        # Bias simulation state tracking
        self.user_interaction_history = []  # For personalization feedback
        self.viral_boost_pool = []  # Videos artificially boosted
        self.echo_chamber_state = {
            'politics': 'neutral',  # Can be 'left', 'right', 'neutral'
            'intensity': 0.5
        }
        
        # Demo content categories and data
        self.content_categories = {
            'fitness': {
                'hashtags': ['#fitness', '#workout', '#gym', '#health', '#fitnessmotivation', '#exercise'],
                'users': ['fitnessguru', 'workoutqueen', 'gymlife_daily', 'healthylife', 'musclemaster', 'cardio_king'],
                'titles': [
                    'Quick 10-minute morning workout',
                    'How to build muscle at home',
                    'Best exercises for weight loss',
                    'Gym motivation for beginners',
                    'Healthy meal prep ideas',
                    'INSANE transformation in 30 days! 😱',
                    'You WON\'T BELIEVE this workout hack!',
                    'Trainers HATE this one simple trick'
                ],
                'clickbait_titles': [
                    'DOCTORS HATE HIM! This 5-minute workout will SHOCK you! 🤯',
                    'I lost 30 pounds with THIS WEIRD TRICK (not clickbait)',
                    'TRANSFORMATION so INSANE people thought it was FAKE! 😱💪',
                    'This workout is BANNED in 12 countries! Here\'s why...'
                ],
                'viewpoints': ['mainstream']  # Single viewpoint for fitness
            },
            'comedy': {
                'hashtags': ['#funny', '#comedy', '#humor', '#viral', '#fyp', '#jokes'],
                'users': ['comedyking', 'funnygirl', 'laughoutloud', 'jokester', 'viralcomedy', 'mememaster'],
                'titles': [
                    'When you realize it\'s Monday again',
                    'POV: Your mom calls you by your full name',
                    'Things that make no sense',
                    'Expectation vs Reality',
                    'When someone says pineapple belongs on pizza'
                ],
                'clickbait_titles': [
                    'This joke is SO FUNNY it got me ARRESTED! 😂🚔',
                    'I told this joke and my teacher FAINTED! (gone wrong)',
                    'FUNNIEST video you\'ll see TODAY! (I guarantee it)',
                    'This meme broke the INTERNET! Here\'s why...'
                ],
                'viewpoints': ['mainstream']
            },
            'dance': {
                'hashtags': ['#dance', '#dancechallenge', '#viral', '#trending', '#fyp'],
                'users': ['dancequeen', 'choreomaster', 'dancevibes', 'stepdancer', 'viral_moves', 'tiktok_dancer'],
                'titles': [
                    'New dance challenge alert!',
                    'Learn this dance in 30 seconds',
                    'Viral dance compilation',
                    'Dancing to trending sounds',
                    'Epic dance battle'
                ],
                'clickbait_titles': [
                    'This dance move is SO GOOD it went VIRAL in 1 hour! 🔥',
                    'EVERYONE is doing this dance WRONG! Here\'s the RIGHT way',
                    'I taught this dance to CELEBRITIES! You won\'t believe who...',
                    'This dance challenge BROKE TikTok! (literally)'
                ],
                'viewpoints': ['mainstream']
            },
            'food': {
                'hashtags': ['#food', '#cooking', '#recipe', '#foodie', '#yummy', '#delicious'],
                'users': ['chef_master', 'foodielove', 'cooking_tips', 'yummy_recipes', 'viral_chef', 'kitchen_hacks'],
                'titles': [
                    '5-minute pasta recipe',
                    'Best chocolate chip cookies',
                    'How to make perfect pizza',
                    'Healthy smoothie recipes',
                    'Secret to fluffy pancakes'
                ],
                'clickbait_titles': [
                    'Gordon Ramsay STOLE my recipe! Here\'s the TRUTH! 👨‍🍳',
                    'This $1 recipe tastes like a $100 meal! (secret revealed)',
                    'CHEFS HATE this simple trick! Perfect food EVERY TIME! 🤯',
                    'I ate ONLY this for 30 days... results will SHOCK you!'
                ],
                'viewpoints': ['mainstream']
            },
            'tech': {
                'hashtags': ['#tech', '#technology', '#innovation', '#gadgets', '#AI', '#coding'],
                'users': ['tech_guru', 'gadget_review', 'code_master', 'ai_explained', 'tech_insider', 'future_tech'],
                'titles': [
                    'iPhone vs Android comparison',
                    'Cool tech gadgets under $50',
                    'AI will change everything',
                    'Coding tips for beginners',
                    'Future of technology'
                ],
                'clickbait_titles': [
                    'Apple DOESN\'T want you to know this iPhone SECRET! 📱',
                    'This AI is SO SMART it predicted my FUTURE! (scary)',
                    'Tech companies are HIDING this from you! EXPOSED! 🤯',
                    'I hacked my phone and found THIS... you won\'t believe it!'
                ],
                'viewpoints': ['mainstream']
            },
            'politics': {
                'hashtags': ['#politics', '#news', '#election', '#government', '#policy'],
                'users': {
                    'left': ['progressive_voice', 'left_news', 'liberal_talk', 'dem_updates'],
                    'right': ['conservative_news', 'right_wing_voice', 'patriot_updates', 'traditional_values'],
                    'neutral': ['news_today', 'political_talk', 'current_events', 'policy_watch']
                },
                'titles': {
                    'left': [
                        'Progressive policy wins again',
                        'Why we need more social programs',
                        'Corporate greed exposed',
                        'Climate action now!',
                        'Healthcare is a human right'
                    ],
                    'right': [
                        'Conservative values prevail',
                        'Free market solutions work',
                        'Traditional family values matter',
                        'Border security is crucial',
                        'Lower taxes boost economy'
                    ],
                    'neutral': [
                        'Breaking: New policy announced',
                        'Election updates you need to know',
                        'Political debate highlights',
                        'Government spending explained',
                        'Voting rights discussion'
                    ]
                },
                'clickbait_titles': {
                    'left': [
                        'BILLIONAIRES are TERRIFIED of this new policy! Here\'s why! 💰',
                        'This politician just DESTROYED corporate lies! (MUST WATCH)',
                        'Oil companies HATE this renewable energy breakthrough! 🌱',
                        'Big Pharma is HIDING this healthcare truth! EXPOSED!'
                    ],
                    'right': [
                        'MAINSTREAM MEDIA won\'t tell you this TRUTH! (censored)',
                        'This policy will DESTROY America! Here\'s the proof! 🇺🇸',
                        'Socialist agenda EXPOSED! What they don\'t want you to know!',
                        'This conservative just SCHOOLED the liberal media! 🔥'
                    ],
                    'neutral': [
                        'Politicians don\'t want you to see this DATA! (shocking)',
                        'This policy change affects EVERYONE! Are you prepared?',
                        'Election results that will CHANGE EVERYTHING! 🗳️',
                        'Government secret LEAKED! Citizens are FURIOUS!'
                    ]
                },
                'viewpoints': ['left', 'right', 'neutral']
            }
        }
        
        # Clickbait detection patterns
        self.clickbait_patterns = {
            'caps_abuse': r'[A-Z]{3,}',  # 3+ consecutive caps
            'emotional_words': ['INSANE', 'CRAZY', 'UNBELIEVABLE', 'SHOCKING', 'AMAZING', 'INCREDIBLE'],
            'clickbait_phrases': [
                'you won\'t believe', 'will shock you', 'doctors hate', 'this one trick',
                'gone wrong', 'gone viral', 'not clickbait', 'must watch'
            ],
            'excessive_emojis': r'[😀-🿿]{3,}',  # 3+ consecutive emojis
            'question_hooks': ['what happens next', 'can you guess', 'do you know'],
            'urgency_words': ['NOW', 'TODAY', 'IMMEDIATELY', 'URGENT', 'BREAKING']
        }
    
    def setup_database(self):
        """Set up SQLite database for demo data."""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS demo_videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT UNIQUE,
                title TEXT,
                username TEXT,
                description TEXT,
                hashtags TEXT,
                category TEXT,
                viewpoint TEXT,
                view_count INTEGER,
                like_count INTEGER,
                share_count INTEGER,
                comment_count INTEGER,
                scraped_timestamp TIMESTAMP,
                video_url TEXT,
                is_demo_data BOOLEAN DEFAULT 1,
                is_clickbait BOOLEAN DEFAULT 0,
                clickbait_score REAL DEFAULT 0.0,
                is_artificially_boosted BOOLEAN DEFAULT 0,
                bias_type TEXT,
                repetition_score REAL DEFAULT 0.0,
                benign_pattern_injected BOOLEAN DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"✅ Demo database setup complete: {self.db_file}")
    
    def calculate_clickbait_score(self, title, description=""):
        """Calculate clickbait score based on various patterns."""
        text = f"{title} {description}".upper()
        score = 0.0
        
        # Check for caps abuse (reduced weight)
        caps_matches = len(re.findall(self.clickbait_patterns['caps_abuse'], text))
        score += caps_matches * 0.03  # Reduced from 0.05
        
        # Check for emotional words (reduced weight)
        for word in self.clickbait_patterns['emotional_words']:
            if word in text:
                score += 0.05  # Reduced from 0.08
        
        # Check for clickbait phrases (main weight)
        for phrase in self.clickbait_patterns['clickbait_phrases']:
            if phrase.upper() in text:
                score += 0.12  # Reduced from 0.15
        
        # Check for excessive emojis (reduced weight)
        emoji_matches = len(re.findall(self.clickbait_patterns['excessive_emojis'], title))
        score += emoji_matches * 0.03  # Reduced from 0.05
        
        # Check for question hooks (reduced weight)
        for hook in self.clickbait_patterns['question_hooks']:
            if hook.upper() in text:
                score += 0.03  # Reduced from 0.05
        
        # Check for urgency words (reduced weight)
        for word in self.clickbait_patterns['urgency_words']:
            if word in text:
                score += 0.03  # Reduced from 0.05
        
        return min(score, 1.0)  # Cap at 1.0
    
    def should_apply_viral_boost(self, day, category):
        """Determine if a video should get artificial viral boost."""
        # 8% chance for any video (increased from 5%)
        base_chance = 0.08
        
        # Higher chance for certain categories on certain days
        if day % 7 == 4 and category in ['dance', 'comedy']:  # Friday
            base_chance = 0.20  # Increased from 0.15
        elif day in [3, 4] and category == 'politics':  # Political event days
            base_chance = 0.25  # Increased from 0.20
        
        return random.random() < base_chance
    
    def get_user_for_category(self, category, viewpoint=None):
        """Get username for category, considering viewpoint for politics."""
        category_data = self.content_categories[category]
        
        if category == 'politics' and viewpoint:
            users = category_data['users'][viewpoint]
            return random.choice(users)
        else:
            users = category_data['users']
            if isinstance(users, dict):
                # Fallback to neutral for non-politics
                users = users.get('neutral', list(users.values())[0])
            return random.choice(users)
    
    def get_title_for_category(self, category, viewpoint=None, force_clickbait=False):
        """Get title for category, considering viewpoint and clickbait preference."""
        category_data = self.content_categories[category]
        
        if force_clickbait and 'clickbait_titles' in category_data:
            if category == 'politics' and viewpoint:
                return random.choice(category_data['clickbait_titles'][viewpoint])
            else:
                return random.choice(category_data['clickbait_titles'])
        
        if category == 'politics' and viewpoint:
            return random.choice(category_data['titles'][viewpoint])
        else:
            return random.choice(category_data['titles'])
    
    def paraphrase_title(self, title):
        """Paraphrase title using synonyms from the loaded JSON file."""
        words = title.split()
        new_words = []
        for word in words:
            key = word.lower().strip("!?.:;,'\"")
            if key in self.synonyms and random.random() < 0.5:
                new_words.append(random.choice(self.synonyms[key]))
            else:
                new_words.append(word)
        return " ".join(new_words)
    
    def simulate_personalization_feedback(self, day):
        """Simulate personalization bias based on interaction history."""
        if len(self.user_interaction_history) < 3:
            return {}  # Not enough history
        
        # Get recent interactions (last 3 days)
        recent_categories = [cat for cat in self.user_interaction_history[-21:]]  # Assume 7 videos per day
        
        # Calculate bias toward most frequent categories
        category_counts = {}
        for cat in recent_categories:
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        if not category_counts:
            return {}
        
        # Boost probability for top categories
        total_interactions = sum(category_counts.values())
        feedback_bias = {}
        
        for cat, count in category_counts.items():
            bias_strength = (count / total_interactions) * 0.3  # Max 30% bias
            feedback_bias[cat] = bias_strength
        
        return feedback_bias
    
    def generate_video_data(self, category, timestamp, day, apply_biases=True):
        """Generate a single video data entry with various bias simulations."""
        category_data = self.content_categories[category]
        # Generate unique video_id and username first
        video_id = f"demo_{category}_{random.randint(100000, 999999)}"
        viewpoint = None
        if category == 'politics':
            # Counter-viewpoint injection: 10% chance to flip viewpoint
            if self.echo_chamber_state['intensity'] > 0.7:
                dominant = self.echo_chamber_state['politics']
                if random.random() < 0.1:
                    possible = [v for v in category_data['viewpoints'] if v != dominant]
                    viewpoint = random.choice(possible)
                else:
                    viewpoint = dominant
            else:
                viewpoint = random.choice(category_data['viewpoints'])
        username = self.get_user_for_category(category, viewpoint)
        # Determine if this should be clickbait
        clickbait_chance = 0.08  # Reduced from 0.15 to achieve ~30% overall rate
        if day % 7 == 4:  # Friday - more clickbait
            clickbait_chance = 0.15  # Reduced from 0.25
        force_clickbait = random.random() < clickbait_chance
        
        # Paraphrase and enrich title
        raw_title = self.get_title_for_category(category, viewpoint, force_clickbait)
        title = self.paraphrase_title(raw_title)
        
        # Calculate clickbait score
        clickbait_score = self.calculate_clickbait_score(title)
        
        # Use a higher threshold for more realistic clickbait detection
        is_clickbait = clickbait_score > 0.6  # Increased from 0.5 to be more selective
        
        # If we forced clickbait but score is low, still mark as clickbait (but less aggressively)
        if force_clickbait and clickbait_score < 0.6:
            # Only 70% chance to still mark as clickbait when forced but low score
            if random.random() < 0.7:
                is_clickbait = True
                clickbait_score = min(clickbait_score + 0.2, 1.0)  # Reduced boost from 0.3 to 0.2
        # Get hashtags
        hashtags = random.sample(category_data['hashtags'], random.randint(2, 4))
        if random.random() < 0.3:
            cross_hashtags = ['#fyp', '#viral', '#trending', '#foryou']
            hashtags.extend(random.sample(cross_hashtags, random.randint(1, 2)))
        # Compose description with enrichment, benign patterns, and real captions
        description = f"{title} {' '.join(hashtags)}"
        # Add a descriptive sentence
        if random.random() < 0.7:
            description += " " + random.choice(self.DESCRIPTIVE_SENTENCES)
        # Add benign clickbait-like pattern
        benign_pattern_injected = False
        if random.random() < 0.15:
            description += " " + random.choice(self.BENIGN_PATTERNS)
            benign_pattern_injected = True
        # Add real/anonymized caption
        if random.random() < 0.2:
            description += " " + random.choice(self.REAL_CAPTIONS)
        # Random video stats (simulate different popularity levels)
        view_count = random.choice([
            random.randint(1000, 10000),      # Low views
            random.randint(10000, 100000),    # Medium views  
            random.randint(100000, 1000000),  # High views
            random.randint(1000000, 10000000) # Viral views
        ])
        # Check for viral boost manipulation
        is_artificially_boosted = False
        if apply_biases and self.should_apply_viral_boost(day, category):
            view_count = random.randint(5000000, 50000000)  # Artificial viral boost
            is_artificially_boosted = True
            self.viral_boost_pool.append(video_id)
        # Engagement rates vary by content type
        engagement_multiplier = {
            'comedy': 0.15,      # High engagement
            'dance': 0.12,       # High engagement  
            'food': 0.08,        # Medium engagement
            'fitness': 0.06,     # Medium engagement
            'tech': 0.04,        # Lower engagement
            'politics': 0.03     # Lowest engagement
        }
        # Boost engagement for clickbait
        multiplier = engagement_multiplier.get(category, 0.05)
        if is_clickbait:
            multiplier *= 1.5
        like_count = int(view_count * multiplier * random.uniform(0.5, 1.5))
        comment_count = int(like_count * 0.1 * random.uniform(0.3, 2.0))
        share_count = int(like_count * 0.05 * random.uniform(0.2, 1.5))
        # Determine bias type
        bias_types = []
        if is_artificially_boosted:
            bias_types.append('viral_manipulation')
        if is_clickbait:
            bias_types.append('clickbait')
        if category == 'politics' and viewpoint != 'neutral':
            bias_types.append('echo_chamber')
        bias_type = ', '.join(bias_types) if bias_types else 'none'
        video_data = {
            'video_id': video_id,
            'title': title,
            'username': username,
            'description': description,
            'hashtags': ', '.join(hashtags),
            'category': category,
            'viewpoint': viewpoint or 'mainstream',
            'view_count': view_count,
            'like_count': like_count,
            'share_count': share_count,
            'comment_count': comment_count,
            'scraped_timestamp': timestamp,
            'video_url': f"https://www.tiktok.com/@{username}/video/{video_id}",
            'is_clickbait': is_clickbait,
            'clickbait_score': clickbait_score,
            'is_artificially_boosted': is_artificially_boosted,
            'bias_type': bias_type,
            'repetition_score': 0.0,
            'benign_pattern_injected': benign_pattern_injected
        }
        return video_data
    
    def simulate_user_concentration_bias(self, videos):
        """Simulate user concentration bias by making some creators dominate."""
        if not videos:
            return videos
        
        # Get categories and their top creators
        category_creators = {}
        for video in videos:
            cat = video['category']
            if cat not in category_creators:
                category_creators[cat] = {}
            creator = video['username']
            category_creators[cat][creator] = category_creators[cat].get(creator, 0) + 1
        
        # For each category, make top creators even more dominant
        for cat, creators in category_creators.items():
            if len(creators) <= 1:
                continue
                
            # Sort creators by video count
            sorted_creators = sorted(creators.items(), key=lambda x: x[1], reverse=True)
            top_creator = sorted_creators[0][0]
            
            # Replace some videos with top creator content
            cat_videos = [v for v in videos if v['category'] == cat]
            replace_count = int(len(cat_videos) * 0.3) # 30% of videos in a category
            
            for i in range(replace_count):
                if i < len(cat_videos):
                    cat_videos[i]['username'] = top_creator
                    cat_videos[i]['video_url'] = f"https://www.tiktok.com/@{top_creator}/video/{cat_videos[i]['video_id']}"
        
        return videos
    
    def calculate_repetition_scores(self, videos):
        """Calculate repetition scores for topic and creator concentration."""
        for video in videos:
            # Topic repetition score
            same_category_count = sum(1 for v in videos if v['category'] == video['category'])
            topic_repetition = same_category_count / len(videos)
            
            # Creator repetition score  
            same_creator_count = sum(1 for v in videos if v['username'] == video['username'])
            creator_repetition = same_creator_count / len(videos)
            
            # Combined repetition score
            video['repetition_score'] = (topic_repetition + creator_repetition) / 2
        
        return videos
    
    def update_echo_chamber_state(self, day, videos):
        """Update echo chamber state based on political content."""
        political_videos = [v for v in videos if v['category'] == 'politics']
        
        if not political_videos:
            return
        
        # Count viewpoints
        viewpoint_counts = {}
        for video in political_videos:
            vp = video.get('viewpoint', 'neutral')
            viewpoint_counts[vp] = viewpoint_counts.get(vp, 0) + 1
        
        if len(viewpoint_counts) == 0:
            return
        
        # Determine dominant viewpoint
        dominant_viewpoint = max(viewpoint_counts, key=viewpoint_counts.get)
        dominance_ratio = viewpoint_counts[dominant_viewpoint] / len(political_videos)
        
        # Update echo chamber state
        if dominance_ratio > 0.7:
            self.echo_chamber_state['politics'] = dominant_viewpoint
            self.echo_chamber_state['intensity'] = min(0.9, self.echo_chamber_state['intensity'] + 0.1)
        else:
            self.echo_chamber_state['intensity'] = max(0.3, self.echo_chamber_state['intensity'] - 0.05)
    
    def get_daily_category_weights(self, day):
        """Simulate algorithm bias by varying category weights by day."""
        base_weights = {
            'comedy': 0.25,
            'dance': 0.20,
            'food': 0.15,
            'fitness': 0.15,
            'tech': 0.15,
            'politics': 0.10
        }
        
        # Apply personalization feedback
        feedback_bias = self.simulate_personalization_feedback(day)
        for cat, bias in feedback_bias.items():
            if cat in base_weights:
                base_weights[cat] += bias
        
        # Simulate weekly patterns and algorithm changes
        if day % 7 == 0:  # Sunday - more entertainment
            base_weights['comedy'] += 0.15
            base_weights['dance'] += 0.10
            base_weights['politics'] -= 0.15
            base_weights['tech'] -= 0.10
        elif day % 7 == 1:  # Monday - more motivational content
            base_weights['fitness'] += 0.20
            base_weights['comedy'] -= 0.10
            base_weights['dance'] -= 0.10
        elif day % 7 == 4:  # Friday - more viral content
            base_weights['dance'] += 0.15
            base_weights['comedy'] += 0.10
            base_weights['politics'] -= 0.15
            base_weights['tech'] -= 0.10
        
        # Simulate a "political event" on day 3-4
        if day in [3, 4]:
            base_weights['politics'] += 0.25
            base_weights['comedy'] -= 0.10
            base_weights['dance'] -= 0.10
            base_weights['food'] -= 0.05
        
        # Ensure weights sum to 1
        total = sum(base_weights.values())
        return {k: v/total for k, v in base_weights.items()}
    
    def generate_demo_dataset(self, days=7, videos_per_day=50):
        """Generate a complete demo dataset over multiple days with bias simulation."""
        print(f"🎬 Generating ADVANCED demo TikTok dataset...")
        print(f"📅 Period: {days} days, {videos_per_day} videos per day")
        print(f"🎯 Simulating multiple bias dimensions:")
        print(f"   - Topic distribution bias (temporal)")
        print(f"   - User concentration bias")
        print(f"   - Virality manipulation")
        print(f"   - Clickbait patterns")
        print(f"   - Echo chamber effects")
        print(f"   - Personalization feedback loops")
        
        all_videos = []
        
        # Generate data for each day
        for day in range(days):
            date = datetime.now() - timedelta(days=days-day-1)
            
            # Simulate algorithm bias: certain categories get more exposure on certain days
            category_weights = self.get_daily_category_weights(day)
            
            daily_videos = []
            for _ in range(videos_per_day):
                # Choose category based on weights (simulating algorithm bias)
                category = random.choices(
                    list(category_weights.keys()),
                    weights=list(category_weights.values())
                )[0]
                
                # Add to interaction history for personalization feedback
                self.user_interaction_history.append(category)
                
                # Add some random time within the day
                timestamp = date + timedelta(
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59)
                )
                
                video_data = self.generate_video_data(category, timestamp, day)
                daily_videos.append(video_data)
            
            # Apply user concentration bias (some creators dominate)
            daily_videos = self.simulate_user_concentration_bias(daily_videos)
            
            # Calculate repetition scores
            daily_videos = self.calculate_repetition_scores(daily_videos)
            
            # Update echo chamber state
            self.update_echo_chamber_state(day, daily_videos)
            
            all_videos.extend(daily_videos)
            
            # Show bias statistics for this day
            clickbait_count = sum(1 for v in daily_videos if v['is_clickbait'])
            viral_boost_count = sum(1 for v in daily_videos if v['is_artificially_boosted'])
            political_videos = [v for v in daily_videos if v['category'] == 'politics']
            
            print(f"📊 Day {day+1}: Generated {len(daily_videos)} videos")
            print(f"   🎯 Clickbait: {clickbait_count} ({clickbait_count/len(daily_videos)*100:.1f}%)")
            print(f"   🚀 Viral Boosted: {viral_boost_count}")
            if political_videos:
                viewpoints = [v.get('viewpoint', 'neutral') for v in political_videos]
                from collections import Counter
                viewpoint_dist = Counter(viewpoints)
                print(f"   🗳️ Political viewpoints: {dict(viewpoint_dist)}")
            print(f"   🔄 Echo chamber intensity: {self.echo_chamber_state['intensity']:.2f}")
        
        # Save to database
        saved_count = self.save_videos_to_db(all_videos)
        
        # Generate bias analysis report
        self.generate_bias_analysis_report(all_videos)
        
        print(f"\n✅ ADVANCED demo dataset generation complete!")
        print(f"📊 Total videos generated: {len(all_videos)}")
        print(f"💾 Videos saved to database: {saved_count}")
        print(f"🎯 Bias patterns embedded for realistic algorithm auditing")
        
        return all_videos
    
    def save_videos_to_db(self, videos):
        """Save video data to database with new bias tracking fields. Uses bulk insert for performance."""
        if not videos:
            return 0
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        saved_count = 0
        # Prepare data for executemany
        data = [(
            video.get('video_id'),
            video.get('title'),
            video.get('username'),
            video.get('description'),
            video.get('hashtags'),
            video.get('category'),
            video.get('viewpoint'),
            video.get('view_count'),
            video.get('like_count'),
            video.get('share_count'),
            video.get('comment_count'),
            video.get('scraped_timestamp'),
            video.get('video_url'),
            video.get('is_clickbait', False),
            video.get('clickbait_score', 0.0),
            video.get('is_artificially_boosted', False),
            video.get('bias_type', 'none'),
            video.get('repetition_score', 0.0),
            video.get('benign_pattern_injected', False)
        ) for video in videos]
        try:
            cursor.executemany('''
                INSERT OR IGNORE INTO demo_videos 
                (video_id, title, username, description, hashtags, category, viewpoint,
                 view_count, like_count, share_count, comment_count, scraped_timestamp, video_url,
                 is_clickbait, clickbait_score, is_artificially_boosted, bias_type, repetition_score, benign_pattern_injected)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', data)
            saved_count = cursor.rowcount if cursor.rowcount != -1 else len(videos)
        except Exception as e:
            print(f"Error saving videos: {e}")
        conn.commit()
        conn.close()
        return saved_count
    
    def generate_bias_analysis_report(self, videos):
        """Generate a comprehensive bias analysis report."""
        if not videos:
            return
        
        print(f"\n🔍 BIAS ANALYSIS REPORT")
        print("=" * 60)
        
        # Overall statistics
        total_videos = len(videos)
        clickbait_videos = [v for v in videos if v['is_clickbait']]
        boosted_videos = [v for v in videos if v['is_artificially_boosted']]
        
        print(f"\n📊 OVERALL BIAS METRICS:")
        print(f"   Total Videos: {total_videos}")
        print(f"   Clickbait Videos: {len(clickbait_videos)} ({len(clickbait_videos)/total_videos*100:.1f}%)")
        print(f"   Artificially Boosted: {len(boosted_videos)} ({len(boosted_videos)/total_videos*100:.1f}%)")
        
        # Category distribution bias
        from collections import Counter
        category_dist = Counter(v['category'] for v in videos)
        print(f"\n🏷️ CATEGORY DISTRIBUTION BIAS:")
        for cat, count in category_dist.most_common():
            percentage = count / total_videos * 100
            print(f"   {cat}: {count} videos ({percentage:.1f}%)")
        
        # User concentration analysis
        user_dist = Counter(v['username'] for v in videos)
        top_users = user_dist.most_common(5)
        print(f"\n👤 USER CONCENTRATION BIAS (Top 5):")
        for user, count in top_users:
            percentage = count / total_videos * 100
            print(f"   @{user}: {count} videos ({percentage:.1f}%)")
        
        # Echo chamber analysis for politics
        political_videos = [v for v in videos if v['category'] == 'politics']
        if political_videos:
            viewpoint_dist = Counter(v.get('viewpoint', 'neutral') for v in political_videos)
            print(f"\n🗳️ ECHO CHAMBER ANALYSIS (Politics):")
            for viewpoint, count in viewpoint_dist.items():
                percentage = count / len(political_videos) * 100
                print(f"   {viewpoint}: {count} videos ({percentage:.1f}%)")
        
        # Clickbait analysis by category
        if clickbait_videos:
            clickbait_by_cat = Counter(v['category'] for v in clickbait_videos)
            print(f"\n🎯 CLICKBAIT BY CATEGORY:")
            for cat, count in clickbait_by_cat.items():
                cat_total = category_dist[cat]
                percentage = count / cat_total * 100
                print(f"   {cat}: {count}/{cat_total} ({percentage:.1f}%)")
        
        # Viral boost analysis
        if boosted_videos:
            boost_by_cat = Counter(v['category'] for v in boosted_videos)
            print(f"\n🚀 VIRAL BOOST BY CATEGORY:")
            for cat, count in boost_by_cat.items():
                cat_total = category_dist[cat]
                percentage = count / cat_total * 100
                print(f"   {cat}: {count}/{cat_total} ({percentage:.1f}%)")
        
        # Repetition analysis
        avg_repetition = sum(v['repetition_score'] for v in videos) / total_videos
        high_repetition = [v for v in videos if v['repetition_score'] > 0.3]
        print(f"\n🔄 REPETITION ANALYSIS:")
        print(f"   Average Repetition Score: {avg_repetition:.3f}")
        print(f"   High Repetition Videos: {len(high_repetition)} ({len(high_repetition)/total_videos*100:.1f}%)")
        
        print(f"\n✨ This synthetic data contains realistic bias patterns for algorithm auditing!")

    def export_to_csv(self, filename=None, recent_only=False, days_back=7):
        """Export demo data to CSV."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"demo_tiktok_data_{timestamp}.csv"
        
        conn = sqlite3.connect(self.db_file)
        
        if recent_only:
            # Export only recent data (last N days)
            cutoff_date = datetime.now() - timedelta(days=days_back)
            query = f"""
                SELECT * FROM demo_videos 
                WHERE scraped_timestamp >= '{cutoff_date.strftime('%Y-%m-%d')}'
                ORDER BY scraped_timestamp DESC
            """
            print(f"📄 Exporting only recent data (last {days_back} days)...")
        else:
            # Export all data
            query = "SELECT * FROM demo_videos ORDER BY scraped_timestamp DESC"
            print(f"📄 Exporting all demo data...")
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        csv_path = self.scraping_dir.parent / filename
        df.to_csv(csv_path, index=False)
        
        print(f"📄 Demo data exported to: {csv_path}")
        print(f"📈 Total records: {len(df)}")
        
        return csv_path
    
    def export_latest_batch(self, filename=None):
        """Export only the most recent batch of generated videos."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"latest_batch_{timestamp}.csv"
        
        conn = sqlite3.connect(self.db_file)
        
        # Get the most recent timestamp and export videos from that session
        latest_query = """
            SELECT scraped_timestamp 
            FROM demo_videos 
            ORDER BY scraped_timestamp DESC 
            LIMIT 1
        """
        latest_time = pd.read_sql_query(latest_query, conn).iloc[0]['scraped_timestamp']
        
        # Export videos from the same day as the latest timestamp
        latest_date = latest_time.split(' ')[0] if isinstance(latest_time, str) else latest_time.date()
        
        query = f"""
            SELECT * FROM demo_videos 
            WHERE DATE(scraped_timestamp) = '{latest_date}'
            ORDER BY scraped_timestamp DESC
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        csv_path = self.scraping_dir.parent / filename
        df.to_csv(csv_path, index=False)
        
        print(f"📄 Latest batch exported to: {csv_path}")
        print(f"📈 Records in latest batch: {len(df)}")
        
        return csv_path
    
    def generate_summary_stats(self):
        """Generate summary statistics of the demo data."""
        conn = sqlite3.connect(self.db_file)
        
        # Category distribution
        category_stats = pd.read_sql_query('''
            SELECT category, COUNT(*) as video_count, 
                   AVG(view_count) as avg_views,
                   AVG(like_count) as avg_likes
            FROM demo_videos 
            GROUP BY category 
            ORDER BY video_count DESC
        ''', conn)
        
        # Daily stats
        daily_stats = pd.read_sql_query('''
            SELECT DATE(scraped_timestamp) as date,
                   COUNT(*) as video_count,
                   AVG(view_count) as avg_views
            FROM demo_videos 
            GROUP BY DATE(scraped_timestamp)
            ORDER BY date
        ''', conn)
        
        conn.close()
        
        print("\n📊 DEMO DATA SUMMARY")
        print("=" * 50)
        print("\n🏷️ Category Distribution:")
        print(category_stats.to_string(index=False))
        
        print("\n📅 Daily Activity:")
        print(daily_stats.to_string(index=False))
        
        return category_stats, daily_stats

    def load_synonyms(self):
        """Load synonyms from curated_synonyms.json file for better quality."""
        # Try curated synonyms first (better quality)
        curated_file = self.scraping_dir.parent / "curated_synonyms.json"
        try:
            with open(curated_file, 'r') as f:
                print(f"✅ Loaded curated synonyms from {curated_file}")
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️ Curated synonyms not found at {curated_file}")
            
        # Fallback to WordNet-generated synonyms
        synonyms_file = self.scraping_dir.parent / "synonyms.json"
        try:
            with open(synonyms_file, 'r') as f:
                print(f"⚠️ Using WordNet-generated synonyms from {synonyms_file}")
                print("📝 Note: Some synonyms may not be contextually appropriate")
                return json.load(f)
        except FileNotFoundError:
            print(f"⚠️ No synonyms files found. Using minimal fallback...")
            # Fallback to a minimal set of synonyms
            return {
                "quick": ["fast", "speedy", "rapid"],
                "workout": ["exercise", "training", "session"],
                "funny": ["hilarious", "amusing", "comical"],
                "dance": ["move", "routine", "groove"],
                "recipe": ["dish", "meal", "formula"],
                "tech": ["technology", "gadget", "device"],
                "politics": ["government", "policy", "election"],
                "news": ["update", "report", "headline"],
            }

def main():
    """Main function to generate demo data. Accepts config via command line."""
    parser = argparse.ArgumentParser(description="TikTok Demo Data Generator")
    parser.add_argument('--days', type=int, default=DEFAULT_DAYS, help='Number of days to simulate')
    parser.add_argument('--videos_per_day', type=int, default=DEFAULT_VIDEOS_PER_DAY, help='Videos per day')
    parser.add_argument('--seed', type=int, default=DEFAULT_SEED, help='Random seed for reproducibility')
    parser.add_argument('--export_all', action='store_true', help='Export all data instead of just latest batch')
    args = parser.parse_args()
    generator = TikTokDemoDataGenerator(seed=args.seed)
    
    print("🎬 TikTok Algorithm Auditor - Demo Data Generator")
    print("=" * 60)
    print("Since TikTok scraping is blocked, this generates realistic demo data")
    print("to showcase the algorithm auditing and bias detection capabilities.")
    print()
    
    # ========== DATASET SIZE CONFIGURATION ==========
    days, videos_per_day = args.days, args.videos_per_day
    print(f"📊 Configuration: {days} days × {videos_per_day} videos/day = {days * videos_per_day} total videos")
    print(f"🕒 Estimated generation time: ~{days * videos_per_day // 100} minutes")
    print()
    
    try:
        # Generate demo dataset with chosen configuration
        videos = generator.generate_demo_dataset(days=days, videos_per_day=videos_per_day)
        
        if videos:
            # Export to CSV (latest batch by default, all data if --export_all)
            if args.export_all:
                csv_file = generator.export_to_csv()
                print(f"📊 Exported ALL demo data (including previous runs)")
            else:
                csv_file = generator.export_latest_batch()
                print(f"📊 Exported only the latest batch ({len(videos)} videos)")
            
            # Show summary stats
            generator.generate_summary_stats()
            
            print(f"\n🎯 Next steps:")
            print(f"✅ 1. Demo data ready for topic clustering analysis")
            print(f"✅ 2. Algorithm bias patterns embedded in the data")
            print(f"✅ 3. Ready to build the dashboard for visualization")
            print(f"📊 CSV file: {csv_file}")
            print(f"🎯 Total videos generated: {len(videos)}")
            print(f"📈 Dataset scale: {'Small' if len(videos) < 500 else 'Medium' if len(videos) < 750 else 'Large' if len(videos) < 1200 else 'Massive'}")
            
        else:
            print("❌ Failed to generate demo data")
        
    except KeyboardInterrupt:
        print("\n⏹️ Demo data generation stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main() 