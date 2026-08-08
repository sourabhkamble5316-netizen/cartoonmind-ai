# CartoonMind AI — Portfolio & Resume Showcase

This document provides structured text snippets, bullet points, and descriptions for showcasing CartoonMind AI on resumes, LinkedIn, GitHub, or in portfolios.

---

## 🎯 One-Line Description
An AI-powered cartoon discovery and video intelligence platform that processes YouTube cartoon videos, extracts/indexes transcripts, generates structural AI summaries, and provides hybrid RAG-based conversational dialogue with timestamp citations.

---

## 📄 Resume Bullet Points

*   **Designed and built** an end-to-end video intelligence platform using Next.js, FastAPI, PostgreSQL, Redis, and ChromaDB, containerized with Docker Compose for seamless reproducible deployment.
*   **Engineered a hybrid RAG pipeline** combining dense vector similarity search (ChromaDB + `text-embedding-004`) and sparse keyword matching (PostgreSQL BM25) fused via Reciprocal Rank Fusion (RRF), achieving semantic search latencies under **0.02 seconds**.
*   **Implemented a Parent-Child context retrieval strategy** that embeds micro timeline transcript chunks for precise vector matching and retrieves wider surrounding dialogue chronologically from SQL databases, reducing LLM context pollution.
*   **Integrated Google Gemini 2.0 Flash** to generate structured video summaries, topic categorizations, keywords, and interactive scene timelines, cached directly inside the relational database layer for instant retrieval.
*   **Developed a natural-language search parser** that parses filtering metadata (limits, view-count thresholds, sorting rules, and cartoon franchises) directly from free-form queries, displaying parsed options in the UI.
*   **Established a comprehensive test suite** with 15/15 pytest unit tests, type-checked Next.js code, and a live integration script verifying **86/86 backend/frontend API assertions** successfully.

---

## 🌐 LinkedIn / GitHub Description

### Project Title: CartoonMind AI — AI-Powered Cartoon Discovery & Video Intelligence

CartoonMind AI is a full-stack, portfolio-ready platform designed to make YouTube cartoon video libraries searchable, analytical, and conversational. Rather than scrubbing through hours of videos, users can discover cartoons using natural-language queries, index transcripts automatically, and chat with an AI grounded in the video's actual dialogue.

#### Key Tech Stack:
*   **Backend**: Python, FastAPI, SQLAlchemy, LangGraph, yt-dlp
*   **Frontend**: Next.js 14, React, TypeScript, TailwindCSS
*   **Storage**: PostgreSQL, Redis, ChromaDB
*   **AI Integration**: Google Gemini 2.0 Flash (`gemini-2.0-flash`), Google Embeddings (`text-embedding-004`)
*   **DevOps**: Docker, Docker Compose

---

## 🧠 Technical Architecture Summary (Interview Pitch)

> *"CartoonMind AI is built around a hybrid RAG architecture. Ingestion is triggered asynchronously, extracting YouTube captions, cleaning them, and applying a parent-child chunking strategy. Small timeline segments are embedded using Google text-embedding-004 and stored in ChromaDB, while the broader transcript is indexed chronologically in PostgreSQL. At query time, we perform a hybrid retrieval (semantic vector search + BM25 keyword matching) fused via Reciprocal Rank Fusion. We then retrieve the neighboring child context from the relational store to form a larger parent grounding prompt. Finally, Gemini 2.0 Flash generates answers containing structured citations. These citations contain start-time offsets that allow users to jump directly to specific seconds in the YouTube cartoon video player."*
