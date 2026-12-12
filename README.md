💠 Nexora — Intelligent Customer Support Assistant

Intelligent Support. Effortless Experience.

Nexora is an AI-powered customer support assistant that combines Retrieval-Augmented Generation (RAG), AI tool calling, and a persistent database to help customers get support, track orders, create support tickets, and submit refund requests.

It is developed as a Generative AI project to demonstrate how an AI assistant can answer customer questions and perform practical support operations using custom tools.

🚀 Live Demo

- Live Application: https://nexora.streamlit.app/
- GitHub Repository: https://github.com/AyeshaRashid345/Nexora

«Note: The live application requires its configured services and API credentials to be available.»

📌 Table of Contents

- Overview
- Problem Statement
- Project Objectives
- Key Features
- Technology Stack
- System Architecture
- RAG Implementation
- AI Agent and Tool Calling
- Hallucination Prevention
- Database Design
- Installation and Setup
- Environment Variables
- How to Use
- Demo Test Cases
- Limitations
- Future Improvements
- Security
- Project Structure
- Author
- License

📖 Overview

Traditional customer support systems often require customers to wait for human agents to answer common questions or resolve basic issues.

Nexora demonstrates an AI-based alternative that can:

- Answer frequently asked questions using a knowledge base.
- Retrieve relevant information through semantic search.
- Check order details using a custom tool.
- Create and store customer support tickets.
- Submit refund requests for review.
- Escalate difficult issues to human support.
- Display support activity through an admin dashboard.

The application uses an AI agent that can select and call available tools when a customer request requires an action.

🎯 Problem Statement

Customer support teams handle repetitive questions, order inquiries, refund requests, and complaint management.

Nexora addresses this problem by demonstrating an intelligent support workflow that combines knowledge retrieval with automated actions.

The main goal is to reduce repetitive manual work while keeping important actions and customer requests organized.

🎯 Project Objectives

1. Build an AI-powered customer support assistant.
2. Implement RAG for knowledge-based question answering.
3. Integrate custom tools for customer support operations.
4. Store support records in a persistent database.
5. Reduce unsupported AI responses through validation and controlled responses.
6. Provide a simple interface for customers and administrators.

✨ Key Features

1. AI Support with RAG

- Answers customer questions using a support knowledge base.
- Uses semantic search to retrieve relevant information.
- Generates natural-language responses using a Groq-hosted language model.
- Supports questions about shipping, returns, refunds, payments, cancellations, and damaged products.

2. Order Tracking

- Checks orders using their order ID.
- Retrieves customer name, product, order status, delivery date, and payment information.
- Uses a custom order-checking tool.

3. Support Ticket Management

- Allows customers to submit support tickets.
- Generates unique ticket IDs.
- Saves ticket records in Neon PostgreSQL.
- Allows customers to search for existing tickets.

4. Refund Request Management

- Accepts refund requests for eligible demo orders.
- Checks order information and return conditions.
- Requires confirmation that the product is unused and in its original packaging.
- Generates a unique refund reference.
- Stores requests with a Pending status.

Important: Submitting a refund request does not mean that the refund has been approved or processed. Nexora demonstrates request submission and review tracking; it does not issue actual payments.

5. Human Support Escalation

- Allows difficult customer issues to be escalated.
- Generates a unique escalation ID.
- Stores escalation records in the database.
- Displays escalation information in the Admin Panel.

This is a simulated escalation workflow. It does not send notifications to a real support team.

6. Admin Dashboard

- Displays total support tickets.
- Displays total human escalations.
- Displays refund request counts.
- Shows stored support records for administrative monitoring.

🛠️ Technology Stack

Technology| Purpose
Python| Main programming language
Streamlit| Web application interface
Groq API| AI language model and tool calling
GPT-OSS-20B| Language model
Sentence Transformers| Text embeddings
all-MiniLM-L6-v2| Embedding model
FAISS| Vector similarity search
RAG| Knowledge-based question answering
Neon PostgreSQL| Persistent database
GitHub| Version control and source code
Streamlit Community Cloud| Application deployment

🧠 System Architecture

Nexora follows a retrieval-and-action workflow.

