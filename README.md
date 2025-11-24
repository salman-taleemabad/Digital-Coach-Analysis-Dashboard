# Classroom Observation Analyzer

A Streamlit application for analyzing classroom observations from JSON data files.

## Features

- **File Upload**: Upload JSON files containing classroom observation data
- **Detailed Metrics**: View comprehensive teaching metrics for each observation
  - Total questions asked (open-ended vs closed-ended)
  - Student and teacher talk percentages
  - Group work and independent work time
- **Teaching Indicators**: Analyze Section B and Section C scores
- **Multilingual Feedback**: View feedback in both English and Urdu
- **Data Visualizations**: Interactive charts and graphs
  - Talk percentage distributions
  - Question types analysis
  - Score distributions across indicators
- **Search & Filter**: Filter observations by status and scores

## Installation

1. Make sure you have Python 3.8 or higher installed

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the Streamlit application:
```bash
streamlit run classroom_observation_analyzer.py
```

2. The application will open in your default web browser

3. Upload your JSON file using the file uploader in the sidebar

4. Explore the different tabs:
   - **All Observations**: View detailed information for each observation
   - **Visualizations**: See charts and graphs summarizing the data
   - **Search & Filter**: Filter observations by status and scores

## JSON Data Structure

The application expects JSON data in the following format:

```json
[
  {
    "id": "observation-id",
    "status": "completed",
    "created_at": "2025-11-20T10:10:28.141Z",
    "completed_at": "2025-11-20T10:14:31.517Z",
    "audio_url": "url-to-audio",
    "ai_results": {
      "metrics": {
        "total_questions": 32,
        "open_ended_questions": 5,
        "closed_ended_questions": 27,
        "student_talk_percentage": 15,
        "teacher_talk_percentage": 85
      },
      "section_b": {
        "scores": { "B1": "PARTIAL", "B2": "NO" },
        "evidence": {},
        "feedback": { "english": "...", "urdu": "..." }
      },
      "section_c": {
        "scores": { "C1": "YES", "C2": "YES" }
      }
    }
  }
]
```

## Requirements

- streamlit >= 1.28.0
- pandas >= 2.0.0
- plotly >= 5.17.0

## Sample File

The application works with the included `observations (1).json` file as a sample dataset.
