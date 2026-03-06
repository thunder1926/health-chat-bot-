import os
try:
    import streamlit as st  # type: ignore[import]
except Exception as _e:
    raise SystemExit(
        "Streamlit is not installed. Install it with: pip install -r requirements.txt (includes 'streamlit')."
    ) from _e

try:
    from query_rag import query_db  # your existing RAG function
    QUERY_AVAILABLE = True
    QUERY_IMPORT_ERROR: str | None = None
except Exception as _qe:
    query_db = None  # type: ignore
    QUERY_AVAILABLE = False
    QUERY_IMPORT_ERROR = str(_qe)

# --- Page setup ---
st.set_page_config(
    page_title="PDF Multilingual Chatbot",
    page_icon="🧪",
    layout="wide"
)

# --- Env checks ---
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
API_KEY_PRESENT = bool(GOOGLE_API_KEY or GEMINI_API_KEY)

# --- UI text for 22 Indian languages + English (updated titles) ---
ui_text = {
    "English": {"title": "Pulse AI 🧪", "placeholder": "Ask something about the PDF...",
                "examples": ["What are the symptoms of dengue?", "How is malaria transmitted?", "How can we prevent malaria?"]},
    "Hindi": {"title": "Pulse AI 🧪", "placeholder": "पीडीएफ के बारे में कुछ पूछें...",
              "examples": ["डेंगू के लक्षण क्या हैं?", "मलेरिया कैसे फैलता है?", "हम मलेरिया से कैसे बच सकते हैं?"]},
    "Bengali": {"title": "Pulse AI 🧪", "placeholder": "পিডিএফ সম্পর্কে কিছু জিজ্ঞাসা করুন...",
                "examples": ["ডেঙ্গুর লক্ষণ কী?", "ম্যালেরিয়া কীভাবে ছড়ায়?", "আমরা ম্যালেরিয়ার থেকে কিভাবে রক্ষা পাব?"]},
    "Telugu": {"title": "Pulse AI 🧪", "placeholder": "PDF గురించి ఏదైనా అడగండి...",
               "examples": ["డెంగ్యూ లక్షణాలు ఏమిటి?", "మలేరియా ఎలా ప్రసారం అవుతుంది?", "మనం మలేరియా నుండి ఎలా రక్షించగలం?"]},
    "Marathi": {"title": "Pulse AI 🧪", "placeholder": "PDF बद्दल काही विचारा...",
                "examples": ["डेंग्याचे लक्षणे कोणती आहेत?", "मलेरिया कसे पसरणे?", "आपण मलेरियापासून कसे वाचू शकतो?"]},
    "Tamil": {"title": "Pulse AI 🧪", "placeholder": "PDF பற்றி ஏதாவது கேளுங்கள்...",
              "examples": ["டெங்குவின் அறிகுறிகள் என்ன?", "மலேரியா எவ்வாறு பரவுகிறது?", "நாம் மலேரியாவிலிருந்து எப்படி பாதுகாப்பாக இருக்கலாம்?"]},
    "Gujarati": {"title": "Pulse AI 🧪", "placeholder": "PDF વિશે કંઈક પૂછો...",
                 "examples": ["ડેંગ્યુના લક્ષણો શું છે?", "મલેરિયા કેવી રીતે ફેલાય છે?", "અમે મલેરિયાથી કેવી રીતે બચી શકીએ?"]},
    "Kannada": {"title": "Pulse AI 🧪", "placeholder": "PDF ಬಗ್ಗೆ ಏನಾದರೂ ಕೇಳಿ...",
                "examples": ["ಡೆಂಗ್ಯೂ ಲಕ್ಷಣಗಳು ಯಾವುವು?", "ಮಲೆರಿಯಾ ಹೇಗೆ ಹರಡುತ್ತದೆ?", "ನಾವು ಮಲೆರಿಯಾ ಬಗ್ಗೆ ಹೇಗೆ ತಪ್ಪಿಸಿಕೊಳ್ಳಬಹುದು?"]},
    "Malayalam": {"title": "Pulse AI 🧪", "placeholder": "PDF സംബന്ധിച്ച ചില ചോദ്യങ്ങൾ ചോദിക്കൂ...",
                  "examples": ["ഡെംഗ്യു ലക്ഷണങ്ങൾ എന്തെല്ലാം?", "മലേറിയ എങ്ങനെ പടരും?", "മലേറിയയിൽ നിന്ന് നമ്മെ എങ്ങനെ രക്ഷിക്കാം?"]},
    "Odia": {"title": "Pulse AI 🧪", "placeholder": "PDF ବିଷୟରେ କିଛି ପଚାରନ୍ତୁ...",
             "examples": ["ଡେଙ୍ଗୁର ଲକ୍ଷଣ କଣ?", "ମାଲେରିଆ କେମିତି ପ୍ରସାରିତ ହୁଏ?", "ଆମେ କିପରି ମାଲେରିଆରୁ ବଚିପାରିବା?"]},
    "Punjabi": {"title": "Pulse AI 🧪", "placeholder": "PDF ਬਾਰੇ ਕੁਝ ਪੁੱਛੋ...",
                "examples": ["ਡੇਂਗੂ ਦੇ ਲੱਛਣ ਕੀ ਹਨ?", "ਮਲੇਰੀਆ ਕਿਵੇਂ ਫੈਲਦਾ ਹੈ?", "ਅਸੀਂ ਮਲੇਰੀਆ ਤੋਂ ਕਿਵੇਂ ਬਚ ਸਕਦੇ ਹਾਂ?"]},
    "Assamese": {"title": "Pulse AI 🧪", "placeholder": "PDF সম্পৰ্কে কিবা সুধক...",
                 "examples": ["ডেঙ্গুৰ লক্ষণ কি কি?", "মেলেৰিয়া কেনেকৈ ছড়ায়?", "আমি কেনেকৈ মেলেৰিয়াৰ পৰা বাচি থাকিব পাৰিম?"]},
    "Urdu": {"title": "Pulse AI 🧪", "placeholder": "PDF کے بارے میں کچھ پوچھیں...",
             "examples": ["ڈینگی کی علامات کیا ہیں؟", "ملیریا کیسے پھیلتا ہے؟", "ہم ملیریا سے کیسے بچ سکتے ہیں؟"]},
    "Kashmiri": {"title": "Pulse AI 🧪", "placeholder": "PDF بابت کچھ پوچھو...",
                  "examples": ["ڈینگی کی علامات کیا ہیں؟", "ملیریا کیسے پھیلتا ہے؟", "ہم ملیریا سے کیسے بچ سکتے ہیں؟"]},
    "Maithili": {"title": "Pulse AI 🧪", "placeholder": "PDF के बारे में कुछ पूछू...",
                 "examples": ["डेंगू के लक्षण की-की अछि?", "मलेरिया कतेक फैलैत अछि?", "हम मलेरियासँ कियेक बची?"]},
    "Sanskrit": {"title": "Pulse AI 🧪", "placeholder": "PDF विषये किमपि पृच्छतु...",
                 "examples": ["डेंगु लक्ष्णानि का?", "मलेरिया कथं प्रसारितः?", "कथं मलेरियात् रक्षामः?"]},
    "Dogri": {"title": "Pulse AI 🧪", "placeholder": "PDF बारे कुछ पूछो...",
              "examples": ["डेंगू के लक्षण क्या हैं?", "मलेरिया कैसे फैलता है?", "हम मलेरिया से कैसे बच सकते हैं?"]},
    "Bodo": {"title": "Pulse AI 🧪", "placeholder": "PDF आरो दाबा हागो...",
             "examples": ["डेंगू सिम्पटम्स फाइ?", "मलेरिया हागो फेलाय?", "आमी मलेरिया खों बचायो?"]},
    "Santhali": {"title": "Pulse AI 🧪", "placeholder": "PDF रे बारे में पूछु...",
                 "examples": ["डेंगू के लक्षण?", "मलेरिया कोना फैलाए?", "हम मलेरिया से कोना बचाए?"]},
    "Manipuri": {"title": "Pulse AI 🧪", "placeholder": "PDF বিষয়ে কিবা সুধক...",
                 "examples": ["ডেঙ্গুৰ লক্ষণ কি কি?", "মেলেৰিয়া কেনেকৈ ছড়ায়?", "আমি কেনেকৈ মেলেৰিয়াৰ পৰা বাচি থাকিব পাৰিম?"]},
    "Same as question": {"title": "Pulse AI 🧪", "placeholder": "Type question here...", "examples": ["Type your question directly."]}
}


