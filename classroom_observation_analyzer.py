import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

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
        margin-bottom: 1rem;
    }
    .observation-card {
        background-color: #f8f9fa;
        padding: 0.5rem;
        border-radius: 0.5rem;
        margin: 0.25rem 0;
        cursor: pointer;
    }
    .observation-card:hover {
        background-color: #e9ecef;
    }
    .score-match {
        background-color: #28a745;
        color: #ffffff;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .score-mismatch {
        background-color: #dc3545;
        color: #ffffff;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .score-yes {
        background-color: #28a745;
        color: #ffffff;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .score-no {
        background-color: #dc3545;
        color: #ffffff;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .score-partial {
        background-color: #ffc107;
        color: #000000;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .metric-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    /* Better table styling */
    .stDataFrame {
        font-size: 14px;
    }
    .stDataFrame td {
        font-weight: 500;
    }
    .stDataFrame th {
        background-color: #f0f2f6;
        color: #000000;
        font-weight: bold;
        font-size: 15px;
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

def calculate_agreement(human_scores, ai_scores):
    """Calculate agreement percentage between human and AI scores"""
    if not human_scores or not ai_scores:
        return 0, 0, 0

    total = len(human_scores)
    matches = sum(1 for key in human_scores if human_scores.get(key) == ai_scores.get(key))
    mismatches = total - matches
    agreement_pct = (matches / total * 100) if total > 0 else 0

    return matches, mismatches, agreement_pct

def get_all_sections_agreement(observation):
    """Calculate agreement across all sections"""
    total_matches = 0
    total_indicators = 0

    # Check if human_results exists and is not None
    human_results = observation.get('human_results')
    if not human_results:
        return 0, 0, 0

    for section in ['section_b', 'section_c', 'section_d']:
        if section in human_results:
            human_scores = human_results[section].get('scores', {})
            ai_scores = observation.get('ai_results', {}).get(section, {}).get('scores', {})

            if human_scores and ai_scores:
                matches = sum(1 for key in human_scores if human_scores.get(key) == ai_scores.get(key))
                total_matches += matches
                total_indicators += len(human_scores)

    overall_agreement = (total_matches / total_indicators * 100) if total_indicators > 0 else 0
    return overall_agreement, total_matches, total_indicators

def display_observation_selector(observations):
    """Display observation selector in sidebar"""
    st.sidebar.header("📋 Select Observation")

    # Search and filter
    search_query = st.sidebar.text_input("🔍 Search by FDE ID/Teacher/School", "")

    # Filter observations
    filtered_obs = observations
    if search_query:
        filtered_obs = [
            obs for obs in observations
            if search_query.lower() in obs.get('teacher_name', '').lower() or
               search_query.lower() in obs.get('school_name', '').lower() or
               search_query.lower() in str(obs.get('fde_lesson_plan_id', '')).lower()
        ]

    st.sidebar.write(f"Showing {len(filtered_obs)} of {len(observations)} observations")

    # Create selection list
    observation_options = []
    for idx, obs in enumerate(filtered_obs):
        fde_id = obs.get('fde_lesson_plan_id', 'N/A')
        teacher = obs.get('teacher_name', 'Unknown')
        school = obs.get('school_name', 'Unknown')
        agreement, _, _ = get_all_sections_agreement(obs)
        observation_options.append(f"{idx + 1}. FDE-{fde_id} | {teacher} | {school} | {agreement:.0f}% match")

    if observation_options:
        selected_idx = st.sidebar.selectbox(
            "Choose observation:",
            range(len(filtered_obs)),
            format_func=lambda x: observation_options[x]
        )
        return filtered_obs[selected_idx], selected_idx

    return None, None

def display_score_comparison_table(human_scores, ai_scores, section_name, indicator_details=None):
    """Display a comparison table for human vs AI scores"""
    if not human_scores or not ai_scores:
        st.warning(f"No scores available for {section_name}")
        return

    comparison_data = []
    for indicator in sorted(human_scores.keys()):
        human_score = human_scores.get(indicator, 'N/A')
        ai_score = ai_scores.get(indicator, 'N/A')
        match = "✓" if human_score == ai_score else "✗"

        # Get indicator title if available
        title = "N/A"
        if indicator_details and indicator in indicator_details:
            title = indicator_details[indicator].get('indicator', 'N/A')

        comparison_data.append({
            'Indicator': indicator,
            'Title': title,
            'Human Score': human_score,
            'AI Score': ai_score,
            'Match': match
        })

    df = pd.DataFrame(comparison_data)

    # Style the dataframe with better visibility
    def highlight_match(row):
        if row['Match'] == '✓':
            return [
                'background-color: #d4edda; color: #000000; font-weight: bold',  # Indicator
                'background-color: #d4edda; color: #1d4e33; font-weight: normal',  # Title
                'background-color: #d4edda; color: #155724; font-weight: bold',  # Human Score
                'background-color: #d4edda; color: #155724; font-weight: bold',  # AI Score
                'background-color: #d4edda; color: #155724; font-weight: bold; font-size: 18px'  # Match
            ]
        else:
            return [
                'background-color: #f8d7da; color: #000000; font-weight: bold',  # Indicator
                'background-color: #f8d7da; color: #721c24; font-weight: normal',  # Title
                'background-color: #f8d7da; color: #721c24; font-weight: bold',  # Human Score
                'background-color: #f8d7da; color: #721c24; font-weight: bold',  # AI Score
                'background-color: #f8d7da; color: #721c24; font-weight: bold; font-size: 18px'  # Match
            ]

    styled_df = df.style.apply(highlight_match, axis=1)
    st.dataframe(styled_df, width='stretch', hide_index=True, height=400)

    # Calculate and display agreement
    matches, mismatches, agreement_pct = calculate_agreement(human_scores, ai_scores)

    col1, col2, col3 = st.columns(3)
    col1.metric("✓ Matches", matches)
    col2.metric("✗ Mismatches", mismatches)
    col3.metric("Agreement", f"{agreement_pct:.1f}%")

def display_evidence_only(observation, section_name):
    """Display evidence only for a section (without feedback)"""
    ai_results = observation.get('ai_results', {})
    section_data = ai_results.get(section_name, {})

    if not section_data:
        return

    evidence = section_data.get('evidence', {})

    # Display evidence in tabs
    if evidence:
        st.subheader("📑 Detailed Evidence")

        indicator_tabs = st.tabs([f"{ind}" for ind in sorted(evidence.keys())])

        for idx, indicator in enumerate(sorted(evidence.keys())):
            with indicator_tabs[idx]:
                ind_evidence = evidence[indicator]

                if isinstance(ind_evidence, dict):
                    col1, col2 = st.columns([1, 3])

                    with col1:
                        st.write("**Score:**", ind_evidence.get('score', 'N/A'))
                        st.write("**Indicator:**", ind_evidence.get('indicator', 'N/A'))

                    with col2:
                        if ind_evidence.get('reasoning'):
                            st.write("**Reasoning:**")
                            st.info(ind_evidence['reasoning'])

                        if ind_evidence.get('strength'):
                            st.write("**Strengths:**")
                            st.success(ind_evidence['strength'])

                        if ind_evidence.get('improvement'):
                            st.write("**Improvement Suggestions:**")
                            st.warning(ind_evidence['improvement'])

                        if ind_evidence.get('evidence_quotes'):
                            st.write("**Evidence Quotes:**")
                            for quote in ind_evidence['evidence_quotes']:
                                st.markdown(f"> {quote}")

def display_feedback(observation):
    """Display feedback from Section B in English and Urdu"""
    ai_results = observation.get('ai_results', {})
    section_b_data = ai_results.get('section_b', {})
    feedback = section_b_data.get('feedback', {})

    if not feedback:
        st.info("No feedback available for this observation")
        return

    st.header("💬 Teacher Feedback")
    st.markdown("Detailed feedback and improvement suggestions based on the classroom observation.")

    st.markdown("---")

    tab1, tab2 = st.tabs(["📘 English Feedback", "📗 Urdu Feedback | اردو رائے"])

    with tab1:
        if 'english' in feedback:
            st.markdown(feedback['english'])
        else:
            st.info("English feedback not available")

    with tab2:
        if 'urdu' in feedback:
            st.markdown(feedback['urdu'], unsafe_allow_html=True)
        else:
            st.info("اردو میں رائے دستیاب نہیں ہے")

def display_metrics(observation):
    """Display teaching metrics"""
    metrics = observation.get('ai_results', {}).get('metrics', {})

    if not metrics:
        return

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

    # Visualize talk percentages
    if metrics.get('student_talk_percentage') or metrics.get('teacher_talk_percentage'):
        fig = go.Figure(data=[go.Pie(
            labels=['Student Talk', 'Teacher Talk'],
            values=[metrics.get('student_talk_percentage', 0),
                   metrics.get('teacher_talk_percentage', 0)],
            marker_colors=['#3498db', '#e74c3c'],
            hole=.4
        )])
        fig.update_layout(
            title="Talk Distribution",
            height=300,
            showlegend=True
        )
        st.plotly_chart(fig, width='stretch')

def display_observation_detail(observation, idx):
    """Display detailed view of a single observation"""

    # Header with metadata
    fde_id = observation.get('fde_lesson_plan_id', 'N/A')
    st.markdown(f'<h2 class="main-header">Observation #{idx + 1} - FDE Lesson Plan: {fde_id}</h2>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.info(f"**Teacher:** {observation.get('teacher_name', 'N/A')}")

    with col2:
        st.info(f"**School:** {observation.get('school_name', 'N/A')}")

    with col3:
        st.info(f"**Region:** {observation.get('region', 'N/A')}")

    with col4:
        st.info(f"**Status:** {observation.get('status', 'N/A')}")

    # Overall Agreement Score
    overall_agreement, total_matches, total_indicators = get_all_sections_agreement(observation)

    st.markdown(f"""
    <div class="metric-box">
        <h1>{overall_agreement:.1f}%</h1>
        <p>Overall Agreement (Human vs AI)</p>
        <p>{total_matches} matches out of {total_indicators} indicators</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Tabs for different sections
    tab_overview, tab_metrics, tab_section_b, tab_section_c, tab_section_d, tab_feedback = st.tabs([
        "🏠 Overview",
        "📊 Metrics",
        "📝 Section B",
        "📝 Section C",
        "📝 Section D",
        "💬 Feedback"
    ])

    with tab_overview:
        st.header("Quick Overview")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Observation Details")
            st.write(f"**ID:** {observation.get('id', 'N/A')}")
            st.write(f"**Created:** {observation.get('created_at', 'N/A')[:19]}")
            st.write(f"**Completed:** {observation.get('completed_at', 'N/A')[:19]}")

            if observation.get('audio_url'):
                st.markdown(f"**[🎧 Listen to Audio Recording]({observation['audio_url']})**")

        with col2:
            st.subheader("Agreement Summary by Section")

            human_results = observation.get('human_results')
            if human_results:
                for section_name, section_label in [
                    ('section_b', 'Section B'),
                    ('section_c', 'Section C'),
                    ('section_d', 'Section D')
                ]:
                    if section_name in human_results:
                        human_scores = human_results[section_name].get('scores', {})
                        ai_scores = observation.get('ai_results', {}).get(section_name, {}).get('scores', {})

                        if human_scores and ai_scores:
                            matches, mismatches, agreement_pct = calculate_agreement(human_scores, ai_scores)

                            # Progress bar
                            st.write(f"**{section_label}:** {agreement_pct:.1f}% ({matches}/{len(human_scores)})")
                            st.progress(agreement_pct / 100)
            else:
                st.warning("No human evaluation data available for this observation")

    with tab_metrics:
        display_metrics(observation)

    with tab_section_b:
        st.header("Section B: Teaching Indicators")

        human_results = observation.get('human_results')
        if human_results and 'section_b' in human_results:
            human_scores = human_results['section_b'].get('scores', {})
            ai_scores = observation.get('ai_results', {}).get('section_b', {}).get('scores', {})
            indicator_details = observation.get('ai_results', {}).get('section_b', {}).get('indicator_details', {})

            display_score_comparison_table(human_scores, ai_scores, 'Section B', indicator_details)

            st.markdown("---")
            display_evidence_only(observation, 'section_b')
        else:
            st.warning("No Section B human evaluation data available")

    with tab_section_c:
        st.header("Section C: Additional Indicators")

        human_results = observation.get('human_results')
        if human_results and 'section_c' in human_results:
            human_scores = human_results['section_c'].get('scores', {})
            ai_scores = observation.get('ai_results', {}).get('section_c', {}).get('scores', {})
            indicator_details = observation.get('ai_results', {}).get('section_c', {}).get('indicator_details', {})

            display_score_comparison_table(human_scores, ai_scores, 'Section C', indicator_details)

            st.markdown("---")
            display_evidence_only(observation, 'section_c')
        else:
            st.warning("No Section C human evaluation data available")

    with tab_section_d:
        st.header("Section D: Additional Indicators")

        human_results = observation.get('human_results')
        if human_results and 'section_d' in human_results:
            human_scores = human_results['section_d'].get('scores', {})
            ai_scores = observation.get('ai_results', {}).get('section_d', {}).get('scores', {})
            indicator_details = observation.get('ai_results', {}).get('section_d', {}).get('indicator_details', {})

            display_score_comparison_table(human_scores, ai_scores, 'Section D', indicator_details)

            st.markdown("---")
            display_evidence_only(observation, 'section_d')
        else:
            st.warning("No Section D human evaluation data available")

    with tab_feedback:
        display_feedback(observation)

def display_analytics_dashboard(observations):
    """Display analytics across all observations"""
    st.header("📈 Analytics Dashboard")

    # Calculate overall statistics
    total_obs = len(observations)
    agreements = [get_all_sections_agreement(obs)[0] for obs in observations]
    avg_agreement = sum(agreements) / len(agreements) if agreements else 0

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Observations", total_obs)

    with col2:
        st.metric("Average Agreement", f"{avg_agreement:.1f}%")

    with col3:
        high_agreement = sum(1 for a in agreements if a >= 75)
        st.metric("High Agreement (≥75%)", f"{high_agreement}/{total_obs}")

    # Agreement distribution histogram
    st.subheader("Agreement Distribution")
    fig = px.histogram(
        x=agreements,
        nbins=20,
        title="Distribution of Human-AI Agreement Across Observations",
        labels={'x': 'Agreement Percentage', 'y': 'Number of Observations'},
        color_discrete_sequence=['#3498db']
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, width='stretch')

    # Section-wise agreement
    st.subheader("Section-wise Agreement Analysis")

    section_agreements = {'Section B': [], 'Section C': [], 'Section D': []}

    for obs in observations:
        human_results = obs.get('human_results')
        if not human_results:
            continue

        for section_name, section_label in [
            ('section_b', 'Section B'),
            ('section_c', 'Section C'),
            ('section_d', 'Section D')
        ]:
            if section_name in human_results:
                human_scores = human_results[section_name].get('scores', {})
                ai_scores = obs.get('ai_results', {}).get(section_name, {}).get('scores', {})

                if human_scores and ai_scores:
                    _, _, agreement_pct = calculate_agreement(human_scores, ai_scores)
                    section_agreements[section_label].append(agreement_pct)

    # Create box plot for section-wise comparison
    section_data = []
    for section, agreements in section_agreements.items():
        for agreement in agreements:
            section_data.append({'Section': section, 'Agreement %': agreement})

    if section_data:
        df_sections = pd.DataFrame(section_data)
        fig = px.box(
            df_sections,
            x='Section',
            y='Agreement %',
            color='Section',
            title="Agreement Distribution by Section"
        )
        st.plotly_chart(fig, width='stretch')

    # Indicator-wise accuracy analysis
    st.markdown("---")
    st.subheader("📊 Indicator-wise Accuracy Analysis")

    # Add explanation box
    with st.expander("ℹ️ Understanding the Accuracy Calculations", expanded=True):
        st.markdown("""
        ### How Accuracies are Calculated:

        **Indicator Accuracy** = (Number of times Human and AI agree on this indicator) ÷ (Total observations with this indicator) × 100

        **Example:** If B1 has 35 matches out of 50 observations:
        - Indicator B1 Accuracy = 35 ÷ 50 × 100 = **70.0%**

        **Section Average** = (Sum of all indicator accuracies in the section) ÷ (Number of indicators in that section)

        **Example for Section B (13 indicators):**
        - Section B Average = (70.0 + 70.0 + 58.0 + ... + 26.0) ÷ 13 = **58.5%**

        **Overall Accuracy (Weighted)** = (Total matches across all indicators) ÷ (Total comparisons across all indicators) × 100
        - This gives equal weight to each indicator comparison
        - Sections with more indicators have proportionally more influence

        **Overall Accuracy (Simple Average)** = (Section B Average + Section C Average + Section D Average) ÷ 3
        - This gives equal weight to each section regardless of indicator count
        """)

    # Calculate indicator-wise accuracy
    indicator_accuracy = {}

    for obs in observations:
        human_results = obs.get('human_results')
        if not human_results:
            continue

        for section_name in ['section_b', 'section_c', 'section_d']:
            if section_name in human_results:
                human_scores = human_results[section_name].get('scores', {})
                ai_scores = obs.get('ai_results', {}).get(section_name, {}).get('scores', {})

                if human_scores and ai_scores:
                    for indicator, human_score in human_scores.items():
                        ai_score = ai_scores.get(indicator)

                        if indicator not in indicator_accuracy:
                            indicator_accuracy[indicator] = {
                                'matches': 0,
                                'total': 0,
                                'section': section_name.replace('section_', '').upper()
                            }

                        indicator_accuracy[indicator]['total'] += 1
                        if human_score == ai_score:
                            indicator_accuracy[indicator]['matches'] += 1

    # Create DataFrame for indicator accuracy with natural sorting
    if indicator_accuracy:
        indicator_data = []
        for indicator, data in sorted(indicator_accuracy.items(), key=lambda x: natural_sort_key(x[0])):
            accuracy = (data['matches'] / data['total'] * 100) if data['total'] > 0 else 0
            indicator_data.append({
                'Indicator': indicator,
                'Section': f"Section {data['section']}",
                'Matches': data['matches'],
                'Total': data['total'],
                'Accuracy (%)': accuracy
            })

        df_indicators = pd.DataFrame(indicator_data)

        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs(["📊 Chart View", "📋 Table View", "📈 By Section"])

        with tab1:
            # Bar chart showing accuracy for all indicators
            fig = px.bar(
                df_indicators,
                x='Indicator',
                y='Accuracy (%)',
                color='Section',
                title="Indicator-wise Accuracy: Human vs AI Agreement",
                labels={'Accuracy (%)': 'Agreement Percentage'},
                text='Accuracy (%)',
                color_discrete_map={
                    'Section B': '#3498db',
                    'Section C': '#2ecc71',
                    'Section D': '#e74c3c'
                }
            )
            fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
            fig.update_layout(
                xaxis_title="Indicator",
                yaxis_title="Accuracy (%)",
                yaxis_range=[0, 105],
                showlegend=True
            )
            st.plotly_chart(fig, width='stretch')

            # Add interpretation with detailed calculations
            avg_indicator_accuracy = df_indicators['Accuracy (%)'].mean()
            best_indicator = df_indicators.loc[df_indicators['Accuracy (%)'].idxmax()]
            worst_indicator = df_indicators.loc[df_indicators['Accuracy (%)'].idxmin()]

            # Calculate section averages
            section_b_avg = df_indicators[df_indicators['Section'] == 'Section B']['Accuracy (%)'].mean()
            section_c_avg = df_indicators[df_indicators['Section'] == 'Section C']['Accuracy (%)'].mean()
            section_d_avg = df_indicators[df_indicators['Section'] == 'Section D']['Accuracy (%)'].mean()

            # Calculate overall accuracy (weighted)
            total_matches = df_indicators['Matches'].sum()
            total_comparisons = df_indicators['Total'].sum()
            overall_weighted = (total_matches / total_comparisons * 100) if total_comparisons > 0 else 0

            # Calculate overall accuracy (simple average of sections)
            overall_simple = (section_b_avg + section_c_avg + section_d_avg) / 3

            # Display metrics
            st.markdown("### 📈 Overall Accuracy Metrics")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                            color: white; padding: 1.5rem; border-radius: 0.5rem; text-align: center;'>
                    <h2 style='margin: 0; color: white;'>{overall_weighted:.1f}%</h2>
                    <p style='margin: 0.5rem 0 0 0; font-size: 0.9rem;'><b>Weighted Average (Indicator-level)</b></p>
                    <p style='margin: 0.3rem 0 0 0; font-size: 0.8rem;'>
                        Formula: {total_matches} matches ÷ {total_comparisons} total = {overall_weighted:.1f}%
                    </p>
                    <p style='margin: 0.3rem 0 0 0; font-size: 0.75rem; opacity: 0.9;'>
                        Each indicator comparison counts equally
                    </p>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                            color: white; padding: 1.5rem; border-radius: 0.5rem; text-align: center;'>
                    <h2 style='margin: 0; color: white;'>{overall_simple:.1f}%</h2>
                    <p style='margin: 0.5rem 0 0 0; font-size: 0.9rem;'><b>Simple Average (Section-level)</b></p>
                    <p style='margin: 0.3rem 0 0 0; font-size: 0.8rem;'>
                        Formula: ({section_b_avg:.1f} + {section_c_avg:.1f} + {section_d_avg:.1f}) ÷ 3 = {overall_simple:.1f}%
                    </p>
                    <p style='margin: 0.3rem 0 0 0; font-size: 0.75rem; opacity: 0.9;'>
                        Each section counts equally
                    </p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("---")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(
                    "Average of All Indicators",
                    f"{avg_indicator_accuracy:.1f}%",
                    help=f"Mean of all {len(df_indicators)} indicator accuracies"
                )
            with col2:
                st.metric(
                    "Best Performing Indicator",
                    best_indicator['Indicator'],
                    f"{best_indicator['Accuracy (%)']:.1f}%"
                )
            with col3:
                st.metric(
                    "Worst Performing Indicator",
                    worst_indicator['Indicator'],
                    f"{worst_indicator['Accuracy (%)']:.1f}%"
                )

        with tab2:
            # Table view with detailed statistics
            def style_accuracy_row(row):
                accuracy = row['Accuracy (%)']
                if accuracy >= 75:
                    color = '#28a745'  # Green
                    text_color = '#ffffff'  # White text
                elif accuracy >= 50:
                    color = '#ffc107'  # Yellow
                    text_color = '#000000'  # Black text
                else:
                    color = '#dc3545'  # Red
                    text_color = '#ffffff'  # White text

                # Only color the Accuracy column
                styles = [''] * len(row)
                accuracy_col_idx = df_indicators.columns.get_loc('Accuracy (%)')
                styles[accuracy_col_idx] = f'background-color: {color}; color: {text_color}; font-weight: bold'
                return styles

            styled_df = df_indicators.style.apply(style_accuracy_row, axis=1).format({
                'Accuracy (%)': '{:.1f}%'
            })

            st.dataframe(styled_df, width='stretch', height=600)

            # Download option
            csv = df_indicators.to_csv(index=False)
            st.download_button(
                label="📥 Download Indicator Accuracy Data (CSV)",
                data=csv,
                file_name="indicator_accuracy_analysis.csv",
                mime="text/csv"
            )

        with tab3:
            # Separate charts for each section
            for section in ['Section B', 'Section C', 'Section D']:
                section_df = df_indicators[df_indicators['Section'] == section]

                if not section_df.empty:
                    st.subheader(section)

                    fig = px.bar(
                        section_df,
                        x='Indicator',
                        y='Accuracy (%)',
                        title=f"{section} - Indicator Accuracy",
                        text='Accuracy (%)',
                        color_discrete_sequence=['#3498db']
                    )
                    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
                    fig.update_layout(
                        xaxis_title="Indicator",
                        yaxis_title="Accuracy (%)",
                        yaxis_range=[0, 105],
                        showlegend=False
                    )
                    st.plotly_chart(fig, width='stretch')

                    # Show statistics for this section with calculation details
                    section_avg = section_df['Accuracy (%)'].mean()
                    section_sum = section_df['Accuracy (%)'].sum()
                    section_count = len(section_df)

                    st.info(f"""
                    **Section Average Calculation:**

                    Formula: (Sum of all indicator accuracies) ÷ (Number of indicators)

                    Calculation: {section_sum:.1f}% ÷ {section_count} indicators = **{section_avg:.1f}%**
                    """)

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Section Average", f"{section_avg:.1f}%")
                    with col2:
                        st.metric("Highest", f"{section_df['Accuracy (%)'].max():.1f}%")
                    with col3:
                        st.metric("Lowest", f"{section_df['Accuracy (%)'].min():.1f}%")

                    st.markdown("---")
    else:
        st.info("No indicator accuracy data available")

def natural_sort_key(indicator):
    """
    Generate a sort key for natural sorting of indicators.
    Example: B1, B2, B3, ..., B9, B10 (not B1, B10, B11, ..., B2)
    """
    import re
    parts = re.split('(\d+)', indicator)
    return [int(part) if part.isdigit() else part for part in parts]

def calculate_indicator_accuracies(observations):
    """Calculate indicator-wise accuracies for a dataset"""
    indicator_accuracy = {}

    for obs in observations:
        human_results = obs.get('human_results')
        if not human_results:
            continue

        for section_name in ['section_b', 'section_c', 'section_d']:
            if section_name in human_results:
                human_scores = human_results[section_name].get('scores', {})
                ai_scores = obs.get('ai_results', {}).get(section_name, {}).get('scores', {})

                if human_scores and ai_scores:
                    for indicator, human_score in human_scores.items():
                        ai_score = ai_scores.get(indicator)

                        if indicator not in indicator_accuracy:
                            indicator_accuracy[indicator] = {
                                'matches': 0,
                                'total': 0,
                                'section': section_name.replace('section_', '').upper()
                            }

                        indicator_accuracy[indicator]['total'] += 1
                        if human_score == ai_score:
                            indicator_accuracy[indicator]['matches'] += 1

    # Convert to DataFrame with natural sorting
    indicator_data = []
    for indicator, data in sorted(indicator_accuracy.items(), key=lambda x: natural_sort_key(x[0])):
        accuracy = (data['matches'] / data['total'] * 100) if data['total'] > 0 else 0
        indicator_data.append({
            'Indicator': indicator,
            'Section': f"Section {data['section']}",
            'Matches': data['matches'],
            'Total': data['total'],
            'Accuracy (%)': accuracy
        })

    return pd.DataFrame(indicator_data) if indicator_data else None

def display_comparison_dashboard(before_observations, after_observations):
    """Display comparison between before and after fine-tuning results"""
    st.header("🔄 Before vs After Fine-tuning Comparison")

    # Calculate accuracies for both datasets
    before_df = calculate_indicator_accuracies(before_observations)
    after_df = calculate_indicator_accuracies(after_observations)

    if before_df is None or after_df is None:
        st.error("Unable to calculate accuracies. Please check your data files.")
        return

    # Merge datasets for comparison
    comparison_df = before_df.merge(
        after_df,
        on=['Indicator', 'Section'],
        suffixes=('_before', '_after'),
        how='outer'
    ).fillna(0)

    # Calculate improvement
    comparison_df['Improvement (%)'] = comparison_df['Accuracy (%)_after'] - comparison_df['Accuracy (%)_before']
    comparison_df['Improvement_abs'] = comparison_df['Improvement (%)'].abs()

    # Overall statistics
    st.markdown("### 📊 Overall Comparison")

    # Calculate section averages
    before_section_avg = {}
    after_section_avg = {}
    for section in ['Section B', 'Section C', 'Section D']:
        before_section_avg[section] = before_df[before_df['Section'] == section]['Accuracy (%)'].mean()
        after_section_avg[section] = after_df[after_df['Section'] == section]['Accuracy (%)'].mean()

    # Overall accuracy
    before_overall = (before_df['Matches'].sum() / before_df['Total'].sum() * 100)
    after_overall = (after_df['Matches'].sum() / after_df['Total'].sum() * 100)
    overall_improvement = after_overall - before_overall

    # Display overall metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                    color: white; padding: 1.5rem; border-radius: 0.5rem; text-align: center;'>
            <h3 style='margin: 0; color: white;'>Before Fine-tuning</h3>
            <h1 style='margin: 0.5rem 0; color: white;'>{before_overall:.1f}%</h1>
            <p style='margin: 0; font-size: 0.9rem;'>
                {before_df['Matches'].sum()}/{before_df['Total'].sum()} matches
            </p>
            <p style='margin: 0.3rem 0 0 0; font-size: 0.8rem; opacity: 0.9;'>
                {len(before_observations)} observations
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        improvement_color = "#28a745" if overall_improvement >= 0 else "#dc3545"
        improvement_symbol = "↑" if overall_improvement >= 0 else "↓"
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white; padding: 1.5rem; border-radius: 0.5rem; text-align: center;'>
            <h3 style='margin: 0; color: white;'>Improvement</h3>
            <h1 style='margin: 0.5rem 0; color: {improvement_color};'>{improvement_symbol} {abs(overall_improvement):.1f}%</h1>
            <p style='margin: 0; font-size: 0.9rem;'>
                {after_df['Matches'].sum() - before_df['Matches'].sum()} more matches
            </p>
            <p style='margin: 0.3rem 0 0 0; font-size: 0.8rem; opacity: 0.9;'>
                Overall performance change
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                    color: white; padding: 1.5rem; border-radius: 0.5rem; text-align: center;'>
            <h3 style='margin: 0; color: white;'>After Fine-tuning</h3>
            <h1 style='margin: 0.5rem 0; color: white;'>{after_overall:.1f}%</h1>
            <p style='margin: 0; font-size: 0.9rem;'>
                {after_df['Matches'].sum()}/{after_df['Total'].sum()} matches
            </p>
            <p style='margin: 0.3rem 0 0 0; font-size: 0.8rem; opacity: 0.9;'>
                {len(after_observations)} observations
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Section-wise comparison
    st.markdown("### 📈 Section-wise Comparison")

    col1, col2, col3 = st.columns(3)

    for idx, (section, col) in enumerate(zip(['Section B', 'Section C', 'Section D'], [col1, col2, col3])):
        with col:
            before_avg = before_section_avg.get(section, 0)
            after_avg = after_section_avg.get(section, 0)
            improvement = after_avg - before_avg

            improvement_color = "#28a745" if improvement >= 0 else "#dc3545"
            improvement_text = f"+{improvement:.1f}%" if improvement >= 0 else f"{improvement:.1f}%"

            st.markdown(f"**{section}**")
            st.metric(
                "Before → After",
                f"{after_avg:.1f}%",
                improvement_text,
                delta_color="normal" if improvement >= 0 else "inverse"
            )
            st.progress(after_avg / 100)
            st.caption(f"Before: {before_avg:.1f}%")

    st.markdown("---")

    # Detailed indicator comparison
    st.markdown("### 📊 Indicator-wise Comparison")

    tab1, tab2, tab3 = st.tabs(["📈 Improvement Chart", "📋 Comparison Table", "🎯 Top Changes"])

    with tab1:
        # Bar chart showing before vs after
        chart_data = []
        for _, row in comparison_df.iterrows():
            chart_data.append({
                'Indicator': row['Indicator'],
                'Type': 'Before',
                'Accuracy (%)': row['Accuracy (%)_before'],
                'Section': row['Section']
            })
            chart_data.append({
                'Indicator': row['Indicator'],
                'Type': 'After',
                'Accuracy (%)': row['Accuracy (%)_after'],
                'Section': row['Section']
            })

        chart_df = pd.DataFrame(chart_data)

        fig = px.bar(
            chart_df,
            x='Indicator',
            y='Accuracy (%)',
            color='Type',
            barmode='group',
            title="Before vs After Accuracy by Indicator",
            color_discrete_map={'Before': '#f093fb', 'After': '#4facfe'},
            facet_col='Section',
            facet_col_wrap=1,
            height=900
        )
        fig.update_layout(showlegend=True)
        st.plotly_chart(fig, width='stretch')

    with tab2:
        # Detailed comparison table
        display_df = comparison_df[['Indicator', 'Section', 'Accuracy (%)_before', 'Accuracy (%)_after', 'Improvement (%)']].copy()
        display_df.columns = ['Indicator', 'Section', 'Before (%)', 'After (%)', 'Improvement (%)']

        # Style the dataframe with better color contrast
        def highlight_improvement(row):
            improvement = row['Improvement (%)']
            if improvement > 0:
                # Bright green background with white text
                bg_color = '#28a745'
                text_color = '#ffffff'
            elif improvement < 0:
                # Bright red background with white text
                bg_color = '#dc3545'
                text_color = '#ffffff'
            else:
                # Yellow background with black text
                bg_color = '#ffc107'
                text_color = '#000000'

            styles = [''] * len(row)
            improvement_idx = display_df.columns.get_loc('Improvement (%)')
            styles[improvement_idx] = f'background-color: {bg_color}; color: {text_color}; font-weight: bold; font-size: 15px'
            return styles

        styled_df = display_df.style.apply(highlight_improvement, axis=1).format({
            'Before (%)': '{:.1f}%',
            'After (%)': '{:.1f}%',
            'Improvement (%)': '{:+.1f}%'
        })

        st.dataframe(styled_df, width='stretch', height=600)

        # Download button
        csv = display_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Comparison Data (CSV)",
            data=csv,
            file_name="before_after_comparison.csv",
            mime="text/csv"
        )

    with tab3:
        # Show top improvements and declines
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### ✅ Top 5 Improvements")
            top_improvements = comparison_df.nlargest(5, 'Improvement (%)')
            for _, row in top_improvements.iterrows():
                st.success(f"**{row['Indicator']}**: {row['Accuracy (%)_before']:.1f}% → {row['Accuracy (%)_after']:.1f}% (+{row['Improvement (%)']:.1f}%)")

        with col2:
            st.markdown("#### ⚠️ Top 5 Declines")
            top_declines = comparison_df.nsmallest(5, 'Improvement (%)')
            for _, row in top_declines.iterrows():
                if row['Improvement (%)'] < 0:
                    st.error(f"**{row['Indicator']}**: {row['Accuracy (%)_before']:.1f}% → {row['Accuracy (%)_after']:.1f}% ({row['Improvement (%)']:.1f}%)")
                else:
                    st.info(f"**{row['Indicator']}**: {row['Accuracy (%)_before']:.1f}% → {row['Accuracy (%)_after']:.1f}% (+{row['Improvement (%)']:.1f}%)")

    st.markdown("---")

    # Summary statistics
    st.markdown("### 📝 Summary")

    col1, col2, col3, col4 = st.columns(4)

    improved_count = len(comparison_df[comparison_df['Improvement (%)'] > 0])
    declined_count = len(comparison_df[comparison_df['Improvement (%)'] < 0])
    unchanged_count = len(comparison_df[comparison_df['Improvement (%)'] == 0])
    avg_improvement = comparison_df['Improvement (%)'].mean()

    col1.metric("Indicators Improved", f"{improved_count}/{len(comparison_df)}")
    col2.metric("Indicators Declined", f"{declined_count}/{len(comparison_df)}")
    col3.metric("Unchanged", f"{unchanged_count}/{len(comparison_df)}")
    col4.metric("Avg Improvement", f"{avg_improvement:+.1f}%")

def main():
    st.markdown('<h1 class="main-header">🎓 Classroom Observation Analyzer</h1>', unsafe_allow_html=True)

    # Mode selection in sidebar
    with st.sidebar:
        st.header("🎯 Analysis Mode")
        analysis_mode = st.radio(
            "Choose mode:",
            ["📊 Single File Analysis", "🔄 Before/After Comparison"],
            help="Single File: Analyze one dataset\nComparison: Compare before vs after fine-tuning"
        )

        st.markdown("---")
        st.header("📁 Upload Data")

        if analysis_mode == "📊 Single File Analysis":
            uploaded_file = st.file_uploader("Upload JSON File", type=['json'])
            before_file = None
            after_file = None
        else:  # Comparison mode
            st.markdown("**Before Fine-tuning:**")
            before_file = st.file_uploader("Upload Before Results", type=['json'], key='before')
            st.markdown("**After Fine-tuning:**")
            after_file = st.file_uploader("Upload After Results", type=['json'], key='after')
            uploaded_file = None

        st.markdown("---")

    # Handle different modes
    if analysis_mode == "📊 Single File Analysis":
        if uploaded_file is None:
            st.info("👆 Please upload a JSON file from the sidebar to begin analysis")

            with st.expander("📋 About This Application"):
                st.markdown("""
                This application provides comprehensive analysis of classroom observations:

                **Key Features:**
                - 🔍 **Search & Navigate**: Easily browse through observations
                - 📊 **Metrics Analysis**: View detailed teaching metrics
                - 🤝 **Human vs AI Comparison**: Compare scores across all sections
                - 📈 **Accuracy Calculation**: See agreement percentages
                - 📑 **Evidence & Feedback**: Detailed reasoning and suggestions
                - 🎯 **Analytics Dashboard**: Overall statistics and trends

                **Sections Analyzed:**
                - Section B: Teaching Indicators
                - Section C: Additional Indicators
                - Section D: Additional Indicators
                """)

        else:
            # Load data
            observations = load_json_data(uploaded_file)

            if observations:
                # Display observation selector in sidebar
                selected_observation, selected_idx = display_observation_selector(observations)

                # Main navigation
                st.sidebar.markdown("---")
                view_mode = st.sidebar.radio(
                    "View Mode:",
                    ["📋 Single Observation", "📊 Analytics Dashboard"]
                )

                if view_mode == "📋 Single Observation":
                    if selected_observation:
                        display_observation_detail(selected_observation, selected_idx)
                    else:
                        st.warning("No observations found matching your search criteria")

                else:
                    display_analytics_dashboard(observations)

    else:  # Comparison mode
        if before_file is None or after_file is None:
            st.info("👆 Please upload both Before and After JSON files from the sidebar")

            with st.expander("📋 About Comparison Mode"):
                st.markdown("""
                **Comparison Mode** allows you to compare AI performance before and after fine-tuning:

                **What You'll See:**
                - 📊 **Side-by-side accuracy metrics** for before vs after
                - 📈 **Improvement percentages** for each indicator
                - 🎯 **Section-wise comparison** showing which areas improved most
                - 📉 **Visual charts** highlighting changes
                - ✅ **Indicators that improved**
                - ⚠️ **Indicators that declined** (if any)

                **How to Use:**
                1. Upload your **before fine-tuning** results (e.g., baseline model)
                2. Upload your **after fine-tuning** results (e.g., improved model)
                3. View comprehensive comparison analysis
                """)

        else:
            # Load both datasets
            before_obs = load_json_data(before_file)
            after_obs = load_json_data(after_file)

            if before_obs and after_obs:
                display_comparison_dashboard(before_obs, after_obs)

if __name__ == "__main__":
    main()
