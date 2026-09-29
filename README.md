# Agentic RAG System for NIST AI Risk Management Framework (AI RMF)

An agentic, multi-turn Retrieval-Augmented Generation (RAG) system built with **LangGraph**, designed to answer questions and conversational follow-ups grounded in official NIST AI RMF publications.

---



## Overview

This repository implements an Agentic RAG pipeline using **LangGraph** to query:
1. **NIST AI RMF 1.0** (`NIST.AI.100-1.pdf`)
2. **NIST AI RMF: Generative AI Profile** (`NIST.AI.600-1.pdf`)

Unlike naive sequential RAG pipelines, this system leverages an agentic state graph that:
- **Rewrites queries** within conversational context for accurate multi-turn follow-ups.
- **Evaluates retrieved document relevance** using a grader node.
- **Dynamically falls back to query rewriting** when retrieved context is insufficient or off-topic.
- **Enforces strict source attribution** (document title, section, page number) directly in the generated answer.

---

## Knowledge Base

| Document | Source Link | Local Destination |
| :--- | :--- | :--- |
| **NIST AI Risk Management Framework (AI RMF 1.0)** | [nist.ai.100-1.pdf](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf) | `data/nist.ai.100-1.pdf` |
| **NIST AI RMF: Generative AI Profile (NIST AI 600-1)** | [NIST AI 600-1 Publication](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.30.pdf) | `data/nist.ai.600-1.pdf` |

---

## Architecture & Graph Design

The workflow uses a cyclic state graph managed by **LangGraph** with integrated conversation memory (`MemorySaver`).