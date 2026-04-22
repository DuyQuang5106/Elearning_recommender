# E-Learning Course Recommender

Intelligent course recommendation system using **Kansei Engineering** and **Context Matching Algorithm**, based on student profile and emotional aspirations.

## Requirements

- Python 3.10+
- `aiosqlite`

## Installation

```bash
git clone <repo-url>
cd Elearning_recommender
pip install aiosqlite
python main.py
```

The database is created and seeded automatically on first run.

## Usage

```
1. Student Portal   — register, take competency test, complete aspiration survey, get recommendations
2. Admin Portal     — add/assess courses, configure weights and threshold
```

## How It Works

1. **Student** fills in a profile, takes a competency test, and completes a Kansei aspiration survey (9 ICT criteria)
2. **Admin** adds courses and rates them using the same survey
3. The system computes a **resultant value (rv)** for each student–course pair using weighted partial matching
4. Courses with `rv ≥ threshold` (default 0.5) are recommended, ranked by score
