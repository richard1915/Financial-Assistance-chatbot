# chatbot.py
import requests

# ---------------- Hugging Face IBM Granite Setup (optional) ----------------
HF_TOKEN = ""   # your Hugging Face token
IBM_MODEL_URL = "https://api-inference.huggingface.co/models/ibm-granite/granite-2b-instruct"
HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"}

def query_ibm_granite(prompt: str) -> str:
    """
    Query IBM Granite model via Hugging Face API.
    Returns generated text or None if inaccessible.
    """
    try:
        response = requests.post(
            IBM_MODEL_URL,
            headers=HEADERS,
            json={"inputs": prompt, "parameters": {"max_new_tokens": 150}},
            timeout=60
        )
        response.raise_for_status()
        data = response.json()

        if isinstance(data, list) and "generated_text" in data[0]:
            return data[0]["generated_text"].strip()
        return None
    except Exception:
        return None  # silent fail if IBM Granite inaccessible

# ---------------- Rule-based Chatbot ----------------
def rule_based_chat(user_input: str, user_type: str = "student") -> str:
    msg = user_input.lower()
    if user_type == "student":
        if "loan" in msg or "education" in msg:
            return "As a student, minimize loans. Look for scholarships, part-time jobs, and use budgeting apps."
        elif "save" in msg or "budget" in msg:
            return "Try the 50/30/20 rule: 50% needs, 30% wants, 20% savings. Even ₹500/month makes a difference."
        else:
            return "Track expenses daily, avoid impulse buys, and set a savings target."
    elif user_type == "employee":
        if "tax" in msg:
            return "Use Section 80C (PPF, ELSS, EPF) to save tax. Also check HRA and health insurance deductions."
        elif "investment" in msg or "invest" in msg:
            return "Start SIPs in index funds, keep an emergency fund (3–6 months), and diversify with safe options."
        else:
            return "Split salary: 50% needs, 30% wants, 20% savings. Automate savings after payday."
    elif user_type == "business_owner":
        if "cash flow" in msg:
            return "Keep 3-month reserves, track receivables, and negotiate supplier terms."
        elif "tax" in msg or "gst" in msg:
            return "File GST on time, maintain digital records, and use ITC benefits."
        elif "investment" in msg:
            return "Reinvest profits in growth, diversify into safe assets, and avoid over-leverage."
        else:
            return "Monitor cash flow weekly, separate accounts, and build reserves."
    return "I’m your finance assistant. Ask about savings, taxes, investments, or budgeting tips."

# ---------------- Main Chatbot ----------------
def finance_chatbot(user_input: str, user_type: str = "student") -> str:
    """
    Hybrid finance chatbot:
    1. Tries IBM Granite if accessible.
    2. Falls back to rule-based responses.
    """
    prompt = f"You are a helpful personal finance assistant. The user is a {user_type}. Question: {user_input}"
    ibm_reply = query_ibm_granite(prompt)
    if ibm_reply:
        return ibm_reply  # IBM Granite response
    return rule_based_chat(user_input, user_type)  # fallback