# --- Custom CSS ---
st.markdown("""
<style>
.chat-container {max-height:500px; overflow-y:auto; padding:10px; border:1px solid #ddd; border-radius:10px; background-color:#f8f8f8;}
.user-bubble {text-align:right; background-color:#DCF8C6; color:black; padding:10px; border-radius:10px; margin:5px; max-width:70%; margin-left:auto; word-wrap:break-word;}
.bot-bubble {text-align:left; background-color:#ECECEC; color:black; padding:10px; border-radius:10px; margin:5px; max-width:70%; word-wrap:break-word;}
</style>
""", unsafe_allow_html=True)

# --- Session state ---
if "history" not in st.session_state: st.session_state.history = []
if "lang_select" not in st.session_state: st.session_state.lang_select = "English"
if "input_text" not in st.session_state: st.session_state.input_text = ""

# --- Sidebar language selector ---
st.sidebar.title("Select Language")
st.sidebar.selectbox(
    "Language",
    list(ui_text.keys()),
    index=list(ui_text.keys()).index(st.session_state.lang_select),
    key="lang_select"
)

# --- Page title ---
st.markdown(f"<h1>{ui_text[st.session_state.lang_select]['title']}</h1>", unsafe_allow_html=True)
st.markdown("---")

if not API_KEY_PRESENT:
    st.warning(
        "Google API key not set. Set environment variable GOOGLE_API_KEY (preferred) or GEMINI_API_KEY to enable answers.",
        icon="⚠️",
    )
    with st.expander("How to set the key (PowerShell)"):
        st.code(
            "$env:GOOGLE_API_KEY = \"<your_api_key>\"\n# or\n$env:GEMINI_API_KEY = \"<your_api_key>\"",
            language="powershell",
        )
