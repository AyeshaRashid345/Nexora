
import streamlit as st
import uuid
from datetime import datetime
from groq import Groq
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

st.set_page_config(
    page_title="Nexora | Intelligent Support",
    page_icon="💠",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0B1120;
    color: white;
}
section[data-testid="stSidebar"] {
    background: #111B2E;
}
h1, h2, h3 {
    color: #8BAAFF;
}
</style>
""", unsafe_allow_html=True)

# API CONNECTION
api_key = st.secrets.get("GROQ_API_KEY", "")

if not api_key:
    st.error("GROQ_API_KEY is missing. Add it in Streamlit Secrets.")
    st.stop()

client = Groq(api_key=api_key)

# KNOWLEDGE BASE
knowledge_base = [
    {"category": "Shipping", "text": "Standard delivery takes 3 to 5 business days. Express delivery takes 1 to 2 business days. Customers receive tracking details after dispatch."},
    {"category": "Returns", "text": "Customers can return unused products within 7 days of delivery. Products must be in their original packaging."},
    {"category": "Refunds", "text": "Eligible refunds are processed within 5 to 7 business days after approval. Refund requests require a valid order ID."},
    {"category": "Payments", "text": "Customers can pay using available online payment methods or cash on delivery where supported."},
    {"category": "Damaged Products", "text": "Customers who receive damaged products should contact support with their order ID and photographs of the damaged item."},
    {"category": "Cancellation", "text": "Orders can be cancelled before dispatch. Once an order has been dispatched, cancellation may not be possible."}
]

@st.cache_resource
def load_search_engine():
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    docs = [item["text"] for item in knowledge_base]
    vectors = model.encode(
        docs,
        convert_to_numpy=True,
        normalize_embeddings=True
    )
    db = faiss.IndexFlatIP(vectors.shape[1])
    db.add(vectors.astype("float32"))
    return model, db

def search_knowledge(query):
    model, db = load_search_engine()
    vector = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )
    scores, indices = db.search(vector.astype("float32"), 3)

    return [
        knowledge_base[i]
        for i in indices[0]
        if i >= 0 and scores[0][list(indices[0]).index(i)] > 0.20
    ]

def nexora_chat(query):
    results = search_knowledge(query)
    context = "\n".join(
        f"{item['category']}: {item['text']}"
        for item in results
    )

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": f"""
You are Nexora, a professional customer support assistant.
Use this knowledge to answer customer questions:
{context}

