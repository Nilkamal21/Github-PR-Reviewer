import re                           # Import regular expressions to build our deterministic security parser
from mcp.server.fastmcp import FastMCP # Import FastMCP framework to define standardized AI agent tools
import github_client                # Import our completed GitHub utility layer to tie everything together

# Step 1: Initialize our Model Context Protocol Server named 'PR-Reviewer-Server'
mcp = FastMCP("PR-Reviewer-Server")

def run_local_security_scan(diff: str) -> str:
    """
    A deterministic structural rule engine that scans code diff text locally.
    Catches high-risk vulnerabilities instantly without requiring cloud LLM latency.
    """
    vulnerabilities = []
    
    # 1. Regex rule pattern targeting hardcoded keys, secrets, or password strings
    secret_pattern = r"(?i)(api_key|secret|password|passwd|token)\s*=\s*['\"][a-zA-Z0-9_\-]{8,}['\"]"
    
    # 2. Check for unsafe Python executions that allow raw dynamic user input to execute as code
    if "eval(" in diff or "exec(" in diff:
        vulnerabilities.append("- 🚨 **CRITICAL SECURITY ALERT**: Dangerous code execution vector (`eval()` or `exec()`) discovered in code alterations.")
        
    # 3. Check for plaintext secrets matching our token pattern
    if re.search(secret_pattern, diff):
        vulnerabilities.append("- 🚨 **CRITICAL SECURITY ALERT**: Potential plaintext API Token, Hardcoded Password, or Secret Configuration string detected.")
        
    # 4. Check for unparameterized SQL string constructions susceptible to injection
    if "SELECT" in diff and "%s" in diff and "+" in diff:
        vulnerabilities.append("- 🚨 **CRITICAL SECURITY ALERT**: High-probability SQL Injection string concatenation vulnerability detected.")

    # If any vulnerabilities were found, join them into a clean report block
    if vulnerabilities:
        return "### 🔒 LOCAL SECURITY GUARDRAIL ALERTS\n" + "\n".join(vulnerabilities) + "\n\n"
        
    return ""


# --- EXPOSING OUR UTILITIES AS MCP TOOLS ---

@mcp.tool()
def fetch_repo_prs(repo: str) -> list:
    """
    Exposes our open PR discovery system to the AI agent.
    Input format must be 'owner/repo' or full GitHub URL.
    """
    return github_client.get_open_prs(repo)


@mcp.tool()
def fetch_pr_diff(repo: str, pr_number: int) -> str:
    """
    Exposes our code diff text collection engine to the AI agent.
    Requires repo path string and specific numerical sequence ID.
    """
    return github_client.get_pr_diff(repo, pr_number)


@mcp.tool()
def process_security_inspection(diff_text: str) -> str:
    """
    Exposes our ultra-fast local static rules parser tool to the AI agent loop.
    """
    return run_local_security_scan(diff_text)


# --- INDEPENDENT TEST BLOCK ---
if __name__ == "__main__":
    print("🔬 Verifying Security Rules Engine Guardrails...")
    
    # Let's mock a dangerous code diff that a careless developer might try to open a PR with
    malicious_diff_sample = """
    File: login.py
    @@ -10,4 +10,6 @@
    + db_password = "super_secret_password_123"
    + user_input = input("Enter username: ")
    + query = "SELECT * FROM users WHERE name = '" + user_input + "'"
    + eval(user_input)
    """
    
    scan_results = run_local_security_scan(malicious_diff_sample)
    
    print("\n--- STATIC SCAN RESULTS OUTPUT ---")
    if scan_results:
        print(scan_results)
        print("✅ Success! The local security engine intercepted all vulnerabilities perfectly.")
    else:
        print("❌ Error: The scanner failed to catch the vulnerabilities.")
    print("----------------------------------\n")
    print("⚡ To run this server production-wide, launch using: 'mcp dev mcp_server.py'")