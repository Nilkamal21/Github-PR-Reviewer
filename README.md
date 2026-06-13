# 🤖 GitHub AI Pull Request Reviewer

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Groq Cloud LLM](https://img.shields.io/badge/LLM-Groq%20Cloud-orange?logo=groq&logoColor=white)](https://groq.com/)
[![Streamlit UI](https://img.shields.io/badge/Dashboard-Streamlit-red?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![MCP Protocol](https://img.shields.io/badge/Protocol-Model%20Context%20Protocol-brightgreen)](https://modelcontextprotocol.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An intelligent, autonomous AI Pull Request Reviewer that automatically audits, inspects, and reviews active GitHub Pull Requests using **Groq Cloud (Llama 3.3 70B & Llama 3.1 8B)** models, local static regex security analyzers, and a **Model Context Protocol (MCP)** server. The reviewer runs in both a command-line interface (CLI) mode and an interactive Streamlit web dashboard.

---

## 🗺️ System Architecture & Review Pipeline

The reviewer follows a hybrid local-to-cloud evaluation workflow. It retrieves code changes directly from GitHub, executes immediate local static security validations, feeds the resulting unified data stream to Groq's high-speed logical evaluation models, and posts the report upstream as a consolidated GitHub comment.

```mermaid
graph TD
    A[User / Streamlit Dashboard / CLI Orchestrator] -->|Target Repo Path| B(github_client.py)
    B -->|Fetch Open PR Metadata| C{Active PRs?}
    C -->|No| D[Display Info & Halt]
    C -->|Yes| E[Retrieve Unified Git Diff file.patch]
    E --> F[mcp_server.py - run_local_security_scan]
    F -->|Detect Unsafe SQL, Hardcoded Credentials, eval/exec| G[Generate Local Security Alerts]
    E --> H[Groq Cloud LLM Inference Engine]
    G --> I[Consolidator]
    H -->|Llama 3.3 70B: Deep Logical Review| I
    H -->|Llama 3.1 8B: PR Semantic Classification| I
    I -->|Unified Markdown Report Payload| J(github_client.py - post_comment)
    J -->|Push Review Comment Upstream| K[GitHub PR Conversation Timeline]
```

---

## ⚡ Core Features

*   **Dual Mode Executions:** Review PRs from a command-line rig ([agent.py](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/agent.py)) or an interactive visual page ([app.py](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/app.py)).
*   **Static Security Gateways:** Catches hardcoded API keys, password strings, dynamic execution injection vulnerabilities (`eval()` / `exec()`), and raw SQL injections immediately without cloud latency.
*   **Deep Semantic Analysis:** Uses `llama-3.3-70b-versatile` to audit architectural issues, logic bugs, code smells, performance gaps, and styling problems.
*   **Autonomous Categorization:** Employs `llama-3.1-8b-instant` to classify pull requests into standard types (`bug-fix`, `feature`, `refactor`) based on semantic title cues.
*   **Integrated MCP Interface:** Exposes the review framework as standard tools via FastMCP, allowing AI agents to query metadata and execute security passes.
*   **Automatic Web Syncing:** Comments directly back to the GitHub PR timeline from either interface.

---

## 📂 Project Structure & Module Directory

This project consists of 4 main files cooperating to handle API queries, security checks, LLM reasoning, and user delivery.

*   📁 **[.gitignore](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/.gitignore)**: Standard ignores file. Filters local secrets (`.env`), Python compiled bytes (`__pycache__`), and environment folders (`venv/`).
*   📁 **[requirements.txt](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/requirements.txt)**: Specifies external Python library dependencies.
*   📝 **[github_client.py](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/github_client.py)**: Python wrapper encapsulating the PyGithub integration:
    *   [`parse_repo_name(repo)`](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/github_client.py#L16): Normalizes GitHub URLs into standard `owner/repo` path syntax.
    *   [`get_open_prs(repo_name)`](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/github_client.py#L29): Retrieves all currently open PR timelines.
    *   [`get_pr_diff(repo_name, pr_number)`](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/github_client.py#L58): Retrieves code modifications inside a unified git diff format, safe-capped to 24,000 characters to prevent token overflows.
    *   [`post_comment(repo_name, pr_number, comment)`](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/github_client.py#L92): Posts a markdown response back to the PR issue thread.
*   📝 **[mcp_server.py](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/mcp_server.py)**: Standardized FastMCP Server configuring tool calls and running the local regex analyzer:
    *   [`run_local_security_scan(diff)`](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/mcp_server.py#L8): Regular expression scanning logic targeting dynamic executes, unparameterized SQLs, and secrets.
    *   [`fetch_repo_prs(repo)`](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/mcp_server.py#L39): Exposes PR tracking to MCP client agents.
    *   [`fetch_pr_diff(repo, pr_number)`](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/mcp_server.py#L48): Exposes raw code patches to MCP.
    *   [`process_security_inspection(diff_text)`](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/mcp_server.py#L57): Exposes the static inspection utility.
*   📝 **[agent.py](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/agent.py)**: Command Line Interface CLI orchestration rig:
    *   [`run_pr_reviewer_agent(repo_identifier)`](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/agent.py#L36): Pulls open PRs, performs static security sweeps, feeds inputs to Llama, calculates categorization tags, compiles reports, and publishes updates directly to GitHub.
*   📝 **[app.py](file:///C:/Users/adhik/OneDrive/Desktop/Github-PR-Reviewer/app.py)**: Streamlit web dashboard. Houses interactive cards, loading spinners, state tracking, and logs review summaries visually in the browser.

---

## 🛠️ Installation & Setup Guide

### 1. Prerequisites
Ensure you have **Python 3.10+** installed on your system.

### 2. Clone the Repository & Install Dependencies
Clone the repository and install the required packages:
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Credentials
Create a `.env` file in the root directory. You will need a **GitHub Personal Access Token (PAT)** and a **Groq API Key**:
```env
GITHUB_TOKEN=ghp_yourPersonalAccessTokenHere
GROQ_API_KEY=gsk_yourGroqCloudApiKeyHere
```

> [!IMPORTANT]
> The GitHub PAT needs the **repo** scope enabled so it can read pull request patches and post comments on your target repository.

---

## 🚀 Usage Instructions

### Run the Command Line Orchestrator
Launch the terminal runner and input the targeted repository:
```bash
python agent.py
```
**Example Input:** `owner/repo-name`

---

### Run the Streamlit Web Dashboard
Deploy the interactive web app locally:
```bash
streamlit run app.py
```
Open the generated local address (usually `http://localhost:8501`) in your web browser. Input a repository path, click **Fetch and Review Pull Requests**, and view real-time security alerts and AI suggestions inside interactive expandable cards.

---

### Run as an MCP Server
To host the reviewer tools via Model Context Protocol:
```bash
mcp dev mcp_server.py
```
This launches a development environment for the MCP server, exposing the tools to any compliant MCP Client (e.g., Claude Desktop, Cursor, Custom Agents).

---

## 🔒 Static Security Guardrail Rules

The local deterministic pre-check scanning engine analyzes code diff lines against three core vulnerabilities:

| Vulnerability Type | Detection Pattern | Severity |
| :--- | :--- | :--- |
| **Plaintext Secrets** | Regular expression checking case-insensitive matches for `api_key`, `secret`, `password`, `passwd`, or `token` defined with string values. | 🚨 Critical |
| **Dangerous Dynamic Execution** | Direct string presence of python `eval()` or `exec()` structures inside modification additions. | 🚨 Critical |
| **SQL Injection Vulnerabilities** | Added statements concatenating parameters directly inside raw `SELECT` query queries using `%s` or `+` operators. | 🚨 Critical |

---

## 📝 AI Review Template Output Schema

The AI-generated review posted to GitHub conforms to this markdown template:

```markdown
## 🤖 Automated Code Review Report

### 📊 PR Summary
[Provide a concise 2-3 line explanation of what this code change introduces or modifies]

### 🚨 Detailed Analysis
- **File Name & Line:** <insert_filename>:<insert_line_number>
- **Issue Description:** <what is wrong, structural logic flaws, or stylistic problems>
- **Severity:** minor / major / critical
- **Suggested Fix:**
  ```python
  # Code block containing the precise replacement code solution
  ```

### 🏁 Final Verdict
**Verdict:** [Approve / Request Changes / Needs Discussion]

---
*🤖 Applied PR Categorization Label Hint: **[bug-fix / feature / refactor]***
```
