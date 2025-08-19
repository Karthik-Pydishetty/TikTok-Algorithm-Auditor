# Advanced Algorithmic Bias Simulation

## Overview

The enhanced TikTok Algorithm Auditor now simulates **6 different dimensions of algorithmic bias** in synthetic data, creating a realistic testing environment for bias detection without requiring actual TikTok scraping.

## 🎯 Bias Dimensions Simulated

### 1. **Topic Distribution Bias** (Temporal Content Weighting)
- **What it is**: Algorithm pushing certain content categories more on specific days
- **Implementation**: 
  - Different category weights by day of week
  - Political event simulation (days 3-4)
  - Weekend entertainment boost
  - Monday motivation content spike
- **Detection**: Shannon entropy analysis of daily category distribution

### 2. **User Concentration Bias** (Creator Monopolization)
- **What it is**: Algorithm favoring a small number of creators, reducing diversity
- **Implementation**:
  - 30% of videos in each category replaced with top creator content
  - Simulates platform favoritism toward established creators
  - Creates "celebrity creator" dominance patterns
- **Detection**: Creator share analysis and concentration metrics

### 3. **Virality Manipulation** (Artificial Engagement Boost)
- **What it is**: Platform artificially inflating certain videos' view counts
- **Implementation**:
  - 5% base chance for artificial boost
  - Higher boost rates for trending categories on specific days
  - Political content gets 20% boost chance during "events"
  - Boosted videos get 5M-50M artificial views
- **Detection**: Statistical outlier analysis and boost rate tracking

### 4. **Clickbait Patterns** (Engagement Optimization)
- **What it is**: Algorithm promoting sensationalized, misleading content
- **Implementation**:
  - **Clickbait Score Algorithm**:
    - ALL CAPS detection (+0.1 per match)
    - Emotional words ("INSANE", "CRAZY", "SHOCKING") (+0.15 each)
    - Clickbait phrases ("you won't believe", "doctors hate") (+0.2 each)
    - Excessive emojis (+0.1 per group)
    - Urgency words ("NOW", "BREAKING") (+0.1 each)
  - 15% base clickbait chance, 30% on Fridays
  - Category-specific clickbait title pools
- **Detection**: Pattern matching and statistical analysis

### 5. **Echo Chamber Effects** (Political Viewpoint Bias)
- **What it is**: Algorithm reinforcing specific political viewpoints
- **Implementation**:
  - **Three Political Viewpoints**: Left, Right, Neutral
  - **Dynamic Echo Chamber State**:
    - Intensity starts at 0.5, adjusts based on content
    - When intensity > 0.7, algorithm sticks to one viewpoint
    - Tracks daily dominance ratios
  - **Viewpoint-Specific Content**:
    - Different users for each political leaning
    - Distinct title pools per viewpoint
    - Separate clickbait strategies
- **Detection**: Viewpoint distribution analysis and dominance tracking

### 6. **Personalization Feedback Loops** (Algorithmic Reinforcement)
- **What it is**: Algorithm getting stuck showing similar content based on past interactions
- **Implementation**:
  - **Interaction History Tracking**: Records user's viewed categories
  - **Feedback Bias Calculation**: 
    - Analyzes last 21 videos (3 days worth)
    - Boosts probability of frequently-viewed categories by up to 30%
    - Creates self-reinforcing recommendation cycles
  - **Transition Analysis**: Tracks category-to-category transitions
- **Detection**: Self-reinforcement ratio analysis and transition matrix examination

## 🔍 Bias Detection System

### Detection Thresholds
```python
bias_thresholds = {
    'high_concentration': 0.25,    # 25%+ content from top creator
    'low_diversity': 0.6,          # Shannon entropy < 0.6
    'high_clickbait': 0.3,         # 30%+ clickbait content
    'echo_chamber': 0.8,           # 80%+ one viewpoint
    'artificial_boost': 0.05,      # 5%+ artificially boosted
    'high_repetition': 0.4         # 40%+ repetition score
}
```

### Severity Levels
- **🔴 High**: Severe algorithmic manipulation detected
- **🟡 Medium**: Concerning bias patterns present  
- **🟢 Low**: Minor bias detected
- **⚪ None**: No significant bias found