1. The customer submits a question or request.
2. The AI assistant receives the request.
3. For knowledge-based questions, relevant information is retrieved from the knowledge base using embeddings and FAISS.
4. The language model generates a response using the retrieved context.
5. For action-based requests, the AI agent can select an available custom tool.
6. The tool performs the requested operation and returns its result.
7. Important support records are saved in Neon PostgreSQL.
8. The Admin Panel displays stored records.

High-Level Architecture

             CUSTOMER
                 |
                 v
          STREAMLIT UI
                 |
                 v
          AI SUPPORT AGENT
                 |
          +------+------+
          |             |
          v             v
      RAG SYSTEM     TOOL CALLING
          |             |
          v             +------------------+
     KNOWLEDGE BASE     |        |         |
          |             v        v         v
          v          ORDER    SUPPORT    REFUND
        FAISS        CHECK    TICKETS    REQUESTS
          |             |        |         |
          v             +--------+---------+
      RETRIEVED                  |
       CONTEXT                   v
          |                 NEON DATABASE
          v                      |
       GROQ LLM                  v
          |                 ADMIN PANEL
          v
       RESPONSE

🔍 RAG Implementation

Nexora uses Retrieval-Augmented Generation to provide answers based on its customer support knowledge base.

RAG Workflow

1. Support documents are prepared as knowledge-base text.
2. Text is converted into vector embeddings using Sentence Transformers.
3. FAISS stores and searches the vectors.
4. A customer question is converted into an embedding.
5. FAISS retrieves relevant information.
6. Retrieved context is provided to the language model.
7. The model generates an answer based on the available context.

Why RAG?

RAG helps the assistant use project-specific information instead of relying only on the language model's general training knowledge.

It can improve relevance and reduce unsupported answers, but it does not guarantee that every answer will be correct.

🤖 AI Agent and Tool Calling

Nexora demonstrates AI function calling through custom support tools.

The model can decide when an available tool is relevant to a customer's request.

Available Tools

Tool| Function
"check_order_status"| Retrieves order information
"create_support_ticket"| Creates a support ticket
"create_refund_request"| Submits a refund request

The tool functions validate relevant input, perform their operation, and return results to the AI assistant.

Human escalation is available through the Human Support interface.

🛡️ Hallucination Prevention

AI hallucination occurs when a language model generates information that sounds convincing but is unsupported, incorrect, or invented.

Nexora includes several safeguards to reduce this risk.

1. Knowledge-Based Responses

The RAG system retrieves relevant information from the support knowledge base before generating answers.

2. Restricted Policy Claims

The assistant is instructed not to invent refund approvals, replacement promises, or policy details that are not supported by the available information.

3. Damaged Product Response Safeguard

A specific safeguard was added for damaged-product questions.

The assistant asks customers to provide their order ID and clear photographs and avoids promising an automatic refund or replacement when the verified policy does not establish that outcome.

4. Tool-Based Order Verification

Order information is retrieved through the order-checking tool instead of relying on the model to invent order details.

5. Refund Validation

Refund requests are checked against the demo order records and configured return conditions before submission.

6. Pending Status

Refund requests are stored as Pending for review. The assistant does not claim that a submitted request has been approved.

Hallucination Testing

A damaged-product question was tested:

Test input:

I received a damaged product. What should I do?

Expected safe response:

I'm sorry your product arrived damaged.
Please provide your order ID and clear photographs
of the damaged product to customer support.

Our verified policy does not specify whether a
replacement or refund will be approved.
Please contact support for further review.

Result: The tested response avoided inventing an email address, an order ID, or a guaranteed refund or replacement.

«Hallucination prevention is not absolute. Language models can still produce incorrect or unsupported information. The safeguards described here reduce specific risks but do not guarantee zero hallucinations.»

🗄️ Database Design

Nexora uses Neon PostgreSQL to store support records persistently.

Database Tables

Table| Purpose
"support_tickets"| Stores customer support tickets
"support_escalations"| Stores human support escalations
"refund_requests"| Stores submitted refund requests

Persistent Storage

The database allows support records to remain available after application sessions end.

The Admin Panel retrieves stored records for monitoring.

⚙️ Installation and Setup

Prerequisites

- Python 3.10 or a compatible Python version.
- Git.
- A Groq API key.
- A Neon PostgreSQL database.
- Internet connection for the external services and model downloads.

1. Clone the Repository

