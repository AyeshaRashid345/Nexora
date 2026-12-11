import streamlit as st
import uuid
from datetime import datetime
import psycopg2
def get_db_connection():
    return psycopg2.connect(
        st.secrets["NEON_DATABASE_URL"]
    )
def save_ticket(ticket_id, customer, issue, status):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO support_tickets
        (ticket_id, customer_name, issue, status)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (ticket_id) DO NOTHING
    """, (ticket_id, customer, issue, status))

    conn.commit()
    cur.close()
    conn.close()
def save_escalation(escalation_id, customer, issue, status="Pending"):
    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            INSERT INTO support_escalations
            (escalation_id, customer_name, issue, status)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (escalation_id) DO NOTHING
        """, (escalation_id, customer, issue, status))

        conn.commit()

    finally:
        cur.close()
        conn.close()
def get_all_tickets():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT ticket_id, customer_name, issue, status, created_at
        FROM support_tickets
        ORDER BY created_at DESC
    """)

    records = cur.fetchall()
    cur.close()
    conn.close()
    return records


def get_all_escalations():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT escalation_id, customer_name, issue, status, created_at
        FROM support_escalations
        ORDER BY created_at DESC
    """)

    records = cur.fetchall()
    cur.close()
    conn.close()
    return records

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

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx >= 0 and score >= 0.30:
            results.append({
                "category": knowledge_base[idx]["category"],
                "text": knowledge_base[idx]["text"],
                "score": float(score)
            })

    return results


def nexora_chat(query):
    q = query.lower()

    # Special verified response for damaged products
    if any(word in q for word in ["damaged", "broken", "defective"]):
        return (
            "I'm sorry your product arrived damaged. "
            "Please provide your order ID and clear photographs "
            "of the damaged product to customer support. "
            "Our verified policy does not specify whether a "
            "replacement or refund will be approved. "
            "Please contact support for further review."
        )

    results = search_knowledge(query)

    if not results:
        return (
            "I don't have verified information about this request. "
            "Please contact customer support for assistance."
        )

    context = "\\n".join(
        f"{item['category']}: {item['text']}"
        for item in results
    )

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": f"""
You are Nexora, a careful customer support assistant.

Use ONLY the verified knowledge below:
{context}

STRICT RULES:
- Never invent company policies.
- Never invent email addresses or contact details.
- Never invent order ID formats.
- Never promise refunds or replacements.
- Never suggest unsupported outcomes.
- If information is missing, say it is not available.
- Be friendly and concise.
"""
            },
            {"role": "user", "content": query}
        ],
        temperature=0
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

            save_ticket(
                ticket_id,
                name,
                issue,
                "Open"
            )

            st.success(f"Ticket created successfully! ID: {ticket_id}")
        else:
            st.warning("Please enter your name and issue.")

    st.subheader("Find a Ticket")
    search_id = st.text_input("Enter Ticket ID")

    if st.button("Check Ticket"):
        tickets = get_all_tickets()

        found = next(
            (t for t in tickets
             if t[0] == search_id.strip().upper()),
            None
        )

        if found:
            st.write("Ticket ID:", found[0])
            st.write("Customer:", found[1])
            st.write("Issue:", found[2])
            st.write("Status:", found[3])
            st.write("Created At:", found[4])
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

            full_issue = issue + "\nReason: " + reason

            save_escalation(
                escalation_id,
                customer,
                full_issue,
                "Waiting for Human Support"
            )

            st.success(f"Escalation created! ID: {escalation_id}")
            st.info("This is a demo escalation. No real support team has been notified.")
        else:
            st.warning("Please complete all fields.")

# ADMIN PANEL

elif page == "Admin Panel":
    st.title("Nexora Admin Dashboard")

    # Fetch permanent records from Neon
    tickets = get_all_tickets()
    escalations = get_all_escalations()

    st.subheader("Support Overview")

    c1, c2 = st.columns(2)
    c1.metric("Total Tickets", len(tickets))
    c2.metric("Total Escalations", len(escalations))

    st.subheader("Support Tickets")

    if tickets:
        ticket_data = [
            {
                "Ticket ID": t[0],
                "Customer": t[1],
                "Issue": t[2],
                "Status": t[3],
                "Created At": t[4]
            }
            for t in tickets
        ]

        st.dataframe(ticket_data, use_container_width=True)
    else:
        st.info("No support tickets yet.")

    st.subheader("Human Escalations")

    if escalations:
        escalation_data = [
            {
                "Escalation ID": e[0],
                "Customer": e[1],
                "Issue": e[2],
                "Status": e[3],
                "Created At": e[4]
            }
            for e in escalations
        ]

        st.dataframe(escalation_data, use_container_width=True)
    else:
        st.info("No escalations yet.")