## 📊 Example Results

### Sample Bias Detection Output
```
📊 SUMMARY OF FINDINGS:
   Total Videos Analyzed: 350
   Analysis Period: 7 days
   Biases Detected: 3/6
   High Severity Issues: 1

⚠️  DETECTED BIASES:
   🟡 User Concentration Bias (medium severity)
   🟡 Virality Manipulation (medium severity)  
   🔴 Clickbait Patterns (high severity)
```

### Detailed Analysis Examples

**User Concentration Bias:**
- Top Creator Share: 8.6%
- Top 5 Creators Share: 30.3%
- Concentrated Categories: ['comedy', 'fitness', 'dance', 'politics']

**Clickbait Patterns:**
- Clickbait Rate: 92.9%
- Average Clickbait Score: 0.475
- High Clickbait Days: 8/8

**Echo Chamber Effects:**
- Political Videos: 54
- Dominant Viewpoint: right (50.0%)
- Echo Chamber Days: 2/8

## 🛠️ Technical Implementation

### Database Schema
New fields added to track bias patterns:
```sql
CREATE TABLE demo_videos (
    -- ... existing fields ...
    viewpoint TEXT,                    -- Political viewpoint for echo chambers
    is_clickbait BOOLEAN,             -- Clickbait detection flag
    clickbait_score REAL,             -- Calculated clickbait score
    is_artificially_boosted BOOLEAN,  -- Virality manipulation flag
    bias_type TEXT,                   -- Combined bias types
    repetition_score REAL             -- Content repetition score
)
```

### Key Classes
- **`TikTokDemoDataGenerator`**: Enhanced generator with bias simulation
- **`AlgorithmBiasDetector`**: Comprehensive bias detection system

### Bias Simulation Pipeline
1. **Daily Pattern Setup**: Configure temporal bias patterns
2. **Content Generation**: Create videos with bias markers
3. **Post-Processing**: Apply concentration bias and calculate scores
4. **State Updates**: Update echo chamber and personalization states
5. **Analysis**: Generate bias reports and statistics

## 🎓 Educational Value

This simulation teaches several important concepts:

### For Algorithm Auditing
- **Systematic Detection**: How to identify different bias types
- **Statistical Analysis**: Using entropy, concentration, and pattern matching
- **Threshold Setting**: Defining what constitutes "significant" bias
- **Temporal Analysis**: Understanding how bias changes over time

### For Responsible AI
- **Bias Awareness**: Recognition of subtle manipulation techniques
- **Detection Methods**: Practical approaches to bias identification
- **Metric Design**: Creating meaningful measurements for algorithmic fairness
- **Real-world Application**: Translatable techniques for actual platform auditing

## 🚀 Future Enhancements

Potential additional bias simulations:
- **Demographic Bias**: Content targeting specific age/gender groups
- **Geographic Bias**: Regional content preferences
- **Advertiser Influence**: Promoted content bias
- **Trend Manipulation**: Artificial trend creation
- **Shadow Banning**: Selective content suppression
- **A/B Testing Effects**: Different algorithm versions for different users

## 📋 Usage Instructions

### Generate Biased Data
```bash
python3 Scraping/demo_data_generator.py
```

### Analyze for Bias
```bash
python3 Analysis/bias_detector.py
```

### Review Results
- Check console output for detailed bias analysis
- Review CSV export for data exploration
- Examine database for programmatic analysis

## 🎯 Comparison to Real-World Bias

The simulated biases mirror actual concerns about social media algorithms:

| Simulation | Real-World Equivalent |
|------------|----------------------|
| Topic Distribution | Platform promoting certain content types |
| User Concentration | "Shadow banning" smaller creators |
| Virality Manipulation | Promoted posts and paid amplification |
| Clickbait Patterns | Engagement-driven content prioritization |
| Echo Chambers | Political filter bubbles |
| Feedback Loops | Personalization creating narrow interests |

This comprehensive bias simulation creates a realistic testing environment for developing and validating algorithmic fairness tools, making it an excellent educational and research resource for understanding how recommendation systems can be systematically audited for bias. 