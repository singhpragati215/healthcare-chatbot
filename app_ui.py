import streamlit as st
import pickle
import numpy as np
from difflib import get_close_matches
import warnings


# ==============================================================================
# --- 1. PAGE CONFIG ---
# ==============================================================================

st.set_page_config(
    page_title="MediMind AI",
    page_icon="🧬",
    layout="centered",
    initial_sidebar_state="expanded"
)


# ==============================================================================
# --- 2. CUSTOM CSS (NEW - Dark Theme to match your reference) ---
# ==============================================================================

def load_css():
    """Inject custom CSS to style the app like the dark dashboard reference."""
    st.markdown("""
        <style>
            /* --- Import Google Fonts --- */
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
            
            /* --- Root Variables (Dark Theme) --- */
            :root {
                --primary-color: #6366F1;      /* Accent blue/purple */
                --bg-color: #0d1117;          /* Main background - very dark */
                --sidebar-bg: #161b22;      /* Sidebar/Dashboard bg - slightly lighter */
                --text-color: #e6edf3;        /* Light text */
                --text-light: #b0b0b0;        /* Lighter text for captions */
                --user-msg-bg: #6366F1;       /* User message bubble */
                --bot-msg-bg: #21262d;        /* Bot message bubble */
                --border-color: #30363d;      /* Borders */
            }
            
            /* --- General App Styling --- */
            .stApp {
                background-color: var(--bg-color);
                color: var(--text-color);
                font-family: 'Inter', sans-serif;
            }
            
            /* --- Main Container --- */
            .main .block-container {
                padding: 2rem 1rem;
                max-width: 800px;
                background: var(--sidebar-bg); /* Match sidebar */
                border-radius: 12px;
                border: 1px solid var(--border-color);
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            }
            
            /* --- Sidebar Styling --- */
            [data-testid="stSidebar"] {
                background-color: var(--sidebar-bg);
                border-right: 1px solid var(--border-color);
            }
            
            [data-testid="stSidebar"] > div:first-child {
                padding: 2rem 1rem;
            }
            
            /* --- FIX: Make all sidebar text visible --- */
            [data-testid="stSidebar"] p,
            [data-testid="stSidebar"] span,
            [data-testid="stSidebar"] div,
            [data-testid="stSidebar"] li,
            [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] .stMarkdown {
                color: var(--text-color) !important;
            }
            
            /* --- Sidebar Headers --- */
            [data-testid="stSidebar"] h1,
            [data-testid="stSidebar"] h2,
            [data-testid="stSidebar"] h3,
            [data-testid="stSidebar"] h4 {
                color: var(--primary-color) !important;
                font-weight: 600;
            }
            
            /* --- Sidebar Buttons --- */
            [data-testid="stSidebar"] .stButton button {
                background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
                color: white !important;
                border: none;
                border-radius: 12px;
                width: 100%;
                padding: 0.75rem 1rem;
                font-weight: 600;
            }
            
            [data-testid="stSidebar"] .stButton button:hover {
                background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
            }
            
            [data-testid="stSidebar"] .stButton button p {
                color: white !important;
            }
            
            /* --- Title Styling --- */
            h1 {
                color: var(--primary-color);
                font-weight: 700;
                text-align: center;
            }
            
            /* --- Caption Styling --- */
            .stCaption {
                text-align: center;
                color: var(--text-light) !important;
                font-size: 0.95rem;
                margin-bottom: 2rem;
            }
            
            /* --- Chat Input Container --- */
            [data-testid="stChatInput"] {
                background-color: var(--sidebar-bg);
            }
            
            [data-testid="stChatInput"] > div {
                background: var(--bg-color);
                border-radius: 16px;
                border: 1px solid var(--border-color);
            }
            
            [data-testid="stChatInput"] textarea {
                background-color: var(--bg-color);
                color: var(--text-color) !important;
            }
            
            [data-testid="stChatInput"] textarea::placeholder {
                color: var(--text-light);
            }
            
            /* --- Send Button --- */
            [data-testid="stChatInput"] button {
                background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
                border: none;
            }
            
            [data-testid="stChatInput"] button:hover {
                background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
            }
            
            [data-testid="stChatInput"] button svg {
                fill: white;
            }
            
            /* --- Chat Message Container --- */
            [data-testid="chat-message-container"] {
                border-radius: 16px;
                padding: 1rem 1.25rem;
                margin-bottom: 1rem;
                max-width: 85%;
            }
            
            /* --- User Message (Right aligned) --- */
            [data-testid="chat-message-container"]:has([data-testid="chat-avatar-user"]) {
                background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
                color: white;
                margin-left: auto;
                margin-right: 0;
            }
            
            [data-testid="chat-message-container"]:has([data-testid="chat-avatar-user"]) p,
            [data-testid="chat-message-container"]:has([data-testid="chat-avatar-user"]) span,
            [data-testid="chat-message-container"]:has([data-testid="chat-avatar-user"]) div {
                color: white !important;
            }
            
            /* --- Bot Message (Left aligned) --- */
            [data-testid="chat-message-container"]:has([data-testid="chat-avatar-assistant"]) {
                background: var(--bot-msg-bg);
                color: var(--text-color);
                margin-right: auto;
                margin-left: 0;
                border: 1px solid var(--border-color);
            }
            
            [data-testid="chat-message-container"]:has([data-testid="chat-avatar-assistant"]) p,
            [data-testid="chat-message-container"]:has([data-testid="chat-avatar-assistant"]) span,
            [data-testid="chat-message-container"]:has([data-testid="chat-avatar-assistant"]) div {
                color: var(--text-color) !important;
            }
            
            /* --- Markdown in Messages --- */
            [data-testid="chat-message-container"] h3 {
                color: var(--primary-color) !important;
            }
            
            [data-testid="chat-message-container"]:has([data-testid="chat-avatar-user"]) h3 {
                color: white !important;
            }
            
            [data-testid="chat-message-container"] blockquote {
                border-left: 3px solid var(--primary-color);
                padding-left: 1rem;
                margin: 0.5rem 0;
                color: var(--text-light);
            }
            
            /* --- Hide Streamlit Branding --- */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
        </style>
    """, unsafe_allow_html=True)


