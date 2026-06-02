import streamlit as st
import google.generativeai as genai
import re
import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

# --- PAGE SETUP ---
st.set_page_config(
    page_title="AI Decision Coach",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- PREMIUM CSS INJECTION ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Header and Subtitles */
    .main-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #a78bfa, #4f46e5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
        text-align: center;
    }
    .subtitle {
        font-size: 1.1rem;
        color: #9ca3af;
        margin-bottom: 1.8rem;
        font-weight: 300;
        text-align: center;
    }
    
    /* Sleek container cards */
    .result-card {
        background: rgba(17, 24, 39, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        transition: transform 0.2s, border-color 0.2s;
    }
    .result-card:hover {
        border-color: rgba(99, 102, 241, 0.3);
        transform: translateY(-1px);
    }
    
    /* Section subheadings */
    .section-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #e5e7eb;
        border-left: 4px solid #6366f1;
        padding-left: 0.75rem;
        margin-top: 1rem;
        margin-bottom: 0.8rem;
    }
    
    /* Recommendation banner */
    .rec-banner {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(4, 120, 87, 0.05));
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 10px;
        padding: 1.2rem;
        color: #34d399;
        font-weight: 500;
        margin-bottom: 1.5rem;
    }
    
    /* Button custom hover effects */
    div.stButton > button {
        background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
        color: white !important;
        border: none !important;
        padding: 0.6rem 2rem !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
        width: 100% !important;
        box-shadow: 0 4px 10px rgba(79, 70, 229, 0.25) !important;
        transition: all 0.3s ease !important;
    }
    div.stButton > button:hover {
        background: linear-gradient(135deg, #4f46e5, #4338ca) !important;
        box-shadow: 0 6px 16px rgba(79, 70, 229, 0.4) !important;
        transform: translateY(-2px) !important;
    }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE INITIALIZATION ---
if "decisions_history" not in st.session_state:
    st.session_state.decisions_history = []
if "current_result" not in st.session_state:
    st.session_state.current_result = None

# --- PARSING FUNCTION ---
def parse_xml_tags(text, tag):
    pattern = f"<{tag}>(.*?)</{tag}>"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return ""

# --- SIDEBAR CONFIGURATION ---
st.sidebar.markdown("### 🛠️ Configurations")

# Advanced engine configuration
st.sidebar.markdown("### 🤖 Coach Settings")
selected_model = st.sidebar.selectbox(
    "Select Model",
    options=["gemini-2.5-flash", "gemini-2.5-pro"],
    index=0,
    help="gemini-2.5-flash is faster, while gemini-2.5-pro provides deeper analytical reasoning."
)

temperature = st.sidebar.slider(
    "Coach Creativity / Temperature",
    min_value=0.0,
    max_value=1.0,
    value=0.7,
    step=0.1,
    help="Higher values give more creative out-of-the-box coaching; lower values provide strictly logical reasoning."
)

# Decision History Panel
st.sidebar.markdown("---")
st.sidebar.markdown("### 📂 Past Decisions")

if st.session_state.decisions_history:
    for idx, hist in enumerate(reversed(st.session_state.decisions_history)):
        # Display each past decision nicely
        hist_title = f"{hist['option1'][:15]}... vs {hist['option2'][:15]}..."
        if st.sidebar.button(f"🔍 {hist_title}", key=f"hist_{idx}"):
            st.session_state.current_result = hist
            st.rerun()
    
    if st.sidebar.button("🗑️ Clear History", type="secondary"):
        st.session_state.decisions_history = []
        st.session_state.current_result = None
        st.success("History cleared!")
        st.rerun()
else:
    st.sidebar.info("No decisions recorded in this session yet.")

# --- MAIN APP LAYOUT ---
st.markdown("<div class='main-title'>🧠 AI Decision Coach</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Weigh complex choices with structured cognitive analysis and expert AI feedback</div>", unsafe_allow_html=True)

# Main Form Area
with st.container():
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("<div style='font-weight: 600; color: #a78bfa; margin-bottom: 0.3rem;'>Option 1</div>", unsafe_allow_html=True)
        opt_1 = st.text_input(
            "What is your first choice?", 
            placeholder="e.g. Accept Job Offer A (High salary, long commute)",
            label_visibility="collapsed",
            value=st.session_state.current_result["option1"] if st.session_state.current_result else ""
        )
        
    with col2:
        st.markdown("<div style='font-weight: 600; color: #a78bfa; margin-bottom: 0.3rem;'>Option 2</div>", unsafe_allow_html=True)
        opt_2 = st.text_input(
            "What is your alternative?", 
            placeholder="e.g. Accept Job Offer B (Lower salary, work from home)",
            label_visibility="collapsed",
            value=st.session_state.current_result["option2"] if st.session_state.current_result else ""
        )

    st.markdown("<div style='font-weight: 600; color: #a78bfa; margin-top: 1rem; margin-bottom: 0.3rem;'>🎯 Highest Priority</div>", unsafe_allow_html=True)
    priority_input = st.text_area(
        "What matters most to you in this decision?",
        placeholder="e.g. Spending time with my kids, long-term career growth, financial security...",
        label_visibility="collapsed",
        height=70,
        value=st.session_state.current_result["priority"] if st.session_state.current_result else ""
    )

    # Visual leaning bias slider
    st.markdown("<div style='font-weight: 600; color: #a78bfa; margin-top: 1rem;'>⚖️ Leaning / Gut Feeling</div>", unsafe_allow_html=True)
    leaning = st.slider(
        "Before the AI coach analysis, which way is your gut leaning?",
        min_value=0,
        max_value=100,
        value=st.session_state.current_result["leaning"] if st.session_state.current_result else 50,
        help="0% means fully Option 1, 50% is completely neutral, 100% is fully Option 2"
    )
    
    # Lean status visualizer
    if leaning < 45:
        st.info(f"👈 Leaning toward Option 1 ({100 - leaning}%)")
        bias_text = f"Leaning moderately/heavily towards Option 1 ({100 - leaning}%)"
    elif leaning > 55:
        st.info(f"👉 Leaning toward Option 2 ({leaning}%)")
        bias_text = f"Leaning moderately/heavily towards Option 2 ({leaning}%)"
    else:
        st.info("⚖️ Neutral (50 / 50 split)")
        bias_text = "Completely neutral / undecided between the options"

    # Analyze Button
    decide_btn = st.button("🧠 Analyze & Advise Me", use_container_width=True)

# --- DECISION LOGIC ENGINE ---
if decide_btn:
    if not opt_1 or not opt_2:
        st.error("⚠️ Please specify both Option 1 and Option 2 to begin the coaching analysis.")
    elif not priority_input:
        st.error("⚠️ Please define your highest priority so the coach can tailor its evaluation.")
    else:
        if not api_key:
            st.error("❌ GOOGLE_API_KEY is not configured. Please define it in your .env file.")
            st.stop()
            
        with st.spinner("🧠 Consulting the AI Decision Coach... weighing factors..."):
            try:
                # Set up Gemini
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel(selected_model)
                
                # Craft a highly structured, premium prompt using XML-like wrappers
                prompt = f"""
You are an expert decision coach. Your role is to help the user objectively compare two complex choices, factoring in their specified priority and pre-AI leaning.

Option 1: {opt_1}
Option 2: {opt_2}

The user's highest priority is:
{priority_input}

Current Gut Feeling Leaning: {bias_text}

Provide a deep, logical, empathetic, and objective analysis.
Return your response structured strictly inside the following XML tag blocks. You MUST open and close these tags exactly as specified below:

<RECOMMENDATION>
[Provide a clear, direct, and authoritative recommendation of which option is better, explained in 1-2 powerful sentences.]
</RECOMMENDATION>

<CONFIDENCE>
[An integer score from 1 to 10 indicating your certainty level in this recommendation, based on the alignment of priorities.]
</CONFIDENCE>

<REASONING>
[Provide a logical breakdown of why this option is superior. Detail the trade-offs, how it meets the priority, and why it is the correct long-term choice.]
</REASONING>

<DRAWBACKS>
[Mention potential blind spots, disadvantages, or negative consequences of the recommended option, along with a constructive mitigation strategy.]
</DRAWBACKS>

<OP1_ANALYSIS>
* [First positive or risk aspect of Option 1 related to priority]
* [Second positive or risk aspect of Option 1 related to priority]
</OP1_ANALYSIS>

<OP2_ANALYSIS>
* [First positive or risk aspect of Option 2 related to priority]
* [Second positive or risk aspect of Option 2 related to priority]
</OP2_ANALYSIS>

Ensure the final report reads naturally while keeping tags intact. Keep statements concise, punchy, and modern.
"""
                # Request response
                config = genai.types.GenerationConfig(temperature=temperature)
                response = model.generate_content(prompt, generation_config=config)
                raw_text = response.text
                
                # Parse the sections
                parsed_rec = parse_xml_tags(raw_text, "RECOMMENDATION")
                parsed_conf = parse_xml_tags(raw_text, "CONFIDENCE")
                parsed_reason = parse_xml_tags(raw_text, "REASONING")
                parsed_drawbacks = parse_xml_tags(raw_text, "DRAWBACKS")
                parsed_op1 = parse_xml_tags(raw_text, "OP1_ANALYSIS")
                parsed_op2 = parse_xml_tags(raw_text, "OP2_ANALYSIS")
                
                # Fallback if XML parsing failed
                if not parsed_rec or not parsed_reason:
                    parsed_rec = "Decision Report Compiled Successfully"
                    parsed_conf = "8"
                    parsed_reason = raw_text
                    parsed_drawbacks = "Be sure to double-check external dependencies."
                    parsed_op1 = f"• Analyzed: {opt_1}"
                    parsed_op2 = f"• Analyzed: {opt_2}"

                # Store result in session state
                result_data = {
                    "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "option1": opt_1,
                    "option2": opt_2,
                    "priority": priority_input,
                    "leaning": leaning,
                    "recommendation": parsed_rec,
                    "confidence": parsed_conf,
                    "reasoning": parsed_reason,
                    "drawbacks": parsed_drawbacks,
                    "op1_analysis": parsed_op1,
                    "op2_analysis": parsed_op2
                }
                
                # Save to history
                st.session_state.decisions_history.append(result_data)
                st.session_state.current_result = result_data
                st.success("✅ Analysis completed successfully!")
                
            except Exception as e:
                st.error(f"❌ Error during AI Decision Coaching session: {str(e)}")
                st.info("💡 Please verify that the GOOGLE_API_KEY in your .env file is correct and active.")

# --- RENDER CURRENT ANALYSIS RESULTS ---
if st.session_state.current_result:
    res = st.session_state.current_result
    
    st.markdown("<hr style='border-color: rgba(255,255,255,0.1); margin-top: 2rem; margin-bottom: 2rem;'>", unsafe_allow_html=True)
    st.markdown(f"### 📊 Decision Report Analysis ({res['timestamp']})")
    
    # Grid Layout for recommendation & confidence
    grid1, grid2 = st.columns([3, 1])
    
    with grid1:
        st.markdown("<div class='section-header'>🌟 Recommended Path</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='rec-banner'>📣 <strong>Recommendation:</strong> {res['recommendation']}</div>", unsafe_allow_html=True)
        
    with grid2:
        st.markdown("<div class='section-header' style='border-left-color: #10b981;'>🎯 Confidence</div>", unsafe_allow_html=True)
        # Display a premium metric layout
        conf_int = 8
        try:
            conf_int = int(res['confidence'].strip())
        except:
            pass
        st.metric("Coach Confidence", f"{conf_int} / 10", help="Based on how strongly the features align with your priority criteria.")

    # Side by side Option comparisons
    st.markdown("<div class='section-header'>⚖️ Option Breakdown (vs Priority)</div>", unsafe_allow_html=True)
    col_op1, col_op2 = st.columns(2)
    
    with col_op1:
        st.markdown(f"<div class='result-card'><strong>📝 {res['option1']}</strong><br><br>{res['op1_analysis']}</div>", unsafe_allow_html=True)
        
    with col_op2:
        st.markdown(f"<div class='result-card'><strong>📝 {res['option2']}</strong><br><br>{res['op2_analysis']}</div>", unsafe_allow_html=True)

    # Detailed coach reasoning
    st.markdown("<div class='section-header'>🧠 Coach's Rationale</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='result-card' style='line-height: 1.6;'>{res['reasoning']}</div>", unsafe_allow_html=True)
    
    # Risks/Blind spots
    if res['drawbacks']:
        st.markdown("<div class='section-header' style='border-left-color: #f59e0b;'>⚠️ Potential Drawbacks & Blind Spots</div>", unsafe_allow_html=True)
        st.warning(res['drawbacks'])

    # Export functionality
    st.markdown("---")
    
    # Construct clean markdown report for download
    report_markdown = f"""# AI DECISION COACH REPORT
Compiled on: {res['timestamp']}

## Decision Query
- **Option 1:** {res['option1']}
- **Option 2:** {res['option2']}
- **User's Highest Priority:** {res['priority']}
- **Pre-AI Leaning:** {res['leaning']}% towards Option 2

## Coach Verdict
- **Recommendation:** {res['recommendation']}
- **Confidence Score:** {res['confidence']}/10

## Trade-off Analysis
### Option 1 Analysis:
{res['op1_analysis']}

### Option 2 Analysis:
{res['op2_analysis']}

## Detailed Coaching Rationale
{res['reasoning']}

## Potential Drawbacks & Blind Spots
{res['drawbacks']}

---
Generated by AI Decision Coach Bot.
"""
    
    st.download_button(
        label="📥 Download Decision Report (.md)",
        data=report_markdown,
        file_name=f"decision_report_{res['timestamp'].replace(' ', '_').replace(':', '-')}.md",
        mime="text/markdown",
        use_container_width=True
    )
