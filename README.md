# Agentic RAG System for NIST AI Risk Management Framework (AI RMF)

An agentic, multi-turn Retrieval-Augmented Generation (RAG) system built with **LangGraph**, designed to answer questions and conversational follow-ups grounded in official NIST AI RMF publications.

---

## Table of Contents
- [Overview](#overview)
- [Knowledge Base](#knowledge-base)
- [Architecture & Graph Design](#architecture--graph-design)
- [Tech Stack & Design Decisions](#tech-stack--design-decisions)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Configuration](#environment-configuration)
  - [Document Ingestion](#document-ingestion)
  - [Running the Application](#running-the-application)
- [Conversational Example](#conversational-example)
- [Failure Handling & Guardrails](#failure-handling--guardrails)
- [Known Limitations](#known-limitations)
- [License](#license)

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