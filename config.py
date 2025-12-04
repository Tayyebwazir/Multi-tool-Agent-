"""
Configuration file for the AI Agent System
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# RAG Configuration
GLOBALMART_DATA = [
    {
        "id": "1",
        "content": "GlobalMart offers free shipping on orders over $50. Standard shipping takes 5-7 business days.",
        "category": "shipping"
    },
    {
        "id": "2",
        "content": "GlobalMart's return policy allows returns within 30 days of purchase for a full refund.",
        "category": "returns"
    },
    {
        "id": "3",
        "content": "GlobalMart customer service is available 24/7 via phone at 1-800-GLOBAL or email at support@globalmart.com.",
        "category": "customer_service"
    },
    {
        "id": "4",
        "content": "GlobalMart Premium membership costs $99/year and includes free 2-day shipping, exclusive deals, and early access to sales.",
        "category": "membership"
    },
    {
        "id": "5",
        "content": "GlobalMart accepts Visa, Mastercard, American Express, PayPal, and Apple Pay as payment methods.",
        "category": "payment"
    },
    {
        "id": "6",
        "content": "GlobalMart stores are open Monday-Saturday 9 AM to 9 PM and Sunday 10 AM to 6 PM.",
        "category": "store_hours"
    },
    {
        "id": "7",
        "content": "GlobalMart price match guarantee ensures you get the best price. We'll match any competitor's price on identical items.",
        "category": "pricing"
    },
    {
        "id": "8",
        "content": "GlobalMart electronics come with a 1-year warranty covering manufacturing defects and malfunctions.",
        "category": "warranty"
    }
]

# Model Configuration
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
LLM_MODEL = "gemini-1.5-flash"
TEMPERATURE = 0.7
MAX_TOKENS = 1000

# Vector Store Configuration
VECTOR_STORE_PATH = "./vector_store"
TOP_K_RESULTS = 3
