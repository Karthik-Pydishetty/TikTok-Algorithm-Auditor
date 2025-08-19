# TikTok Algorithm Auditor - Product Requirements Document (PRD)

**Project Title:** TikTok Algorithm Auditor  
**Owner:** Karthik pydishetty 
**Created On:** August 5, 2025

---

## 1. Problem Statement

Social media platforms like TikTok use opaque recommendation algorithms that can reinforce echo chambers, promote biased content, and affect user behavior without transparency. Users currently have no way to track or understand what influences their “For You” feed.

---

## 2. Objective

To build a system that scrapes TikTok’s recommended content over time, clusters it by topic, tracks shifts and diversity, and visualizes algorithmic behavior to uncover potential bias or manipulation in TikTok’s recommendation engine.

---

## 3. Key Features

### 3.1 Scraper (Data Ingestion)
- Use `playwright` to simulate TikTok browsing and scrape the "For You Page" (FYP)
- Collect metadata for each recommended video:
  - Title / Description
  - Username / Channel
  - View count / Like count / Share count
  - Hashtags
  - Sound info
  - Publish time
  - Timestamp of recommendation
- Scrape at a set interval (e.g., every 10 minutes)

### 3.2 Data Storage
- Save each scrape in SQLite (one row per video, with session timestamp)
- Normalize fields (lowercase, remove emojis, tokenize hashtags, etc.)

### 3.3 Topic Clustering (NLP)
- Use `BERTopic` or `LDA` for unsupervised topic modeling
- Group videos into 5–10 human-interpretable clusters:
  - Fitness
  - Tech
  - Humor
  - Pop Culture
  - News, etc.
- Assign a topic label to each video

### 3.4 Trend & Bias Detection
- Track over time:
  - Topic distribution (e.g., % of feed is politics vs entertainment)
  - Content diversity using Shannon entropy
  - Repetition of creators/videos/topics (filter bubble score)
  - Clickbait score based on extreme or emotional language in titles

### 3.5 Dashboard (Visualization)
- Streamlit app with:
  - Pie chart of topic distribution
  - Line chart of topic drift over time
  - Flags for low diversity or repetition
  - Table of top videos/channels/tags/sounds
  - Filters for time range and topic

---

## 4. Use Cases

| User              | Goal                                                                 |
|------------------|----------------------------------------------------------------------|
| Portfolio Reviewer | Assess candidate’s ability to audit AI/ML systems                   |
| AI Researcher     | Analyze how recommendation engines behave in the wild               |
| Regular User      | Understand what kind of content TikTok is pushing over time         |
| Responsible AI Org| Detect early signs of algorithmic manipulation or filter bubbles    |

---

## 5. Tech Stack

| Layer               | Tool/Library                         |
|---------------------|--------------------------------------|
| Scraping            | `playwright`                         |
| Storage             | `SQLite`                             |
| Topic Modeling      | `BERTopic`, `spaCy`, `LDA`           |
| Data Processing     | `pandas`, `numpy`                    |
| Diversity Metrics   | Custom entropy, repetition analysis  |
| Dashboard           | `Streamlit`                          |
| Scheduling          | `cron`, `apscheduler`, or manual     |

---

## 6. Timeline

| Day | Task                                              |
|-----|---------------------------------------------------|
| 1   | Set up project structure, select scraping strategy |
| 2   | Build basic `playwright` scraper                   |
| 3   | Store results in SQLite with timestamp             |
| 4   | Clean and normalize metadata                       |
| 5   | Apply BERTopic and label clusters                  |
| 6   | Build basic Streamlit dashboard                    |
| 7   | Add historical logging (schedule with cron)        |
| 8   | Implement bias detection and diversity metrics     |
| 9   | Polish dashboard + write documentation             |
| 10  | Record demo (optional), push to GitHub             |

---

## 7. Deliverables
- `scraper.py` using Playwright
- `topics.py` for clustering logic
- SQLite database with scrape logs
- Streamlit dashboard in `dashboard.py`
- README with clear explanation of ethics, features, and tech
- (Optional) GitHub Actions or script to schedule scraping

---

## 8. Stretch Goals (Post-MVP)
- Add language sentiment analysis
- Compare multiple accounts or user profiles
- Integrate Telegram/Slack alerts when content bias is detected
- Deploy as public demo with dummy data

---
