# 🚀 GlobalMart Intelligent AI Agent
RAG + Calculator + Wikipedia | Multi-Tool Reasoning Agent

This project implements a modern AI Agent capable of answering complex, multi-part customer queries using three powerful tools:

GlobalMart RAG System (Internal Knowledge)

Calculator (Math & Numeric Reasoning)

Wikipedia Search (External General Knowledge)

The agent intelligently analyzes the user’s question, identifies which tool(s) are required, executes them, and synthesizes all outputs into a single, final response—similar to how advanced assistants like ChatGPT, Gemini, and Copilot work internally.

# 🧠 Project Overview

Real-world customer queries often require multiple sources of knowledge:

Internal company data

Public information

Numerical calculations

A single model cannot answer everything reliably.
This project solves that by creating a tool-enabled intelligent agent that routes queries to the correct tool using LLM reasoning.

# 🔧 Tools Integrated
# 🔹 1. GlobalMart RAG System

Retrieves answers from internal documents (PDFs, policies, manuals).
Used when questions are related to:

Return policy

Warranty

Delivery process

Company rules

Customer service guidelines

# 🔹 2. Calculator

Handles all arithmetic needed during queries:

Percentages

Totals

Price discounts

Revenue differences

Any calculation requested by the user

# 🔹 3. Wikipedia Search

Fetches external world knowledge:

Company founders

Historical facts

Definitions

Public figures

Global concepts

# 🧠 Agent Architecture

The project uses an LLM as a planner/brain to:

Understand the user query

Break it into parts

Decide which tool is needed

Generate the correct tool input

Execute the tool

Combine all results

Produce a final, natural-language answer...