# ==============================================================================
# --- 3. HELPER FUNCTIONS AND DICTIONARIES (Your Code) ---
# ==============================================================================

# --- Disease Description Dictionary ---
disease_info = {
    "(vertigo) Paroymsal  Positional Vertigo": "A common cause of vertigo (a sudden sensation of spinning) that is triggered by specific changes in your head's position.",
    "AIDS": "Acquired immunodeficiency syndrome (AIDS) is the most advanced stage of HIV infection, which attacks the body's immune system.",
    "Acne": "A skin condition that occurs when hair follicles become clogged with oil and dead skin cells, causing pimples, whiteheads, and blackheads.",
    "Alcoholic hepatitis": "Liver inflammation and damage caused by heavy alcohol consumption.",
    "Allergy": "An immune system reaction to a substance (allergen) that is normally harmless, such as pollen, dust mites, or food.",
    "Arthritis": "The swelling and tenderness of one or more joints, with main symptoms being joint pain and stiffness, typically worsening with age.",
    "Bronchial Asthma": "A condition in which your airways narrow and swell and may produce extra mucus, leading to difficulty breathing, coughing, and wheezing.",
    "Cervical spondylosis": "An age-related, wear-and-tear condition affecting the spinal disks in your neck.",
    "Chicken pox": "A highly contagious viral infection (varicella-zoster virus) that causes an itchy, blister-like rash.",
    "Chronic cholestasis": "A condition where the flow of bile from the liver is slowed or blocked for an extended period, leading to issues with digestion and waste removal.",
    "Common Cold": "A mild viral infection of your upper respiratory tract (nose and throat), commonly causing a runny nose, sore throat, and cough.",
    "Dengue": "A viral infection spread from mosquitoes to people, common in tropical climates, causing high fever, headache, body aches, and rash.",
    "Diabetes ": "A disease in which your blood glucose (blood sugar) levels are too high because your body doesn't make enough insulin or can't use it well.",
    "Dimorphic hemmorhoids(piles)": "Swellings containing enlarged blood vessels found inside or around the bottom (rectum and anus), also known as piles.",
    "Drug Reaction": "An adverse reaction of the immune system to a medication, with common symptoms including hives, rash, or fever.",
    "Fungal infection": "A skin disease caused by a fungus, such as ringworm, athlete's foot, or jock itch, often causing an itchy, scaly rash.",
    "GERD": "Gastroesophageal reflux disease (GERD) is a condition where stomach acid frequently flows back into the tube connecting your mouth and stomach (esophagus).",
    "Gastroenteritis": "An inflammation of the lining of the stomach and intestines, often called 'stomach flu,' causing vomiting and diarrhea.",
    "Heart attack": "A medical emergency (myocardial infarction) that happens when the flow of blood to the heart is suddenly blocked, damaging the heart muscle.",
    "Hepatitis B": "A liver infection caused by the hepatitis B virus (HBV), which is spread through infected blood, semen, or other body fluids.",
    "Hepatitis C": "A viral infection that causes liver inflammation, spread through contact with infected blood. It can be short-term (acute) or long-term (chronic).",
    "Hepatitis D": "A serious liver disease caused by the hepatitis D virus (HDV), which is unusual because it can only infect people who are also infected with hepatitis B.",
    "Hepatitis E": "A liver inflammation caused by the hepatitis E virus (HEV), mainly transmitted through contaminated drinking water.",
    "Hypertension ": "A common condition, also known as high blood pressure, where the force of the blood against your artery walls is consistently too high.",
    "Hyperthyroidism": "A condition where the thyroid gland produces too much of the thyroid hormones, leading to symptoms like weight loss, anxiety, and rapid heartbeat.",
    "Hypoglycemia": "A condition in which your blood sugar (glucose) level is lower than the standard range, often related to diabetes treatment.",
    "Hypothyroidism": "A condition, also called underactive thyroid, where the thyroid gland doesn't make enough thyroid hormones to meet the body's needs.",
    "Impetigo": "A common and highly contagious skin infection, mainly affecting infants and children, that appears as reddish sores, usually around the nose and mouth.",
    "Jaundice": "A medical condition with yellowing of the skin or whites of the eyes, resulting from the accumulation of excess bilirubin in the blood.",
    "Malaria": "A life-threatening disease spread to humans by some types of mosquitoes, causing high fevers, shaking chills, and flu-like illness.",
    "Migraine": "A health condition that causes recurring, severe headaches, often accompanied by nausea, vomiting, and sensitivity to light and sound.",
    "Osteoarthristis": "The most common type of arthritis, occurring when the protective cartilage that cushions the ends of the bones wears down over time.",
    "Paralysis (brain hemorrhage)": "Loss of muscle function in part of your body, often resulting from a stroke (hemorrhagic stroke) where bleeding occurs in the brain.",
    "Peptic ulcer diseae": "An open sore or raw area in the lining of the stomach (gastric ulcer) or the first part of the small intestine (duodenal ulcer).",
    "Pneumonia": "An infection that inflames the air sacs in one or both lungs, which may fill with fluid or pus, causing cough, fever, and difficulty breathing.",
    "Psoriasis": "A skin condition that causes flaky patches of skin which form scales. These patches can look pink or red with white or silvery scales.",
    "Tuberculosis": "A bacterial disease (caused by Mycobacterium tuberculosis) that usually attacks the lungs, but can also attack other parts of the body.",
    # --- FIX: Corrected the key for Typhoid ---
    "Typhoid": "A life-threatening infection caused by the bacterium Salmonella Typhi, usually spread through contaminated food or water.",
    "Urinary tract infection": "An infection in any part of the urinary system (kidneys, bladder, etc.), but most commonly involves the lower tract (bladder and urethra).",
    "Varicose veins": "Enlarged, twisted veins, most commonly appearing in the legs. They may look blue or red and can be itchy or painful.",
    "hepatitis A": "A highly contagious liver infection caused by the hepatitis A virus (HAV), usually spread through contaminated food or water."
}


