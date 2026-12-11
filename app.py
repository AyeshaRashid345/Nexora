
import streamlit as st

st.set_page_config(
    page_title="Nexora | Intelligent Support",
    page_icon="💠",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0B1120;
    color: #FFFFFF;
}
section[data-testid="stSidebar"] {
    background: #111B2E;
}
h1, h2, h3 {
    color: #8BAAFF;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("💠 NEXORA")
st.sidebar.caption("Intelligent Support. Effortless Experience.")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "AI Support", "Order Tracking",
     "Support Tickets", "Admin Panel"]
)

if page == "Dashboard":
    st.title("Welcome to Nexora")
    st.subheader("Intelligent Customer Support Platform")
    st.write("Your support experience, reimagined.")

    col1, col2, col3 = st.columns(3)

    col1.metric("AI Support", "Active")
    col2.metric("Order Tracking", "Available")
    col3.metric("Human Support", "Ready")

elif page == "AI Support":
    st.title("AI Customer Support")
    st.write("Your intelligent support assistant.")

elif page == "Order Tracking":
    st.title("Track Your Order")
    order_id = st.text_input("Enter Order ID")

elif page == "Support Tickets":
    st.title("Customer Support Tickets")
    st.write("Create and manage customer complaints.")

elif page == "Admin Panel":
    st.title("Nexora Admin Dashboard")
    st.write("Manage support operations and escalations.")
