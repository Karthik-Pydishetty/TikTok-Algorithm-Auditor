# TikTok Algorithm Auditor

**A comprehensive tool for detecting algorithmic bias in social media recommendation systems**

## 🎯 Project Overview

This project audits TikTok's recommendation algorithm by collecting "For You Page" data over time, analyzing content patterns, and detecting various forms of algorithmic bias. Since direct TikTok scraping is often blocked by anti-bot measures, we've created an **advanced synthetic data generator** that simulates realistic algorithmic bias patterns for educational and research purposes.

## ✨ Key Features

### 🔍 **Advanced Bias Detection System**
Our system can detect **6 different types of algorithmic bias**:

1. **📊 Topic Distribution Bias** - Temporal weighting of content categories
2. **👤 User Concentration Bias** - Creator monopolization patterns  
3. **🚀 Virality Manipulation** - Artificial engagement boosting
4. **🎯 Clickbait Patterns** - Sensationalized content promotion
5. **🗳️ Echo Chamber Effects** - Political viewpoint reinforcement
6. **🔄 Personalization Feedback Loops** - Algorithmic reinforcement cycles

### 🎬 **Realistic Demo Data Generation**
- **350+ synthetic videos** across 6 content categories
- **Multi-dimensional bias simulation** with configurable parameters
- **Temporal patterns** that mirror real-world algorithm behavior
- **Clickbait scoring algorithm** with pattern recognition
- **Echo chamber state tracking** for political content
- **Personalization feedback simulation** based on viewing history

### 📈 **Comprehensive Analytics**
- **Shannon entropy analysis** for content diversity
- **Statistical outlier detection** for manipulation
- **Viewpoint distribution tracking** for political bias
- **Creator concentration metrics** for platform favoritism
- **Engagement pattern analysis** for clickbait detection

## 🛠️ Technical Architecture

```
TikTok Algorithm Auditor/
├── Scraping/
│   ├── demo_data_generator.py     # Advanced bias simulation
│   └── tiktok_scraper.py         # Real scraping (when possible)
├── Analysis/
│   ├── bias_detector.py          # Multi-dimensional bias detection
│   ├── topic_clustering.py       # Content categorization
│   └── diversity_metrics.py      # Algorithm fairness metrics
├── Dashboard/
│   └── streamlit_dashboard.py    # Interactive visualization
├── Docs/
│   ├── PRD.md                    # Product requirements
│   └── Advanced_Bias_Simulation.md  # Bias simulation guide
└── tiktok_data.db               # SQLite database
```

## 🚀 Quick Start

### 1. **Generate Synthetic Data**
```bash
python3 Scraping/demo_data_generator.py
```
**Output**: 350 videos with embedded bias patterns across 7 days

### 2. **Analyze for Algorithmic Bias**
```bash
python3 Analysis/bias_detector.py
```
**Output**: Comprehensive bias detection report with severity ratings

### 3. **Launch Interactive Dashboard**
```bash
streamlit run Dashboard/streamlit_dashboard.py
```
**Output**: Real-time visualization of algorithm patterns and bias metrics

## 📊 Example Results

### Bias Detection Summary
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

### Detailed Metrics
- **Clickbait Rate**: 92.9% (🔴 High severity)
- **Top Creator Share**: 8.6% (🟡 Medium concentration)
- **Artificial Boost Rate**: 5.4% (🟡 Manipulation detected)
- **Political Echo Chamber**: 50% right-leaning (⚪ Within normal range)

## 🎓 Educational Value

This project demonstrates:

### **Algorithm Auditing Techniques**
- **Statistical bias detection** using entropy and concentration metrics
- **Pattern recognition** for clickbait and manipulation
- **Temporal analysis** of algorithm behavior changes
- **Threshold setting** for defining significant bias

### **Responsible AI Principles**
- **Algorithmic fairness** measurement and evaluation
- **Bias awareness** across multiple dimensions
- **Systematic auditing** methodologies
- **Real-world application** of fairness metrics

### **Data Science Skills**
- **Synthetic data generation** for testing and research
- **Multi-dimensional analysis** of complex systems
- **Interactive visualization** of algorithm behavior
- **Statistical modeling** of bias patterns

## 🔬 Research Applications

### **Academic Research**
- Study recommendation algorithm behavior patterns
- Develop new bias detection methodologies  
- Test algorithmic fairness interventions
- Create educational datasets for teaching

### **Industry Applications**
- Audit internal recommendation systems
- Develop bias monitoring dashboards
- Test algorithm changes for fairness impact
- Create compliance reporting tools

## 📋 Technical Requirements

- **Python 3.8+**
- **SQLite** (included with Python)
- **Key Libraries**: pandas, numpy, streamlit, scikit-learn
- **Optional**: playwright (for real scraping when available)

## 🎯 Future Roadmap

### **Phase 2: Enhanced Bias Detection**
- **Demographic bias** simulation (age, gender targeting)
- **Geographic bias** patterns (regional content preferences)  
- **Advertiser influence** modeling (promoted content bias)
- **A/B testing effects** (different algorithms for different users)

### **Phase 3: Real-World Integration**
- **API-based data collection** (when available)
- **Multi-platform support** (YouTube, Instagram, Twitter)
- **Real-time monitoring** dashboards
- **Automated bias alerting** systems

## 🤝 Contributing

We welcome contributions in:
- **New bias detection algorithms**
- **Additional simulation dimensions**
- **Dashboard enhancements**
- **Documentation improvements**
- **Real-world validation studies**

## 📚 References

This project draws inspiration from academic research on:
- **Algorithmic bias detection** (see References in [BiasOnDemand](https://github.com/rcrupiISP/BiasOnDemand))
- **Recommendation system fairness** (see [ml-sim](https://github.com/ml4sts/ml-sim))
- **Social media algorithm auditing** methodologies
- **Responsible AI** and algorithmic accountability frameworks

## 📜 License

MIT License - Feel free to use this for educational, research, or commercial purposes.

---

**🎯 This project bridges the gap between academic research on algorithmic bias and practical tools for auditing real-world recommendation systems.** # TikTok-Algorithm-Auditor