# --- Helper Functions (Your Code) ---
def get_closest(symptom, all_symptoms_list, cutoff=0.75):
    matches = get_close_matches(symptom, all_symptoms_list, n=1, cutoff=cutoff)
    return matches[0] if matches else None


def standardize_user_input(symptom):
    return symptom.lower().replace(' ', '_').strip()


# ==============================================================================
# --- 4. LOAD MODELS (Your Code) ---
# ==============================================================================

try:
    model = pickle.load(open('svm_model.pkl', 'rb')) 
    mlb = pickle.load(open('mlb.pkl', 'rb'))
    le = pickle.load(open('le.pkl', 'rb'))
    
    all_known_symptoms = list(mlb.classes_)
except FileNotFoundError:
    st.error("Model files not found! Make sure svm_model.pkl, mlb.pkl, and le.pkl are in the same directory.")
    st.stop()
except Exception as e:
    st.error(f"Error loading files: {e}")
    st.stop()


# ==============================================================================
# --- 5. PREDICTION FUNCTION (Your Code) ---
# ==============================================================================

def get_prediction_response(user_input):
    """Takes the user's symptom string and returns a formatted response."""
    if not user_input:
        return "Please enter some symptoms."
    
    input_symptoms = [s.strip() for s in user_input.split(',')]
    verified_symptoms = []
    response_lines = ["**Analyzing your symptoms...**\n"]
    
    for symptom in input_symptoms:
        norm_symptom = standardize_user_input(symptom)
        
        if norm_symptom in all_known_symptoms:
            verified_symptoms.append(norm_symptom)
            response_lines.append(f"✅ Recognized: **{symptom}**")
        else:
            closest = get_closest(norm_symptom, all_known_symptoms)
            if closest:
                verified_symptoms.append(closest)
                response_lines.append(f"🔄 Interpreted '{symptom}' as '{closest.replace('_', ' ')}'")
            else:
                response_lines.append(f"❌ Unknown symptom: **{symptom}** (will be ignored)")

    response_lines.append("\n---\n")

    if not verified_symptoms:
        return "I couldn't recognize any of those symptoms. Please try rephrasing them or using different terms."
    
    try:
        encoded_vector = mlb.transform([verified_symptoms])
        
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            
            if hasattr(model, "predict_proba"):
                probs = model.predict_proba(encoded_vector)[0]
                top3_idx = probs.argsort()[-3:][::-1]

                response_lines.append("### 🩺 Diagnostic Results\n")
                
                for i, idx in enumerate(top3_idx):
                    disease_name = le.classes_[idx]
                    probability = probs[idx] * 100
                    
                    response_lines.append(f"**{i+1}. {disease_name}** — *{probability:.1f}% confidence*")
                    
                    description = disease_info.get(disease_name, "No description available.")
                    response_lines.append(f"> {description}\n")
            
            else:
                prediction_index = model.predict(encoded_vector)[0]
                disease_name = le.inverse_transform([prediction_index])[0]
                response_lines.append("### 🩺 Diagnostic Result\n")
                response_lines.append(f"**Most likely condition: {disease_name}**")
                description = disease_info.get(disease_name, "No description available.")
                response_lines.append(f"> {description}")

        response_lines.append("\n---\n")
        response_lines.append("⚠️ **Medical Disclaimer:** This is an AI-powered analysis tool. Please consult a qualified healthcare professional for accurate diagnosis and treatment.")

        return "\n".join(response_lines)

    except Exception as e:
        return f"An error occurred during prediction: {e}"


