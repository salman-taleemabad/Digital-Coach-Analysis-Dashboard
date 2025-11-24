# Classroom Observation Analyzer

A comprehensive Streamlit application for analyzing classroom observations with Human vs AI score comparison.

## Key Features

### 🔍 Intuitive Navigation
- **Smart Search**: Search observations by teacher name or school
- **Easy Selection**: Dropdown selector showing teacher, school, and agreement percentage
- **Quick Preview**: See agreement percentage before diving into details

### 📊 Comprehensive Analysis
- **Human vs AI Comparison**: Side-by-side comparison of scores for all sections (B, C, D)
- **Accuracy Metrics**: Calculate agreement percentage between human and AI evaluations
- **Visual Indicators**: Color-coded matches and mismatches for easy identification
- **Progress Tracking**: Visual progress bars for section-wise agreement

### 📝 Detailed Evidence & Feedback
- **Evidence by Indicator**: Detailed reasoning, strengths, and improvement suggestions
- **Multilingual Feedback**: View feedback in both English and Urdu
- **Quote References**: Direct quotes from observations supporting scores
- **Structured Display**: Organized tabs for easy navigation through indicators

### 📈 Analytics Dashboard
- **Overall Statistics**: Total observations, average agreement, high-agreement count
- **Distribution Charts**: Histogram of agreement percentages across all observations
- **Section-wise Analysis**: Box plots comparing agreement across sections B, C, D
- **Trend Insights**: Identify patterns in human-AI agreement

### 🎯 Teaching Metrics
- **Question Analysis**: Total questions, open-ended vs closed-ended breakdown
- **Talk Distribution**: Student vs teacher talk percentages with pie chart visualization
- **Time Allocation**: Group work and independent work time tracking
- **Lesson Duration**: Total time spent on the lesson

## Installation

1. Ensure Python 3.8+ is installed

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the application:
```bash
streamlit run classroom_observation_analyzer.py
```

2. Upload your JSON file through the sidebar

3. **Navigate Observations**:
   - Use the search box to filter by teacher or school name
   - Select an observation from the dropdown (shows agreement percentage)
   - Switch between "Single Observation" and "Analytics Dashboard" views

4. **Explore Single Observations**:
   - **Overview Tab**: Quick summary with overall agreement score
   - **Metrics Tab**: Teaching metrics and visualizations
   - **Section B, C, D Tabs**: Detailed score comparisons with evidence

5. **View Analytics**:
   - Overall statistics across all observations
   - Distribution of human-AI agreement
   - Section-wise comparison analysis

## Data Structure

The application expects JSON data with both `human_results` and `ai_results`:

```json
[
  {
    "id": "observation-id",
    "teacher_name": "Teacher Name",
    "school_name": "School Name",
    "region": "Region",
    "status": "completed",
    "created_at": "2025-11-20T10:10:28.141Z",
    "audio_url": "url-to-audio",
    "human_results": {
      "section_b": {
        "scores": { "B1": "YES", "B2": "PARTIAL", ... }
      },
      "section_c": {
        "scores": { "C1": "YES", "C2": "NO", ... }
      },
      "section_d": {
        "scores": { "D1": "PARTIAL", ... }
      }
    },
    "ai_results": {
      "metrics": {
        "total_questions": 32,
        "open_ended_questions": 5,
        "closed_ended_questions": 27,
        "student_talk_percentage": 15,
        "teacher_talk_percentage": 85
      },
      "section_b": {
        "scores": { "B1": "PARTIAL", "B2": "NO", ... },
        "evidence": {
          "B1": {
            "score": "PARTIAL",
            "reasoning": "...",
            "strength": "...",
            "improvement": "...",
            "evidence_quotes": ["quote1", "quote2"]
          }
        },
        "feedback": {
          "english": "...",
          "urdu": "..."
        }
      }
    }
  }
]
```

## Understanding the Scores

### Score Types
- **YES**: Indicator fully met
- **PARTIAL**: Indicator partially met
- **NO**: Indicator not met

### Agreement Calculation
- **Match**: Human and AI scores are identical (✓)
- **Mismatch**: Human and AI scores differ (✗)
- **Agreement %**: (Matches / Total Indicators) × 100

### Color Coding
- 🟢 **Green**: Matches between human and AI scores
- 🔴 **Red**: Mismatches between human and AI scores
- 📊 **Progress Bars**: Visual representation of section-wise agreement

## Key Benefits

1. **Quick Insights**: See overall agreement at a glance
2. **Detailed Analysis**: Drill down into specific indicators
3. **Evidence-Based**: Review reasoning and quotes for each score
4. **Multilingual**: Support for English and Urdu feedback
5. **Visual**: Charts and color coding for easy understanding
6. **Actionable**: Improvement suggestions for each indicator

## Requirements

- streamlit >= 1.28.0
- pandas >= 2.0.0
- plotly >= 5.17.0

## Sample Dataset

The application has been tested with the included `observations (1).json` file containing 17 classroom observations across multiple schools and teachers.

## Tips for Best Use

1. **Start with Analytics**: Get an overview of all observations first
2. **Filter Strategically**: Use search to focus on specific teachers/schools
3. **Compare Sections**: Look for patterns in agreement across sections
4. **Review Evidence**: Check detailed evidence for mismatches to understand differences
5. **Use Feedback**: Read improvement suggestions to understand teaching quality

## Support

For issues or questions, please refer to the Streamlit documentation or contact your administrator.