if not QUERY_AVAILABLE:
    st.error(
        (
            "RAG backend isn't available because a dependency is missing.\n\n"
            f"Import error: {QUERY_IMPORT_ERROR or 'unknown'}\n\n"
            "Try: pip install -r requirements.txt\n"
            "Or individually: pip install langchain-google-genai google-generativeai deep-translator langchain-community langchain-chroma chromadb pypdf"
        ),
        icon="🧩",
    )

# --- Example questions ---
st.markdown("**Example Questions (click to auto-fill):**")
examples = ui_text[st.session_state.lang_select]["examples"]
ex_cols = st.columns(len(examples))
for idx, ex in enumerate(examples):
    if ex_cols[idx].button(ex):
        st.session_state.input_text = ex

# --- Send function ---
def send_message():
    user_msg = st.session_state.input_text
    if not user_msg or user_msg.strip() == "":
        return
    if not API_KEY_PRESENT:
        bot_msg = "⚠️ API key missing. Please set GOOGLE_API_KEY or GEMINI_API_KEY and try again."
    elif QUERY_AVAILABLE:
        try:
            bot_msg = query_db(
                user_msg.strip(),
                lang=None if st.session_state.lang_select == "Same as question" else st.session_state.lang_select,
            )
        except Exception as e:
            bot_msg = f"⚠️ Sorry, something went wrong while generating the answer: {e}"
    else:
        bot_msg = "🧩 Backend not ready. Install: pip install langchain-google-genai google-generativeai"
    st.session_state.history.append({"user": user_msg, "bot": bot_msg})

# --- Chat input form with automatic clearing ---
with st.form(key="chat_form", clear_on_submit=True):
    user_input = st.text_input(
        "Type your question here:",
        value="",
        key="input_text",
        placeholder=ui_text[st.session_state.lang_select]["placeholder"]
    )
    submit = st.form_submit_button("Send")
    if submit:
        send_message()

