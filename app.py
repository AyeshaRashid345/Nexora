
import streamlit as st
import uuid
import json
from datetime import datetime, date
from groq import Groq
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import psycopg2

# ---------------- PAGE CONFIG ----------------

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


# ---------------- DATABASE ----------------

def get_db_connection():
    return psycopg2.connect(
        st.secrets["NEON_DATABASE_URL"]
    )


def create_database_tables():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS support_tickets (
            id SERIAL PRIMARY KEY,
            ticket_id VARCHAR(50) UNIQUE NOT NULL,
            customer_name VARCHAR(100),
            issue TEXT,
            status VARCHAR(30) DEFAULT 'Open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS support_escalations (
            id SERIAL PRIMARY KEY,
            escalation_id VARCHAR(50) UNIQUE NOT NULL,
            customer_name VARCHAR(100),
            issue TEXT,
            status VARCHAR(30) DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS refund_requests (
            id SERIAL PRIMARY KEY,
            refund_id VARCHAR(50) UNIQUE NOT NULL,
            order_id VARCHAR(50) NOT NULL,
            customer_name VARCHAR(100) NOT NULL,
            reason TEXT NOT NULL,
            status VARCHAR(30) DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    cur.close()
    conn.close()


def save_ticket(ticket_id, customer, issue, status="Open"):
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


def save_escalation(escalation_id, customer, issue,
                    status="Pending"):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO support_escalations
        (escalation_id, customer_name, issue, status)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (escalation_id) DO NOTHING
    """, (escalation_id, customer, issue, status))

    conn.commit()
    cur.close()
    conn.close()


def save_refund_request(refund_id, order_id, customer, reason):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO refund_requests
        (refund_id, order_id, customer_name, reason, status)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (refund_id) DO NOTHING
    """, (
        refund_id, order_id, customer, reason, "Pending"
    ))

    conn.commit()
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


def get_all_refunds():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT refund_id, order_id, customer_name,
               reason, status, created_at
        FROM refund_requests
        ORDER BY created_at DESC
    """)

    records = cur.fetchall()
    cur.close()
    conn.close()
    return records


# Create tables when app starts
try:
    create_database_tables()
except Exception as e:
    st.error("Database connection failed. Please check your Neon database settings.")
    st.stop()


# ---------------- API CONNECTION ----------------

api_key = st.secrets.get("GROQ_API_KEY", "")

if not api_key:
    st.error("GROQ_API_KEY is missing. Add it in Streamlit Secrets.")
    st.stop()

client = Groq(api_key=api_key)


# ---------------- KNOWLEDGE BASE ----------------

knowledge_base = [
    {
        "category": "Shipping",
        "text": "Standard delivery takes 3 to 5 business days. Express delivery takes 1 to 2 business days. Customers receive tracking details after dispatch."
    },
    {
        "category": "Returns",
        "text": "Customers can return unused products within 7 days of delivery. Products must be in their original packaging."
    },
    {
        "category": "Refunds",
        "text": "Eligible refunds are processed within 5 to 7 business days after approval. Refund requests require a valid order ID."
    },
    {
        "category": "Payments",
        "text": "Customers can pay using available online payment methods or cash on delivery where supported."
    },
    {
        "category": "Damaged Products",
        "text": "Customers who receive damaged products should contact support with their order ID and photographs of the damaged item."
    },
    {
        "category": "Cancellation",
        "text": "Orders can be cancelled before dispatch. Once an order has been dispatched, cancellation may not be possible."
    }
]


@st.cache_resource
def load_search_engine():
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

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

    scores, indices = db.search(
        vector.astype("float32"), 3
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx >= 0 and score >= 0.30:
            results.append({
                "category": knowledge_base[idx]["category"],
                "text": knowledge_base[idx]["text"],
                "score": float(score)
            })

    return results


# ---------------- DEMO ORDER DATABASE ----------------

orders = {
    "NX1001": {
        "customer": "Zain",
        "product": "Wireless Headphones",
        "status": "Shipped",
        "delivery": "14 December 2026",
        "delivery_date": "2026-12-14",
        "payment": "Paid"
    },
    "NX1002": {
        "customer": "Ayesha",
        "product": "Smart Watch",
        "status": "Processing",
        "delivery": "16 December 2026",
        "delivery_date": "2026-12-16",
        "payment": "Paid"
    },
    "NX1003": {
        "customer": "Uzair",
        "product": "Laptop Stand",
        "status": "Delivered",
        "delivery": "10 December 2026",
        "delivery_date": "2026-12-10",
        "payment": "Paid"
    }
}


# ---------------- CUSTOM AI TOOLS ----------------

def check_order_status(order_id):
    order = orders.get(order_id.strip().upper())

    if not order:
        return {
            "success": False,
            "message": "Order ID not found."
        }

    return {
        "success": True,
        "order_id": order_id.upper(),
        "customer": order["customer"],
        "product": order["product"],
        "status": order["status"],
        "expected_delivery": order["delivery"],
        "payment": order["payment"]
    }


def create_support_ticket(customer_name, issue):
    if not customer_name.strip() or not issue.strip():
        return {
            "success": False,
            "message": "Customer name and issue are required."
        }

    ticket_id = "NX-TKT-" + uuid.uuid4().hex[:6].upper()

    save_ticket(
        ticket_id,
        customer_name.strip(),
        issue.strip(),
        "Open"
    )

    return {
        "success": True,
        "ticket_id": ticket_id,
        "status": "Open",
        "message": "Support ticket created successfully."
    }


def create_refund_request(order_id, customer_name, reason,
                          confirms_unused):
    order_id = order_id.strip().upper()

    if order_id not in orders:
        return {
            "success": False,
            "message": "Order ID not found. No refund request was created."
        }

    order = orders[order_id]

    if order["status"] != "Delivered":
        return {
            "success": False,
            "message": "A refund request cannot be submitted under the demo return policy until the order is delivered."
        }

    delivered_date = datetime.strptime(
        order["delivery_date"], "%Y-%m-%d"
    ).date()

    days_since_delivery = (
        date.today() - delivered_date
    ).days

    if days_since_delivery < 0 or days_since_delivery > 7:
        return {
            "success": False,
            "message": "The demo return policy allows requests within 7 days of delivery. This order is outside that period."
        }

    if not confirms_unused:
        return {
            "success": False,
            "message": "Please confirm that the product is unused and in its original packaging before submitting a refund request."
        }

    if not customer_name.strip() or not reason.strip():
        return {
            "success": False,
            "message": "Customer name and refund reason are required."
        }

    refund_id = "NX-REF-" + uuid.uuid4().hex[:6].upper()

    save_refund_request(
        refund_id,
        order_id,
        customer_name.strip(),
        reason.strip()
    )

    return {
        "success": True,
        "refund_id": refund_id,
        "order_id": order_id,
        "status": "Pending",
        "message": "Refund request submitted. It is waiting for review and has not been approved."
    }


# ---------------- TOOL DEFINITIONS ----------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "check_order_status",
            "description": "Check the status of a customer's order using its order ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Customer order ID"
                    }
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_support_ticket",
            "description": "Create and save a customer support ticket.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {
                        "type": "string"
                    },
                    "issue": {
                        "type": "string"
                    }
                },
                "required": ["customer_name", "issue"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_refund_request",
            "description": "Submit a refund request for a valid delivered order. The customer must confirm the product is unused and in original packaging. This creates a pending request only; it never approves a refund.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string"
                    },
                    "customer_name": {
                        "type": "string"
                    },
                    "reason": {
                        "type": "string"
                    },
                    "confirms_unused": {
                        "type": "boolean",
                        "description": "True only when the customer explicitly confirms the product is unused and in original packaging."
                    }
                },
                "required": [
                    "order_id",
                    "customer_name",
                    "reason",
                    "confirms_unused"
                ]
            }
        }
    }
]


# ---------------- TOOL EXECUTION ----------------

def execute_tool(name, arguments):
    try:
        if name == "check_order_status":
            return check_order_status(**arguments)

        elif name == "create_support_ticket":
            return create_support_ticket(**arguments)

        elif name == "create_refund_request":
            return create_refund_request(**arguments)

        return {
            "success": False,
            "message": "Unknown tool."
        }

    except Exception:
        return {
            "success": False,
            "message": "The tool could not complete the request. Please try again or contact support."
        }


# ---------------- AI AGENT ----------------

def nexora_chat(query, conversation):
    results = search_knowledge(query)

    context = "\n".join(
        f"{item['category']}: {item['text']}"
        for item in results
    )

    if not context:
        context = "No matching verified knowledge was found."

    system_prompt = f"""
You are Nexora, an intelligent customer support assistant.

VERIFIED KNOWLEDGE:
{context}

AVAILABLE TOOLS:
You can check orders, create support tickets, and submit refund requests.

RULES:
- Use check_order_status when a customer asks about a specific order.
- Use create_support_ticket when the customer asks to create a support ticket.
- Use create_refund_request when a customer clearly asks to submit a refund request.
- Ask for missing information before calling a tool.
- Never invent order IDs or customer details.
- Never invent company policies or contact details.
- Never promise a refund or replacement.
- A refund request is NOT a refund approval.
- Only submit a refund request if the customer explicitly confirms the product is unused and in original packaging.
- Explain tool results accurately.
- Be friendly and concise.
- If verified information is unavailable, say so.
"""

    messages = [
        {"role": "system", "content": system_prompt}
    ]

    messages.extend(conversation[-8:])
    messages.append({"role": "user", "content": query})

    for attempt in range(4):
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0
        )

        assistant_message = response.choices[0].message
        tool_calls = assistant_message.tool_calls

        if not tool_calls:
            return assistant_message.content or "How else can I help you?"

        messages.append({
            "role": "assistant",
            "content": assistant_message.content,
            "tool_calls": [
                call.model_dump() for call in tool_calls
            ]
        })

        for call in tool_calls:
            function_name = call.function.name
            arguments = json.loads(call.function.arguments)

            result = execute_tool(
                function_name,
                arguments
            )

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "name": function_name,
                "content": json.dumps(result)
            })

    return "I could not complete that request. Please try again."


# ---------------- SESSION DATA ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------- NAVIGATION ----------------

st.sidebar.title("💠 NEXORA")
st.sidebar.caption("Intelligent Support. Effortless Experience.")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "AI Support",
        "Order Tracking",
        "Support Tickets",
        "Refund Requests",
        "Human Support",
        "Admin Panel"
    ]
)


# ---------------- DASHBOARD ----------------

if page == "Dashboard":
    st.title("Welcome to Nexora")
    st.subheader("Intelligent Customer Support Platform")
    st.write("Your support experience, reimagined.")

    c1, c2, c3 = st.columns(3)

    c1.metric("AI Support", "Active")
    c2.metric("Demo Orders", len(orders))
    c3.metric("Support System", "Ready")

    st.info(
        "Nexora combines AI-powered assistance, "
        "order tracking and customer support tools."
    )


# ---------------- AI SUPPORT ----------------

elif page == "AI Support":
    st.title("AI Customer Support")

    st.write(
        "Ask Nexora about shipping, orders, refunds and support."
    )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("How can I help you today?")

    if prompt:
        conversation = list(st.session_state.messages)

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Nexora is thinking..."):
                try:
                    answer = nexora_chat(
                        prompt,
                        conversation
                    )
                    st.write(answer)

                except Exception:
                    answer = (
                        "Sorry, I could not process your request. "
                        "Please try again."
                    )
                    st.error(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })


# ---------------- ORDER TRACKING ----------------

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


# ---------------- SUPPORT TICKETS ----------------

elif page == "Support Tickets":
    st.title("Create a Support Ticket")

    name = st.text_input("Customer Name")
    issue = st.text_area("Describe your issue")

    if st.button("Create Ticket"):
        if name.strip() and issue.strip():
            try:
                ticket_id = "NX-TKT-" + uuid.uuid4().hex[:6].upper()

                save_ticket(
                    ticket_id,
                    name,
                    issue,
                    "Open"
                )

                st.success(
                    f"Ticket created successfully! ID: {ticket_id}"
                )

            except Exception:
                st.error("Could not save ticket. Please try again.")

        else:
            st.warning("Please enter your name and issue.")

    st.subheader("Find a Ticket")

    search_id = st.text_input("Enter Ticket ID")

    
if st.button("Check Ticket"):
        try:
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

        except Exception:
            st.error("Could not retrieve tickets.")


# ---------------- REFUND REQUESTS ----------------

elif page == "Refund Requests":
    st.title("Submit a Refund Request")

    st.info(
        "Refund requests are submitted for review. "
        "Submitting a request does not guarantee approval."
    )

    customer = st.text_input("Customer Name")
    order_id = st.text_input("Order ID")
    reason = st.text_area("Reason for Refund")

    confirms_unused = st.checkbox(
        "I confirm the product is unused and in its original packaging."
    )

    if st.button("Submit Refund Request"):
        if customer.strip() and order_id.strip() and reason.strip():
            try:
                result = create_refund_request(
                    order_id,
                    customer,
                    reason,
                    confirms_unused
                )

                if result["success"]:
                    st.success(
                        f"Refund request submitted! Reference: {result['refund_id']}"
                    )
                    st.info("Status: Pending review.")
                else:
                    st.warning(result["message"])

            except Exception:
                st.error("Could not submit refund request. Please try again.")
        else:
            st.warning("Please complete all fields.")


# ---------------- HUMAN SUPPORT ----------------

elif page == "Human Support":
    st.title("Human Support Escalation")
    st.write("Forward a difficult issue for human review.")

    customer = st.text_input("Customer Name")
    issue = st.text_area("Customer Issue")
    reason = st.text_input("Reason for escalation")

    if st.button("Escalate to Human Support"):
        if customer.strip() and issue.strip() and reason.strip():
            try:
                escalation_id = (
                    "NX-ESC-" + uuid.uuid4().hex[:6].upper()
                )

                full_issue = issue + "\nReason: " + reason

                save_escalation(
                    escalation_id,
                    customer,
                    full_issue,
                    "Waiting for Human Support"
                )

                st.success(f"Escalation created! ID: {escalation_id}")
                st.info(
                    "This is a demo escalation. "
                    "No real support team has been notified."
                )

            except Exception:
                st.error("Could not create escalation.")
        else:
            st.warning("Please complete all fields.")


# ---------------- ADMIN PANEL ----------------

elif page == "Admin Panel":
    st.title("Nexora Admin Dashboard")

    try:
        tickets = get_all_tickets()
        escalations = get_all_escalations()
        refunds = get_all_refunds()

        st.subheader("Support Overview")

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Tickets", len(tickets))
        c2.metric("Total Escalations", len(escalations))
        c3.metric("Refund Requests", len(refunds))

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

        st.subheader("Refund Requests")

        if refunds:
            refund_data = [
                {
                    "Refund ID": r[0],
                    "Order ID": r[1],
                    "Customer": r[2],
                    "Reason": r[3],
                    "Status": r[4],
                    "Created At": r[5]
                }
                for r in refunds
            ]
            st.dataframe(refund_data, use_container_width=True)
        else:
            st.info("No refund requests yet.")

    except Exception:
        st.error("Could not load Admin Dashboard data.")
