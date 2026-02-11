# Vanguardian: Compliance & Investment Communication AI

## Overview
**Vanguardian** is an enterprise-grade AI system designed to assist compliance teams in reviewing investment marketing materials. It leverages advanced Large Language Models (LLMs) with strict guardrails to identify risks like promissory language, missing disclaimers, and exaggerated claims.

This project showcases key capabilities required for modern AI Engineering roles:
- **Prompt Engineering**: Sophisticated prompt chains to detect nuanced compliance breaches.
- **Guardrails**: Implementation of NVIDIA NeMo Guardrails to ensure output safety and policy adherence.
- **Experimentation**: A framework for A/B testing prompt strategies and measuring their efficacy against a golden dataset.
- **Microservices Architecture**: A scalable FastAPI backend designed for containerized deployment.
- **Infrastructure as Code (IaC)**: Terraform configurations for deploying to AWS ECS.

## Tech Stack
- **Language**: Python 3.10+
- **API Framework**: FastAPI
- **LLM Orchestration**: LangChain
- **Guardrails**: NVIDIA NeMo Guardrails
- **Evaluation**: Custom evaluation script inspired by DeepEval
- **Infrastructure**: Terraform (AWS)

## Project Structure
```
.
├── app
│   ├── api
│   │   └── endpoints
│   │       └── audit.py      # Compliance auditing endpoint
│   ├── core
│   │   └── llm.py            # LLM interaction logic
│   └── main.py               # FastAPI entry point
├── config
│   └── rails
│       ├── config.yml        # NeMo Guardrails flow configuration
│       └── prompts.yml       # Guardrail-specific prompts
├── experiments
│   ├── datasets              # Golden datasets for evaluation
│   └── evaluate_prompts.py   # Script to run A/B tests on prompts
├── infra
│   └── main.tf               # Terraform IaC for AWS ECS + Redis
└── requirements.txt
```

## Getting Started

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the API**:
    ```bash
    uvicorn app.main:app --reload
    ```

3.  **Run Experiments**:
    ```bash
    python experiments/evaluate_prompts.py
    ```