git clone https://github.com/AyeshaRashid345/Nexora.git

2. Open the Project Folder

cd Nexora

3. Install Dependencies

pip install -r requirements.txt

4. Configure API Credentials

Create the required Streamlit secrets configuration.

For local development, create:

".streamlit/secrets.toml"

Add:

GROQ_API_KEY = "your_groq_api_key"
NEON_DATABASE_URL = "your_neon_database_connection_string"

Replace the example values with your own credentials.

Never upload real API keys or database passwords to GitHub.

5. Run the Application

streamlit run app.py

The application will start in your local browser.

🔐 Environment Variables and Secrets

Nexora requires the following secrets:

Secret| Description
"GROQ_API_KEY"| Authenticates requests to the Groq API
"NEON_DATABASE_URL"| Connects the application to Neon PostgreSQL

For Streamlit Community Cloud:

1. Open your deployed application settings.
2. Navigate to Secrets.
3. Add both required secrets.
4. Save the configuration and restart the application if necessary.

Do not share your secret values publicly.

💻 How to Use Nexora

Dashboard

Open the Dashboard to view the application's main interface.

AI Support

Ask questions about shipping, refunds, returns, payments, and other support topics.

Example:

What is your refund policy?

Order Tracking

Enter an order ID to retrieve its details.

Example:

NX1003

Support Tickets

Enter the customer name and issue description to create a support ticket.

Refund Requests

Provide the order ID, customer name, reason, and required confirmation to submit a refund request.

Human Support

Submit an issue for simulated human support escalation.

Admin Panel

Review stored support tickets, escalations, and refund requests.

🧪 Demo Test Cases

The following workflows were manually tested in the deployed application.

Test| Input / Action| Expected Result| Result
RAG question| Ask about refund policy| Knowledge-based response| Passed
Order tracking| "NX1003"| Correct order details| Passed
Refund request| Submit eligible demo order| Pending refund reference| Passed
Support tickets| Create support tickets| Ticket records stored| Passed
Human escalation| Submit an escalation| Escalation record stored| Passed
Admin dashboard| Open Admin Panel| Displays stored records| Passed
Damaged product| Ask about damaged product| Safe policy response in tested case| Passed

These are manual demonstration tests, not a complete automated test suite.

⚠️ Limitations

Nexora is an educational MVP and demonstration project.

- Order information uses predefined demo records.
- Refund requests are not connected to a real payment gateway.
- Refund approval and payment processing are not automated.
- Human escalation does not notify a real support team.
- The knowledge base may not cover every customer question.
- AI-generated responses can still contain errors.
- External API availability and rate limits may affect responses.
- Database functionality requires valid Neon credentials.
- The application has not been presented as a production-ready customer support system.

🔮 Future Improvements

Possible improvements include:

- Integration with real e-commerce order APIs.
- Automated customer email notifications.
- A real human support dashboard.
- Refund approval workflows.
- Secure customer authentication.
- Role-based admin access.
- Automated evaluation of RAG answer quality.
- Retrieval relevance scoring and improved document chunking.
- Conversation history and customer profiles.
- More extensive hallucination and reliability testing.

🔒 Security

- API credentials should be stored in Streamlit Secrets or environment variables.
- Secret files should never be committed to GitHub.
- Database access should use protected credentials.
- Customer information should be handled securely.
- Production deployment would require additional authentication, authorization, input validation, and privacy controls.

📁 Project Structure

Nexora/
│
├── app.py
│   └── Main Streamlit application
│
├── requirements.txt
│   └── Python dependencies
│
├── README.md
│   └── Project documentation
│
└── .streamlit/
    └── secrets.toml
        └── Local secrets configuration

The ".streamlit/secrets.toml" file is for local configuration and should not be uploaded with real credentials.

🚀 Live Demo

Live Application: "Nexora – Intelligent Customer Support Assistant" (https://nexora-support.streamlit.app/)

GitHub Repository: "AyeshaRashid345/Nexora" (https://github.com/AyeshaRashid345/Nexora)

📜 License

No open-source license has currently been specified for this repository. All rights are reserved by the author unless a license is added.

---

Nexora — Intelligent Support. Effortless Experience.

A Generative AI project demonstrating RAG, AI tool calling, customer support automation, and persistent database integration.