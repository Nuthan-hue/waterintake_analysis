# 🛡️ AI Guardrails in H2O Flow

This document explains the Guardrails implemented in the `agent.py` file to ensure the AI behaves safely, securely, and accurately.

## What is a Guardrail?
In AI engineering, a "Guardrail" is a safety mechanism placed around an LLM to control its inputs and outputs. It prevents the AI from hallucinating, acting maliciously, breaking formatting rules, or leaking sensitive data.

We have implemented **3 Types of Guardrails** natively in Python and LangGraph:

### 1. Data Privacy & PII Guardrails (Input)
**Goal:** Prevent Personally Identifiable Information (PII) like Emails and Names from ever reaching the LLM.
**How it works:** Even if our database collects a user's email and name, our Python code acts as a physical barrier. The `mask_pii()` function ensures that sensitive text is redacted or stripped *before* the prompt is sent to the Groq API. Yes, this is a very common and critical type of Guardrail in the industry!

### 2. Physical Validation Guardrails (Input)
**Goal:** Prevent the AI from trying to calculate medically impossible or dangerous numbers.
**How it works:** We use Python `if` statements to check the math. If a user says they drank 20 liters of water or weigh -50kg, the guardrail stops the request immediately and returns a hardcoded safety warning, saving API costs and preventing dangerous AI medical advice.

### 3. Behavioral Guardrails (System Prompt)
**Goal:** Keep the AI strictly on-topic and limit its formatting.
**How it works:** We inject a `state_modifier` (System Prompt) into the LangGraph agent. This strictly forbids the AI from answering non-water questions (like politics or coding), forces it to keep answers under 30 words, and prevents it from advising dangerous water consumption rates.