# --- Display chat ---
st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
for chat in st.session_state.history:
    st.markdown(f"<div class='user-bubble'>{chat['user']}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='bot-bubble'>{chat['bot']}</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)


# import streamlit as st
# from query_rag import query_db  # your existing RAG function

# # --- Page setup ---
# st.set_page_config(
#     page_title="PDF Multilingual Chatbot",
#     page_icon="🤖",
#     layout="wide"
# )

# # --- UI text for languages ---
# ui_text = {
#     "English": {"title": "PDF Chatbot 🤖", "placeholder": "Ask something about the PDF...",
#                 "examples": ["What are the symptoms of dengue?", "How is malaria transmitted?", "How can we prevent malaria?"]},
#     "Hindi": {"title": "पीडीएफ चैटबॉट 🤖", "placeholder": "पीडीएफ के बारे में कुछ पूछें...",
#               "examples": ["डेंगू के लक्षण क्या हैं?", "मलेरिया कैसे फैलता है?", "हम मलेरिया से कैसे बच सकते हैं?"]},
#     "Bengali": {"title": "পিডিএফ চ্যাটবট 🤖", "placeholder": "পিডিএফ সম্পর্কে কিছু জিজ্ঞাসা করুন...",
#                 "examples": ["ডেঙ্গুর লক্ষণ কী?", "ম্যালেরিয়া কীভাবে ছড়ায়?", "আমরা ম্যালেরিয়ার থেকে কিভাবে রক্ষা পাব?"]},
#     "Telugu": {"title": "PDF చాట్‌బాట్ 🤖", "placeholder": "PDF గురించి ఏదైనా అడగండి...",
#                "examples": ["డెంగ్యూ లక్షణాలు ఏమిటి?", "మలేరియా ఎలా ప్రసారం అవుతుంది?", "మనం మలేరియా నుండి ఎలా రక్షించగలం?"]},
#     "Marathi": {"title": "PDF चॅटबॉट 🤖", "placeholder": "PDF बद्दल काही विचारा...",
#                 "examples": ["डेंग्याचे लक्षणे कोणती आहेत?", "मलेरिया कसे पसरणे?", "आपण मलेरियापासून कसे वाचू शकतो?"]},
#     "Tamil": {"title": "PDF சாட்பாட் 🤖", "placeholder": "PDF பற்றி ஏதாவது கேளுங்கள்...",
#               "examples": ["டெங்குவின் அறிகுறிகள் என்ன?", "மலேரியா எவ்வாறு பரவுகிறது?", "நாம் மலேரியாவிலிருந்து எப்படி பாதுகாப்பாக இருக்கலாம்?"]},
#     "Gujarati": {"title": "PDF ચેટબોટ 🤖", "placeholder": "PDF વિશે કંઈક પૂછો...",
#                  "examples": ["ડેંગ્યુના લક્ષણો શું છે?", "મલેરિયા કેવી રીતે ફેલાય છે?", "અમે મલેરિયાથી કેવી રીતે બચી શકીએ?"]},
#     "Kannada": {"title": "PDF ಚಾಟ್‌ಬಾಟ್ 🤖", "placeholder": "PDF ಬಗ್ಗೆ ಏನಾದರೂ ಕೇಳಿ...",
#                 "examples": ["ಡೆಂಗ್ಯೂ ಲಕ್ಷಣಗಳು ಯಾವುವು?", "ಮಲೆರಿಯಾ ಹೇಗೆ ಹರಡುತ್ತದೆ?", "ನಾವು ಮಲೆರಿಯಾ ಬಗ್ಗೆ ಹೇಗೆ ತಪ್ಪಿಸಿಕೊಳ್ಳಬಹುದು?"]},
#     "Malayalam": {"title": "PDF ചാറ്റ്ബോട്ട് 🤖", "placeholder": "PDF സംബന്ധിച്ച ചില ചോദ്യങ്ങൾ ചോദിക്കൂ...",
#                   "examples": ["ഡെംഗ്യു ലക്ഷണങ്ങൾ എന്തെല്ലാം?", "മലേറിയ എങ്ങനെ പടരും?", "മലേറിയയിൽ നിന്ന് നമ്മെ എങ്ങനെ രക്ഷിക്കാം?"]},
#     "Odia": {"title": "PDF ଚାଟବୋଟ 🤖", "placeholder": "PDF ବିଷୟରେ କିଛି ପଚାରନ୍ତୁ...",
#              "examples": ["ଡେଙ୍ଗୁର ଲକ୍ଷଣ କଣ?", "ମାଲେରିଆ କେମିତି ପ୍ରସାରିତ ହୁଏ?", "ଆମେ କିପରି ମାଲେରିଆରୁ ବଚିପାରିବା?"]},
#     "Punjabi": {"title": "ਪੀਡੀਐਫ ਚੈਟਬੌਟ 🤖", "placeholder": "PDF ਬਾਰੇ ਕੁਝ ਪੁੱਛੋ...",
#                 "examples": ["ਡੇਂਗੂ ਦੇ ਲੱਛਣ ਕੀ ਹਨ?", "ਮਲੇਰੀਆ ਕਿਵੇਂ ਫੈਲਦਾ ਹੈ?", "ਅਸੀਂ ਮਲੇਰੀਆ ਤੋਂ ਕਿਵੇਂ ਬਚ ਸਕਦੇ ਹਾਂ?"]},
#     "Assamese": {"title": "PDF চেটবট 🤖", "placeholder": "PDF সম্পৰ্কে কিবা সুধক...",
#                  "examples": ["ডেঙ্গুৰ লক্ষণ কি কি?", "মেলেৰিয়া কেনেকৈ ছড়ায়?", "আমি কেনেকৈ মেলেৰিয়াৰ পৰা বাচি থাকিব পাৰিম?"]},
#     "Urdu": {"title": "پی ڈی ایف چیٹ بوٹ 🤖", "placeholder": "PDF کے بارے میں کچھ پوچھیں...",
#              "examples": ["ڈینگی کی علامات کیا ہیں؟", "ملیریا کیسے پھیلتا ہے؟", "ہم ملیریا سے کیسے بچ سکتے ہیں؟"]},
#     "Kashmiri": {"title": "PDF چیٹ بوٹ 🤖", "placeholder": "PDF بابت کچھ پوچھو...",
#                   "examples": ["ڈینگی کی علامات کیا ہیں؟", "ملیریا کیسے پھیلتا ہے؟", "ہم ملیریا سے کیسے بچ سکتے ہیں؟"]},
#     "Maithili": {"title": "PDF चाटबोट 🤖", "placeholder": "PDF के बारे में कुछ पूछू...",
#                  "examples": ["डेंगू के लक्षण की-की अछि?", "मलेरिया कतेक फैलैत अछि?", "हम मलेरियासँ कियेक बची?"]},
#     "Sanskrit": {"title": "PDF संवादक 🤖", "placeholder": "PDF विषये किमपि पृच्छतु...",
#                  "examples": ["डेंगु लक्ष्णानि का?", "मलेरिया कथं प्रसारितः?", "कथं मलेरियात् रक्षामः?"]},
#     "Dogri": {"title": "PDF चैटबॉट 🤖", "placeholder": "PDF बारे कुछ पूछो...",
#               "examples": ["डेंगू के लक्षण क्या हैं?", "मलेरिया कैसे फैलता है?", "हम मलेरिया से कैसे बच सकते हैं?"]},
#     "Bodo": {"title": "PDF खैटबोट 🤖", "placeholder": "PDF आरो दाबा हागो...",
#              "examples": ["डेंगू सिम्पटम्स फाइ?", "मलेरिया हागो फेलाय?", "आमी मलेरिया खों बचायो?"]},
#     "Santhali": {"title": "PDF चाटबोट 🤖", "placeholder": "PDF रे बारे में पूछु...",
#                  "examples": ["डेंगू के लक्षण?", "मलेरिया कोना फैलाए?", "हम मलेरिया से कोना बचाए?"]},
#     "Manipuri": {"title": "PDF চ্যাটবট 🤖", "placeholder": "PDF বিষয়ে কিবা সুধক...",
#                  "examples": ["ডেঙ্গুৰ লক্ষণ কি কি?", "মেলেৰিয়া কেনেকৈ ছড়ায়?", "আমি কেনেকৈ মেলেৰিয়াৰ পৰা বাচি থাকিব পাৰিম?"]},
#     "Same as question": {"title": "PDF Chatbot 🤖", "placeholder": "Type question here...", "examples": ["Type your question directly."]}
#     # Add all 22 languages here
# }

# # --- CSS ---
# st.markdown("""
# <style>
# .chat-container {max-height:500px; overflow-y:auto; padding:10px; border:1px solid #ddd; border-radius:10px; background-color:#f8f8f8;}
# .user-bubble {text-align:right; background-color:#DCF8C6; color:black; padding:10px; border-radius:10px; margin:5px; max-width:70%; margin-left:auto; word-wrap:break-word;}
# .bot-bubble {text-align:left; background-color:#ECECEC; color:black; padding:10px; border-radius:10px; margin:5px; max-width:70%; word-wrap:break-word;}
# </style>
# """, unsafe_allow_html=True)

# # --- Session state ---
# if "history" not in st.session_state: st.session_state.history = []
# if "input_text" not in st.session_state: st.session_state.input_text = ""
# if "lang_select" not in st.session_state: st.session_state.lang_select = "English"

# # --- Sidebar language selector ---
# st.sidebar.title("Select Language")
# st.session_state.lang_select = st.sidebar.selectbox(
#     "Language",
#     list(ui_text.keys()),
#     index=list(ui_text.keys()).index(st.session_state.lang_select)
# )

# # --- Page title ---
# st.markdown(f"<h1>{ui_text[st.session_state.lang_select]['title']}</h1>", unsafe_allow_html=True)
# st.markdown("---")

# # --- Example questions ---
# st.markdown("**Example Questions (click to auto-fill):**")
# examples = ui_text[st.session_state.lang_select]["examples"]
# ex_cols = st.columns(len(examples))
# for idx, ex in enumerate(examples):
#     if ex_cols[idx].button(ex):
#         st.session_state.input_text = ex  # set before widget is rendered

# # --- Send function ---
# def send_message():
#     user_msg = st.session_state.input_text
#     if not user_msg.strip():
#         return
#     bot_msg = query_db(
#         user_msg.strip(),
#         lang=None if st.session_state.lang_select == "Same as question" else st.session_state.lang_select
#     )
#     st.session_state.history.append({"user": user_msg, "bot": bot_msg})
#     # DO NOT modify st.session_state.input_text here! Let the form handle clearing

# # --- Chat input form ---
# with st.form(key="chat_form", clear_on_submit=True):  # clear_on_submit clears the input automatically
#     st.text_input(
#         "Type your question here:",
#         value=st.session_state.input_text,
#         key="input_text",
#         placeholder=ui_text[st.session_state.lang_select]["placeholder"]
#     )
#     submit = st.form_submit_button("Send")
#     if submit:
#         send_message()

# # --- Display chat ---
# st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
# for chat in st.session_state.history:
#     st.markdown(f"<div class='user-bubble'>{chat['user']}</div>", unsafe_allow_html=True)
#     st.markdown(f"<div class='bot-bubble'>{chat['bot']}</div>", unsafe_allow_html=True)
# st.markdown("</div>", unsafe_allow_html=True)



# # streamlit_chatbot_ui.py
# import streamlit as st
# from query_rag import query_db  # your existing RAG function

# # --- Page setup ---
# st.set_page_config(
#     page_title="PDF Multilingual Chatbot",
#     page_icon="🤖",
#     layout="wide"
# )

# # --- Full UI text for 21 Indian languages + English ---
# ui_text = {
#     "English": {
#         "title": "PDF Chatbot 🤖",
#         "placeholder": "Ask something about the PDF...",
#         "examples": [
#             "What are the symptoms of dengue?",
#             "How is malaria transmitted?",
#             "How can we prevent malaria?"
#         ]
#     },
#     "Hindi": {
#         "title": "पीडीएफ चैटबॉट 🤖",
#         "placeholder": "पीडीएफ के बारे में कुछ पूछें...",
#         "examples": [
#             "डेंगू के लक्षण क्या हैं?",
#             "मलेरिया कैसे फैलता है?",
#             "हम मलेरिया से कैसे बच सकते हैं?"
#         ]
#     },
#     "Bengali": {
#         "title": "পিডিএফ চ্যাটবট 🤖",
#         "placeholder": "পিডিএফ সম্পর্কে কিছু জিজ্ঞাসা করুন...",
#         "examples": [
#             "ডেঙ্গুর লক্ষণ কী?",
#             "ম্যালেরিয়া কীভাবে ছড়ায়?",
#             "আমরা ম্যালেরিয়ার থেকে কিভাবে রক্ষা পাব?"
#         ]
#     },
#     "Tamil": {
#         "title": "PDF சாட்பாட் 🤖",
#         "placeholder": "PDF பற்றி ஏதாவது கேளுங்கள்...",
#         "examples": [
#             "டெங்குவின் அறிகுறிகள் என்ன?",
#             "மலேரியா எவ்வாறு பரவுகிறது?",
#             "நாம் மலேரியாவிலிருந்து எப்படி பாதுகாப்பாக இருக்கலாம்?"
#         ]
#     },
#     "Telugu": {
#         "title": "PDF చాట్‌బాట్ 🤖",
#         "placeholder": "PDF గురించి ఏదైనా అడగండి...",
#         "examples": [
#             "డెంగ్యూ లక్షణాలు ఏమిటి?",
#             "మలేరియా ఎలా ప్రసారం అవుతుంది?",
#             "మనం మలేరియా నుండి ఎలా రక్షించుకోగలం?"
#         ]
#     },
#     "Marathi": {
#         "title": "PDF चॅटबॉट 🤖",
#         "placeholder": "PDF बद्दल काही विचारा...",
#         "examples": [
#             "डेंग्याचे लक्षणे कोणती आहेत?",
#             "मलेरिया कसे पसरणे?",
#             "आपण मलेरियापासून कसे वाचू शकतो?"
#         ]
#     },
#     "Gujarati": {
#         "title": "PDF ચેટબોટ 🤖",
#         "placeholder": "PDF વિશે કંઈક પૂછો...",
#         "examples": [
#             "ડેંગ્યુના લક્ષણો શું છે?",
#             "મલેરિયા કેવી રીતે ફેલાય છે?",
#             "અમે મલેરિયાથી કેવી રીતે બચી શકીએ?"
#         ]
#     },
#     "Kannada": {
#         "title": "PDF ಚಾಟ್‌ಬಾಟ್ 🤖",
#         "placeholder": "PDF ಬಗ್ಗೆ ಏನಾದರೂ ಕೇಳಿ...",
#         "examples": [
#             "ಡೆಂಗ್ಯೂ ಲಕ್ಷಣಗಳು ಯಾವುವು?",
#             "ಮಲೆರಿಯಾ ಹೇಗೆ ಹರಡುತ್ತದೆ?",
#             "ನಾವು ಮಲೆರಿಯಾ ಬಗ್ಗೆ ಹೇಗೆ ತಪ್ಪಿಸಿಕೊಳ್ಳಬಹುದು?"
#         ]
#     },
#     "Malayalam": {
#         "title": "PDF ചാറ്റ്ബോട്ട് 🤖",
#         "placeholder": "PDF സംബന്ധിച്ച ചില ചോദ്യങ്ങൾ ചോദിക്കൂ...",
#         "examples": [
#             "ഡെംഗ്യു ലക്ഷണങ്ങൾ എന്തെല്ലാം?",
#             "മലേറിയ എങ്ങനെ പടരും?",
#             "മലേറിയയിൽ നിന്ന് നമ്മെ എങ്ങനെ രക്ഷിക്കാം?"
#         ]
#     },
#     "Punjabi": {
#         "title": "ਪੀਡੀਐਫ ਚੈਟਬੌਟ 🤖",
#         "placeholder": "PDF ਬਾਰੇ ਕੁਝ ਪੁੱਛੋ...",
#         "examples": [
#             "ਡੇਂਗੂ ਦੇ ਲੱਛਣ ਕੀ ਹਨ?",
#             "ਮਲੇਰੀਆ ਕਿਵੇਂ ਫੈਲਦਾ ਹੈ?",
#             "ਅਸੀਂ ਮਲੇਰੀਆ ਤੋਂ ਕਿਵੇਂ ਬਚ ਸਕਦੇ ਹਾਂ?"
#         ]
#     },
#     "Odia": {
#         "title": "PDF ଚାଟବୋଟ 🤖",
#         "placeholder": "PDF ବିଷୟରେ କିଛି ପଚାରନ୍ତୁ...",
#         "examples": [
#             "ଡେଙ୍ଗୁର ଲକ୍ଷଣ କଣ?",
#             "ମାଲେରିଆ କେମିତି ପ୍ରସାରିତ ହୁଏ?",
#             "ଆମେ କିପରି ମାଲେରିଆରୁ ବଚିପାରିବା?"
#         ]
#     },
#     "Assamese": {
#         "title": "PDF চেটবট 🤖",
#         "placeholder": "PDF সম্পৰ্কে কিবা সুধক...",
#         "examples": [
#             "ডেঙ্গুৰ লক্ষণ কি কি?",
#             "মেলেৰিয়া কেনেকৈ ছড়ায়?",
#             "আমি কেনেকৈ মেলেৰিয়াৰ পৰা বাচি থাকিব পাৰিম?"
#         ]
#     },
#     "Urdu": {
#         "title": "پی ڈی ایف چیٹ بوٹ 🤖",
#         "placeholder": "PDF کے بارے میں کچھ پوچھیں...",
#         "examples": [
#             "ڈینگی کی علامات کیا ہیں؟",
#             "ملیریا کیسے پھیلتا ہے؟",
#             "ہم ملیریا سے کیسے بچ سکتے ہیں؟"
#         ]
#     },
#     "Kashmiri": {
#         "title": "PDF چیٹ بوٹ 🤖",
#         "placeholder": "PDF بابت کچھ پوچھو...",
#         "examples": [
#             "ڈینگی کی علامات کیا ہیں؟",
#             "ملیریا کیسے پھیلتا ہے؟",
#             "ہم ملیریا سے کیسے بچ سکتے ہیں؟"
#         ]
#     },
#     "Maithili": {
#         "title": "PDF चाटबोट 🤖",
#         "placeholder": "PDF के बारे में कुछ पूछू...",
#         "examples": [
#             "डेंगू के लक्षण की-की अछि?",
#             "मलेरिया कतेक फैलैत अछि?",
#             "हम मलेरियासँ कियेक बची?"
#         ]
#     },
#     "Sanskrit": {
#         "title": "PDF संवादक 🤖",
#         "placeholder": "PDF विषये किमपि पृच्छतु...",
#         "examples": [
#             "डेंगु लक्ष्णानि का?",
#             "मलेरिया कथं प्रसारितः?",
#             "कथं मलेरियात् रक्षामः?"
#         ]
#     },
#     "Dogri": {
#         "title": "PDF चैटबॉट 🤖",
#         "placeholder": "PDF बारे कुछ पूछो...",
#         "examples": [
#             "डेंगू के लक्षण क्या हैं?",
#             "मलेरिया कैसे फैलता है?",
#             "हम मलेरिया से कैसे बच सकते हैं?"
#         ]
#     },
#     "Bodo": {
#         "title": "PDF खैटबोट 🤖",
#         "placeholder": "PDF आरो दाबा हागो...",
#         "examples": [
#             "डेंगू सिम्पटम्स फाइ?",
#             "मलेरिया हागो फेलाय?",
#             "आमी मलेरिया खों बचायो?"
#         ]
#     },
#     "Santhali": {
#         "title": "PDF चाटबोट 🤖",
#         "placeholder": "PDF रे बारे में पूछु...",
#         "examples": [
#             "डेंगू के लक्षण?",
#             "मलेरिया कोना फैलाए?",
#             "हम मलेरिया से कोना बचाए?"
#         ]
#     },
#     "Manipuri": {
#         "title": "PDF চ্যাটবট 🤖",
#         "placeholder": "PDF বিষয়ে কিবা সুধক...",
#         "examples": [
#             "ডেঙ্গুৰ লক্ষণ কি কি?",
#             "মেলেৰিয়া কেনেকৈ ছড়ায়?",
#             "আমি কেনেকৈ মেলেৰিয়াৰ পৰা বাচি থাকিব পাৰিম?"
#         ]
#     },
#     "Same as question": {
#         "title": "PDF Chatbot 🤖",
#         "placeholder": "Type question here...",
#         "examples": [
#             "Type your question directly."
#         ]
#     }
# }

# # --- Custom CSS for chat bubbles and layout ---
# st.markdown("""
# <style>
# .chat-container {
#     max-height: 500px;
#     overflow-y: auto;
#     padding: 10px;
#     border: 1px solid #ddd;
#     border-radius: 10px;
#     background-color: #f8f8f8;
# }
# .user-bubble {
#     text-align: right;
#     background-color: #DCF8C6;
#     color: black;
#     padding: 10px;
#     border-radius: 10px;
#     margin: 5px;
#     max-width: 70%;
#     margin-left: auto;
#     word-wrap: break-word;
# }
# .bot-bubble {
#     text-align: left;
#     background-color: #ECECEC;
#     color: black;
#     padding: 10px;
#     border-radius: 10px;
#     margin: 5px;
#     max-width: 70%;
#     word-wrap: break-word;
# }
# </style>
# """, unsafe_allow_html=True)

# # --- Session state ---
# if "history" not in st.session_state:
#     st.session_state.history = []
# if "lang" not in st.session_state:
#     st.session_state.lang = "English"

# # --- Top-right language selector ---
# col1, col2 = st.columns([8, 1])
# with col2:
#     st.selectbox(
#         "Language",
#         list(ui_text.keys()),
#         index=list(ui_text.keys()).index(st.session_state.lang),
#         key="lang"
#     )

# # --- Page title ---
# with col1:
#     st.markdown(f"<h1 style='text-align:left;'>{ui_text[st.session_state.lang]['title']}</h1>", unsafe_allow_html=True)
# st.markdown("---")

# # --- Example questions ---
# st.markdown("**Example Questions (click to auto-fill):**")
# examples = ui_text[st.session_state.lang]["examples"]
# ex_cols = st.columns(len(examples))
# for idx, ex in enumerate(examples):
#     if ex_cols[idx].button(ex):
#         st.session_state.input_text = ex
#         st.session_state.send_flag = True

# # --- Send function ---
# def send_message():
#     user_msg = st.session_state.input_text
#     if user_msg.strip() == "":
#         return
#     bot_msg = query_db(
#         user_msg,
#         lang=None if st.session_state.lang == "Same as question" else st.session_state.lang
#     )
#     st.session_state.history.append({"user": user_msg, "bot": bot_msg})
#     st.session_state.input_text = ""

# # --- Chat input ---
# st.text_input(
#     "Type your question here:",
#     key="input_text",
#     on_change=send_message,
#     placeholder=ui_text[st.session_state.lang]["placeholder"]
# )
# st.button("Send", on_click=send_message)

# # --- Display chat ---
# st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
# for chat in st.session_state.history:
#     st.markdown(f"<div class='user-bubble'>{chat['user']}</div>", unsafe_allow_html=True)
#     st.markdown(f"<div class='bot-bubble'>{chat['bot']}</div>", unsafe_allow_html=True)
# st.markdown("</div>", unsafe_allow_html=True)