Rules:
- Be friendly and clear.
- Never invent company policies.
- If information is missing, say so.
- Never invent order status or refund approval.
"""
            },
            {"role": "user", "content": query}
        ],
        temperature=0.3
    )
    return response.choices[0].message.content

# DEMO ORDER DATABASE
orders = {
    "NX1001": {
        "customer": "Zain",
        "product": "Wireless Headphones",
        "status": "Shipped",
        "delivery": "14 December 2026",
        "payment": "Paid"
    },
    "NX1002": {
        "customer": "Ayesha",
        "product": "Smart Watch",
        "status": "Processing",
        "delivery": "16 December 2026",
        "payment": "Paid"
    },
    "NX1003": {
        "customer": "Uzair",
        "product": "Laptop Stand",
        "status": "Delivered",
        "delivery": "10 December 2026",
        "payment": "Paid"
    }
}

# SESSION DATA
if "messages" not in st.session_state:
    st.session_state.messages = []

if "tickets" not in st.session_state:
    st.session_state.tickets = []

if "escalations" not in st.session_state:
    st.session_state.escalations = []

# NAVIGATION
st.sidebar.title("💠 NEXORA")
st.sidebar.caption("Intelligent Support. Effortless Experience.")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "AI Support",
        "Order Tracking",
        "Support Tickets",
        "Human Support",
        "Admin Panel"
    ]
)

# DASHBOARD
if page == "Dashboard":
    st.title("Welcome to Nexora")
    st.subheader("Intelligent Customer Support Platform")
    st.write("Your support experience, reimagined.")

    c1, c2, c3 = st.columns(3)
    c1.metric("AI Support", "Active")
    c2.metric("Demo Orders", len(orders))
    c3.metric("Support System", "Ready")

    st.info("Nexora combines AI-powered assistance, order tracking and customer support tools.")

# AI SUPPORT
elif page == "AI Support":
    st.title("AI Customer Support")
    st.write("Ask Nexora about shipping, returns, refunds and more.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("How can I help you today?")

    if prompt:
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Nexora is thinking..."):
                try:
                    answer = nexora_chat(prompt)
                    st.write(answer)
                except Exception as e:
                    answer = "Sorry, I could not process your request. Please try again."
                    st.error(answer)

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

# ORDER TRACKING
elif page == "Order Tracking":
    st.title("Track Your Order")
    order_id = st.text_input("Enter your Order ID")

    if st.button("Track Order"):
        order = orders.get(order_id.strip().upper())

        if order:
            st.success("Order found!")
            st.write("Customer:", order["customer"])
            st.write("Product:", order["product"])
            st.write("Status:", order["status"])
            st.write("Expected Delivery:", order["delivery"])
            st.write("Payment:", order["payment"])
        else:
            st.error("Order ID not found. Please check your ID.")

# SUPPORT TICKETS
elif page == "Support Tickets":
    st.title("Create a Support Ticket")

    name = st.text_input("Customer Name")
    issue = st.text_area("Describe your issue")

    if st.button("Create Ticket"):
        if name.strip() and issue.strip():
            ticket_id = "NX-TKT-" + uuid.uuid4().hex[:6].upper()

            ticket = {
                "ticket_id": ticket_id,
                "customer": name,
                "issue": issue,
                "status": "Open",
                "created_at": datetime.now().strftime("%d %B %Y, %I:%M %p")
            }

            st.session_state.tickets.append(ticket)
            st.success(f"Ticket created successfully! ID: {ticket_id}")
        else:
            st.warning("Please enter your name and issue.")

    st.subheader("Find a Ticket")
    search_id = st.text_input("Enter Ticket ID")

    if st.button("Check Ticket"):
        found = next(
            (t for t in st.session_state.tickets
             if t["ticket_id"] == search_id.strip().upper()),
            None
        )

        if found:
            st.write(found)
        else:
            st.error("Ticket not found.")

# HUMAN SUPPORT
elif page == "Human Support":
    st.title("Human Support Escalation")
    st.write("Forward a difficult issue for human review.")

    customer = st.text_input("Customer Name")
    issue = st.text_area("Customer Issue")
    reason = st.text_input("Reason for escalation")

    if st.button("Escalate to Human Support"):
        if customer.strip() and issue.strip() and reason.strip():
            escalation_id = "NX-ESC-" + uuid.uuid4().hex[:6].upper()

            st.session_state.escalations.append({
                "escalation_id": escalation_id,
                "customer": customer,
                "issue": issue,
                "reason": reason,
                "status": "Waiting for Human Support",
                "created_at": datetime.now().strftime("%d %B %Y, %I:%M %p")
            })

            st.success(f"Escalation created! ID: {escalation_id}")
            st.info("This is a demo escalation. No real support team has been notified.")
        else:
            st.warning("Please complete all fields.")

# ADMIN PANEL
elif page == "Admin Panel":
    st.title("Nexora Admin Dashboard")

    st.subheader("Support Overview")
    c1, c2 = st.columns(2)
    c1.metric("Total Tickets", len(st.session_state.tickets))
    c2.metric("Total Escalations", len(st.session_state.escalations))

    st.subheader("Support Tickets")
    if st.session_state.tickets:
        st.dataframe(st.session_state.tickets, use_container_width=True)
    else:
        st.info("No support tickets yet.")

    st.subheader("Human Escalations")
    if st.session_state.escalations:
        st.dataframe(st.session_state.escalations, use_container_width=True)
    else:
        st.info("No escalations yet.")
