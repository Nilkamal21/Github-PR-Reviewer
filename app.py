import streamlit as st          # Import Streamlit for building our web application dashboard
import github_client            # Import our custom GitHub utility module
import mcp_server               # Import our security engine module
from groq import Groq           # Import Groq to handle our live dashboard AI calls
from dotenv import load_dotenv  # Import dotenv to read environment configurations
import os

# Step 1: Load environment configurations from your hidden .env file
load_dotenv()

# Step 2: Set up Streamlit Page Title and Layout Configs
st.set_page_config(page_title="AI Pull Request Reviewer", page_icon="🤖", layout="wide")

# Initialize the Groq Client safely for our live frontend requests
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=GROQ_API_KEY)

# Define our static System Prompt to ensure Llama formats its thoughts cleanly
SYSTEM_PROMPT = """You are an expert, senior software engineer reviewing a GitHub Pull Request.
Analyze the provided code diff carefully and produce a comprehensive code review report.
You must structure your final review using this exact Markdown template:

### 📊 PR Summary
### 🚨 Detailed Analysis
### 🏁 Final Verdict
"""

# Step 3: Render Dashboard UI Elements on the screen
st.title("🤖 GitHub AI Code Review Agent Dashboard")
st.markdown("Automate senior-level software engineering inspections using Groq, Llama 3.3, and local static analysis.")
st.write("---")

# Create a clean text box input field for the user to type the repo name
repo_input = st.text_input("Enter GitHub Repository Context:", placeholder="e.g., owner/repo or full repository URL")

# Step 4: Define Actions when the user clicks the "Trigger Review Engine" button
if st.button("Fetch and Review Pull Requests", type="primary"):
    if not repo_input:
        st.warning("Please specify a valid repository path or URL target.")
    else:
        with st.spinner("Connecting with repository context and fetching active pull requests..."):
            try:
                # Retrieve all open pull requests via our client helper
                open_prs = github_client.get_open_prs(repo_input)
                
                if not open_prs:
                    st.info("✅ Zero active open Pull Requests discovered for this codebase.")
                else:
                    st.subheader(f"📋 Discovered {len(open_prs)} Active Pull Requests")
                    
                    # Loop through each PR and display them inside clean UI drop-down cards
                    for pr in open_prs:
                        pr_number = pr['pr_number']
                        
                        # st.expander creates a beautiful dropdown card component for each PR
                        with st.expander(f"PR #{pr_number}: {pr['title']} — by @{pr['author']}"):
                            st.write(f"📅 **Opened at:** {pr['created_at']}")
                            st.write(f"🔗 [View Original Timeline on GitHub]({pr['url']})")
                            st.write("---")
                            
                            with st.spinner(f"Running deterministic security scans and AI code review for PR #{pr_number}..."):
                                # 1. Fetch raw diff changes from GitHub API
                                diff_data = github_client.get_pr_diff(repo_input, pr_number)
                                
                                # 2. Run our local regex security engine check pass
                                security_alerts = mcp_server.run_local_security_scan(diff_data)
                                
                                # 3. Fire up our live Llama 3.3 code analysis via Groq Cloud
                                chat_completion = groq_client.chat.completions.create(
                                    messages=[
                                        {"role": "system", "content": SYSTEM_PROMPT},
                                        {"role": "user", "content": f"Review PR:\n{diff_data}"}
                                    ],
                                    model="llama-3.3-70b-versatile",
                                    temperature=0.2,
                                )
                                review_markdown = chat_completion.choices[0].message.content
                                
                                # 4. Render results beautifully inside the browser UI dashboard
                                if security_alerts:
                                    # Displays a bright red warning banner if vulnerabilities exist
                                    st.error("🚨 CRITICAL STATIC VULNERABILITIES DETECTED")
                                    st.markdown(security_alerts)
                                else:
                                    # Displays a green banner if the code regex scans pass cleanly
                                    st.success("✅ Local Security Policy Guardrails Passed Cleanly.")
                                    
                                st.markdown("### 📝 AI Code Review Feedback Summary")
                                st.markdown(review_markdown)
                                
                                # 5. Automatically push comments live to GitHub right from our UI dashboard!
                                final_comment_payload = f"## 🤖 Automated Dashboard Code Review Report\n\n"
                                if security_alerts:
                                    final_comment_payload += security_alerts
                                final_comment_payload += review_markdown
                                
                                github_client.post_comment(repo_input, pr_number, final_comment_payload)
                                st.success("📤 Review report successfully pushed live to the GitHub timeline link above!")
                                
            except Exception as e:
                st.error(f"Execution processing error encountered: {e}")