# ==============================================================================
# --- 6. STREAMLIT APP UI (Your Code, slightly modified) ---
# ==============================================================================

# Load CSS
load_css()


# Sidebar
with st.sidebar:
    st.markdown("## 💬 Chat History")
    
    if st.button("➕ New Chat"):
        st.session_state.messages = []
        st.rerun() # Use st.rerun for a cleaner reset
    
    st.markdown("---")
    
    st.markdown("### 🧬 About MediMind")
    st.markdown("""
    MediMind AI uses advanced machine learning to analyze your symptoms 
    and provide preliminary health insights.
    
    **Features:**
    - SVM-based disease prediction
    - Multi-symptom analysis
    - Confidence scoring
    """)
    
    st.markdown("---")
    st.markdown("*Version 1.0 | Built with ❤️*")


# Main Chat Interface
st.title("🧬 MediMind AI")
st.caption("Your intelligent health companion — Enter your symptoms separated by commas")


# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Display welcome message if no history
if len(st.session_state.messages) == 0:
    with st.chat_message("assistant"):
        st.markdown("""
        👋 **Hello! I'm MediMind AI, your health assistant.**
        
        I can help analyze your symptoms and provide preliminary health insights. 
        
        **How to use:**
        - Enter your symptoms separated by commas
        - Example: *fever, headache, cough, fatigue*
        
        Let's get started!
        """)


# Display past messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Get new user input
if prompt := st.chat_input("💭 Describe your symptoms (e.g., fever, cough, fatigue)..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get AI response
    with st.spinner("MediMind is analyzing your symptoms..."):
        response_from_model = get_prediction_response(prompt)
    
    st.session_state.messages.append({"role": "assistant", "content": response_from_model})
    
    with st.chat_message("assistant"):
        st.markdown(response_from_model)