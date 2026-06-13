import os                           # Import OS module to grab our Groq API key safely
from groq import Groq               # Import the official Groq client SDK
from dotenv import load_dotenv      # Import dotenv to read our local environment file
import github_client                # Import our GitHub tool functions
import mcp_server                   # Import our local security engine function

# Step 1: Load environment variables out of our hidden .env file
load_dotenv()

# Step 2: Initialize our Groq Cloud client using our secret API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("Missing GROQ_API_KEY inside your .env environment file.")

groq_client = Groq(api_key=GROQ_API_KEY)

# Step 3: Define a strict System Prompt guiding how Llama behaves as a reviewer
SYSTEM_PROMPT = """You are an expert, senior software engineer reviewing a GitHub Pull Request.
Analyze the provided code diff carefully and produce a comprehensive code review report.

You must structure your final review using this exact Markdown template:

### 📊 PR Summary
[Provide a concise 2-3 line explanation of what this code change introduces or modifies]

### 🚨 Detailed Analysis
- **File Name & Line:** <insert_filename>:<insert_line_number>
- **Issue Description:** <what is wrong, structural logic flaws, or stylistic problems>
- **Severity:** minor / major / critical
- **Suggested Fix:** ```code block containing the precise replacement code solution```

### 🏁 Final Verdict
**Verdict:** [Approve / Request Changes / Needs Discussion]
"""

def run_pr_reviewer_agent(repo_identifier: str):
    """
    Main agent pipeline loop. Discovers open PRs, triggers scans, 
    calls Llama 3.1 for deep inspection, and posts responses to GitHub.
    """
    print(f"\n🚀 Launching AI Review Agent for: '{repo_identifier}'...")
    
    # 1. Fetch all active open PR tracks out of our GitHub client layer
    try:
        open_prs = github_client.get_open_prs(repo_identifier)
    except Exception as e:
        print(f"❌ Aborting. Failed to connect or read repository data: {e}")
        return
        
    if not open_prs:
        print("✅ Zero active open pull requests found for this codebase.")
        return
        
    print(f"📋 Identified {len(open_prs)} open Pull Requests. Commencing analysis pipeline...")
    
    # 2. Iterate through every uncovered PR one by one
    for pr in open_prs:
        pr_num = pr["pr_number"]
        print(f"\n──────────────────────────────────────────────────")
        print(f"🔍 Analyzing PR #{pr_num}: '{pr['title']}' by @{pr['author']}...")
        
        # A. Fetch the raw unified git diff context string
        diff_data = github_client.get_pr_diff(repo_identifier, pr_num)
        
        # B. Run our lightning-fast local security scanner engine pass
        print("🔒 Executing local static security pre-checks...")
        security_alerts = mcp_server.run_local_security_scan(diff_data)
        
        # C. Construct the prompt payload for our heavy engineering model
        llm_prompt = f"""Review the following code modifications for Pull Request #{pr_num}.
Pull Request Title: {pr['title']}

Code Diff Stream:
{diff_data}
"""
        
        print("🧠 Invoking Llama 3.3 via Groq Cloud for deep logical review...")
        # Call the large Llama 3.3 model optimized for complex code evaluation tasks
        ai_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": llm_prompt}
            ],
            model="llama-3.3-70b-versatile", # 🔄 UPDATED TO CURRENT PRODUCTION 70B MODEL
            temperature=0.2,                  
        )
        
        # Extract the Markdown text returned by the model
        llm_review_text = ai_completion.choices[0].message.content
        
        # D. Automatically categorize the type of PR using a fast, cheap classification model call
        print("🔍 Computing semantic classification label...")
        classification_prompt = f"Analyze this pull request title: '{pr['title']}'. Classify it into exactly one word from these options: [bug-fix, feature, refactor]. Return ONLY the word."
        
        label_completion = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": classification_prompt}],
            model="llama-3.1-8b-instant", # 🔄 UPDATED TO CURRENT PRODUCTION 8B MODEL
            temperature=0.1
        )
        computed_label = label_completion.choices[0].message.content.strip().lower()
        
        # E. Combine local security alerts with our deep LLM code analysis text block
        final_unified_comment = f"## 🤖 Automated Code Review Report\n\n"
        if security_alerts:
            final_unified_comment += security_alerts
        final_unified_comment += llm_review_text
        final_unified_comment += f"\n\n---\n*🤖 Applied PR Categorization Label Hint: **{computed_label}***"
        
        # F. Push the final comment live straight onto the GitHub PR page conversation stream!
        print("📤 Pushing unified markdown review comment back upstream to GitHub...")
        github_client.post_comment(repo_identifier, pr_num, final_unified_comment)
        print(f"💾 Success! Review posted successfully to PR #{pr_num}.")

# --- USER RUNNER TERMINAL RIG ---
if __name__ == "__main__":
    print("==================================================")
    print("🤖 GITHUB PR REVIEW AGENT ORCHESTRATOR TERMINAL")
    print("==================================================")
    
    target_repo = input("Enter target GitHub repository path (e.g. owner/repo): ").strip()
    if target_repo:
        run_pr_reviewer_agent(target_repo)
    else:
        print("❌ Error: Repository path cannot be blank.")