# Nexora
Intelligent Customer Support &amp; Automation Platform
Nexora AI – Intelligent Customer Support Assistant

Overview

Nexora AI is an intelligent customer support platform built using Generative AI, Retrieval-Augmented Generation (RAG), and database integration.

It helps customers get instant answers to common questions, track orders, create support tickets, and escalate complex issues for human review.

Key Features

- AI Support: Answers customer questions using a knowledge base and RAG.
- Order Tracking: Checks order status using order IDs.
- Support Tickets: Creates and stores customer support tickets.
- Human Support Escalation: Allows customers to forward complex issues for human review.
- Admin Dashboard: Displays support tickets and escalations.
- Persistent Database: Stores support records in Neon PostgreSQL.

Technologies Used

- Python
- Streamlit
- Groq API
- Large Language Models (LLM)
- Retrieval-Augmented Generation (RAG)
- Sentence Transformers
- FAISS Vector Database
- Neon PostgreSQL
- GitHub

Project Architecture

1. Customer enters a question or support request.
2. The AI assistant retrieves relevant information from the knowledge base.
3. Groq LLM generates a response based on the available information.
4. Custom application functions handle order tracking, ticket creation, and human escalation.
5. Support records are stored in Neon PostgreSQL.
6. The Admin Dashboard retrieves and displays stored records.

Installation

Clone the repository:

git clone https://github.com/AyeshaRashid345/Nexora.git

Install dependencies:

pip install -r requirements.txt

Configure the following secrets in Streamlit:

- "GROQ_API_KEY"
- "NEON_DATABASE_URL"

Run the application:

streamlit run app.py

Live Demo

https://nexora.streamlit.app/

GitHub Repository

https://github.com/AyeshaRashid345/Nexora

Project Type

Generative AI Midterm Project

Built with Python, Generative AI, RAG, and Streamlit.

Hallucination Prevention

Nexora AI includes safeguards to reduce AI-generated misinformation.

- Uses verified knowledge-base information for customer support responses.
- Avoids inventing order IDs, email addresses, or unsupported policies.
- Does not promise refunds or replacements without verified policy information.
- Guides customers to human support when information is unavailable.

Example: When asked about a damaged product, the assistant requests the order ID and product photographs instead of making unsupported refund or replacement promises.