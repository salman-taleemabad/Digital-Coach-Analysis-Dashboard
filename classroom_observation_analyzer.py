import streamlit as st
import json
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Classroom Observation Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .score-yes {
        background-color: #d4edda;
        color: #155724;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .score-no {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .score-partial {
        background-color: #fff3cd;
        color: #856404;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

def load_json_data(uploaded_file):
    """Load and parse JSON data from uploaded file"""
    try:
        if uploaded_file is not None:
            data = json.load(uploaded_file)
            return data
        return None
    except Exception as e:
        st.error(f"Error loading JSON file: {str(e)}")
        return None

def get_observation_summary(observations):
    """Generate summary statistics for all observations"""
    total = len(observations)
    completed = sum(1 for obs in observations if obs.get('status') == 'completed')

    return {
        'total': total,
        'completed': completed,
        'pending': total - completed
    }

def extract_metrics(observation):
    """Extract metrics from an observation"""
    if 'ai_results' not in observation or 'metrics' not in observation['ai_results']:
        return None
    return observation['ai_results']['metrics']

def extract_section_scores(observation, section='section_b'):
    """Extract section scores from an observation"""
    if 'ai_results' not in observation or section not in observation['ai_results']:
        return None
    return observation['ai_results'][section].get('scores', {})

def format_score(score):
    """Format score with colored styling"""
    if score == 'YES':
        return '<span class="score-yes">YES</span>'
    elif score == 'NO':
        return '<span class="score-no">NO</span>'
    elif score == 'PARTIAL':
        return '<span class="score-partial">PARTIAL</span>'
    return score

def display_observation_card(observation, index):
    """Display a single observation as a card"""
    with st.expander(f"Observation #{index + 1} - {observation.get('id', 'N/A')[:8]}...", expanded=False):
        col1, col2, col3 = st.columns(3)

        with col1:
            st.write("**Status:**", observation.get('status', 'N/A'))
            st.write("**Created:**", observation.get('created_at', 'N/A')[:10])

        with col2:
            if observation.get('completed_at'):
                st.write("**Completed:**", observation['completed_at'][:10])

        with col3:
            if observation.get('audio_url'):
                st.markdown(f"[🎧 Audio Recording]({observation['audio_url']})")

        # Display metrics
        metrics = extract_metrics(observation)
        if metrics:
            st.subheader("📊 Teaching Metrics")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Questions", metrics.get('total_questions', 0))
                st.metric("Open-Ended", metrics.get('open_ended_questions', 0))

            with col2:
                st.metric("Closed-Ended", metrics.get('closed_ended_questions', 0))
                st.metric("Duration (min)", metrics.get('total_duration_minutes', 0))

            with col3:
                st.metric("Student Talk %", f"{metrics.get('student_talk_percentage', 0)}%")
                st.metric("Teacher Talk %", f"{metrics.get('teacher_talk_percentage', 0)}%")

            with col4:
                st.metric("Group Work Time", metrics.get('group_work_time', 0))
                st.metric("Independent Work", metrics.get('independent_work_time', 0))

        # Display Section B Scores
        if 'ai_results' in observation and 'section_b' in observation['ai_results']:
            st.subheader("📝 Section B: Teaching Indicators")
            section_b = observation['ai_results']['section_b']
            scores = section_b.get('scores', {})

            # Create a DataFrame for better display
            score_data = []
            for indicator, score in scores.items():
                details = section_b.get('evidence', {}).get(indicator, {})
                score_data.append({
                    'Indicator': indicator,
                    'Score': score,
                    'Title': details.get('indicator', 'N/A') if isinstance(details, dict) else 'N/A'
                })

            if score_data:
                df_scores = pd.DataFrame(score_data)
                st.dataframe(df_scores, use_container_width=True)

        # Display Section C Scores
        if 'ai_results' in observation and 'section_c' in observation['ai_results']:
            st.subheader("📝 Section C: Additional Indicators")
            section_c = observation['ai_results']['section_c']
            scores = section_c.get('scores', {})

            score_data = []
            for indicator, score in scores.items():
                score_data.append({
                    'Indicator': indicator,
                    'Score': score
                })

            if score_data:
                df_scores = pd.DataFrame(score_data)
                st.dataframe(df_scores, use_container_width=True)

        # Display feedback
        if 'ai_results' in observation and 'section_b' in observation['ai_results']:
            feedback = observation['ai_results']['section_b'].get('feedback', {})

            if feedback:
                st.subheader("💬 Feedback")

                tab1, tab2 = st.tabs(["English Feedback", "Urdu Feedback"])

                with tab1:
                    if 'english' in feedback:
                        st.markdown(feedback['english'])

                with tab2:
                    if 'urdu' in feedback:
                        st.markdown(feedback['urdu'], unsafe_allow_html=True)

def create_visualizations(observations):
    """Create visualizations for all observations"""
    st.header("📈 Data Visualizations")

    # Extract all metrics
    all_metrics = []
    for obs in observations:
        metrics = extract_metrics(obs)
        if metrics:
            all_metrics.append(metrics)

    if not all_metrics:
        st.warning("No metrics available for visualization")
        return

    # 1. Talk Percentage Distribution
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Student vs Teacher Talk Percentage")
        talk_data = pd.DataFrame([
            {
                'Type': 'Student Talk',
                'Percentage': m.get('student_talk_percentage', 0)
            } for m in all_metrics
        ] + [
            {
                'Type': 'Teacher Talk',
                'Percentage': m.get('teacher_talk_percentage', 0)
            } for m in all_metrics
        ])

        fig = px.box(talk_data, x='Type', y='Percentage', color='Type',
                     title="Distribution of Talk Percentages")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Question Types Distribution")
        question_data = pd.DataFrame([
            {
                'Type': 'Open-Ended',
                'Count': m.get('open_ended_questions', 0)
            } for m in all_metrics
        ] + [
            {
                'Type': 'Closed-Ended',
                'Count': m.get('closed_ended_questions', 0)
            } for m in all_metrics
        ])

        fig = px.box(question_data, x='Type', y='Count', color='Type',
                     title="Distribution of Question Types")
        st.plotly_chart(fig, use_container_width=True)

    # 2. Section B Scores Distribution
    st.subheader("Section B Scores Distribution")

    all_scores = []
    for obs in observations:
        scores = extract_section_scores(obs, 'section_b')
        if scores:
            for indicator, score in scores.items():
                all_scores.append({
                    'Indicator': indicator,
                    'Score': score
                })

    if all_scores:
        df_all_scores = pd.DataFrame(all_scores)
        score_counts = df_all_scores.groupby(['Indicator', 'Score']).size().reset_index(name='Count')

        fig = px.bar(score_counts, x='Indicator', y='Count', color='Score',
                     title="Score Distribution Across Indicators",
                     color_discrete_map={'YES': 'green', 'PARTIAL': 'yellow', 'NO': 'red'})
        st.plotly_chart(fig, use_container_width=True)

    # 3. Average Total Questions per Observation
    st.subheader("Total Questions Per Observation")
    question_totals = [m.get('total_questions', 0) for m in all_metrics]

    fig = px.histogram(question_totals, nbins=20,
                      title="Distribution of Total Questions Asked",
                      labels={'value': 'Total Questions', 'count': 'Number of Observations'})
    st.plotly_chart(fig, use_container_width=True)

def main():
    st.markdown('<h1 class="main-header">🎓 Classroom Observation Analyzer</h1>', unsafe_allow_html=True)

    # Sidebar for file upload
    with st.sidebar:
        st.header("📁 Upload Data")
        uploaded_file = st.file_uploader("Upload JSON File", type=['json'])

        st.markdown("---")
        st.markdown("""
        ### About This App
        This application analyzes classroom observations from JSON data.

        **Features:**
        - Upload and parse JSON observation files
        - View detailed metrics for each observation
        - Analyze teaching indicators (Section B & C)
        - View feedback in English and Urdu
        - Visualize data across all observations
        """)

    # Main content area
    if uploaded_file is None:
        st.info("👆 Please upload a JSON file from the sidebar to begin analysis")

        # Show sample data structure
        with st.expander("📋 Expected JSON Structure"):
            st.code("""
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
        "teacher_talk_percentage": 85,
        ...
      },
      "section_b": {
        "scores": { "B1": "PARTIAL", "B2": "NO", ... },
        "evidence": { ... },
        "feedback": { "english": "...", "urdu": "..." }
      },
      "section_c": {
        "scores": { "C1": "YES", "C2": "YES", ... }
      }
    }
  }
]
            """, language="json")

    else:
        # Load data
        observations = load_json_data(uploaded_file)

        if observations:
            # Display summary
            summary = get_observation_summary(observations)

            st.header("📊 Summary Statistics")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Observations", summary['total'])
            with col2:
                st.metric("Completed", summary['completed'])
            with col3:
                st.metric("Pending", summary['pending'])

            st.markdown("---")

            # Create tabs for different views
            tab1, tab2, tab3 = st.tabs(["📋 All Observations", "📈 Visualizations", "🔍 Search & Filter"])

            with tab1:
                st.header("All Observations")
                for idx, obs in enumerate(observations):
                    display_observation_card(obs, idx)

            with tab2:
                create_visualizations(observations)

            with tab3:
                st.header("Search and Filter Observations")

                # Filter by status
                col1, col2 = st.columns(2)

                with col1:
                    status_filter = st.selectbox("Filter by Status",
                                                 ["All", "completed", "pending"])

                with col2:
                    # Filter by score in Section B
                    score_filter = st.selectbox("Filter by Section B Score",
                                               ["All", "YES", "PARTIAL", "NO"])

                # Apply filters
                filtered_obs = observations

                if status_filter != "All":
                    filtered_obs = [obs for obs in filtered_obs
                                   if obs.get('status') == status_filter]

                if score_filter != "All":
                    filtered_obs = [obs for obs in filtered_obs
                                   if any(score == score_filter
                                         for score in extract_section_scores(obs, 'section_b').values())
                                   if extract_section_scores(obs, 'section_b')]

                st.write(f"Found {len(filtered_obs)} observations")

                for idx, obs in enumerate(filtered_obs):
                    display_observation_card(obs, idx)

if __name__ == "__main__":
    main()
