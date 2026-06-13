import os                       # Import Python's built-in OS module to read environment variables
import re                       # Import Regular Expressions module to clean up and parse repository URLs
from github import Github, Auth # Import the Github client manager and modern Auth modules safely
from dotenv import load_dotenv  # Import load_dotenv to read our secret keys out of the local .env file

# Step 1: Load environment variables from the .env file into Python's active memory
load_dotenv()

# Step 2: Grab the GitHub Personal Access Token string we saved inside the secret environment
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# Step 3: Initialize the GitHub API client cleanly using modern non-deprecated token specifications
auth = Auth.Token(GITHUB_TOKEN)
gh = Github(auth=auth)

def parse_repo_name(repo: str) -> str:
    """
    Cleans up the repository input string.
    If a user inputs a full URL like 'https://github.com/owner/repo',
    this function uses regex to extract just the essential 'owner/repo'.
    """
    if "github.com/" in repo:
        # Search for the string pattern immediately following 'github.com/'
        match = re.search(r"github\.com/([^/]+/[^/]+)", repo)
        if match:
            return match.group(1).strip("/")
    return repo.strip()

def get_open_prs(repo_name: str):
    """
    Connects to GitHub via our initialized client session, targets a specific repo,
    and returns metadata parameters about every single active open Pull Request.
    """
    # 1. Standardize formatting down to 'owner/repo' structures
    formatted_repo = parse_repo_name(repo_name)
    
    # 2. Command the GitHub instance to establish connection context with this target repository
    repository = gh.get_repo(formatted_repo)
    
    # 3. Retrieve only the pull request events explicitly listed as open
    prs = repository.get_pulls(state="open")
    
    # 4. Initialize an empty list tracking collection models
    pr_list = []
    
    # 5. Iteratively capture relevant data fields for our AI context downstream
    for pr in prs:
        pr_list.append({
            "pr_number": pr.number,                  # Unique identifier key number
            "title": pr.title,                      # Title header text of the submission
            "author": pr.user.login,                 # Username profile login handler
            "created_at": pr.created_at.isoformat(), # Raw timestamp data cast safely to standard string
            "url": pr.html_url                       # Direct browser viewport link destination
        })
        
    return pr_list

def get_pr_diff(repo_name: str, pr_number: int) -> str:
    """
    Retrieves the raw git unified diff file stream contents of an active PR target.
    Extracts explicit file alterations so our AI model can evaluate individual code variations.
    """
    # 1. Clean the incoming repository text payload
    formatted_repo = parse_repo_name(repo_name)
    
    # 2. Get the repository data state references
    repository = gh.get_repo(formatted_repo)
    
    # 3. Open access to the requested unique pull request sequence
    pr = repository.get_pull(pr_number)
    
    # 4. Fetch the array of individual files modified inside the commit profile
    changed_files = pr.get_files()
    
    # 5. Instanciate a string string-accumulator variable 
    diff_str = ""
    
    # 6. Parse every altered file structure block individually
    for file in changed_files:
        diff_str += f"File: {file.filename}\n"
        # file.patch yields standard git patch chunks highlighting added (+) and deleted (-) code lines
        diff_str += f"{file.patch}\n\n"
        
    # --- Context Window Guardrail Engine ---
    # Large codebases generate immense logs. We cap memory character allocation lengths at 24,000
    # characters (roughly 6,000 model structural tokens) to prevent context runtime exhaustion crashes.
    if len(diff_str) > 24000:
        diff_str = diff_str[:24000] + "\n\n[Warning: Diff truncated here by the agent to prevent token overflow]"
        
    return diff_str

def post_comment(repo_name: str, pr_number: int, comment: str) -> None:
    """
    Posts a review markdown comment block directly into the live conversation timeline of the PR.
    """
    formatted_repo = parse_repo_name(repo_name)
    repository = gh.get_repo(formatted_repo)
    pr = repository.get_pull(pr_number)
    
    # Use PyGithub's issue interface mechanics to cleanly append our text review payload
    pr.create_issue_comment(comment)

# --- LIVE TESTING RIG BLOCK ---
if __name__ == "__main__":
    test_repo = "pallets/flask"
    print(f"🔄 Interrogating live target repository: '{test_repo}'...")
    
    try:
        # Step A: Validate list discovery metrics
        open_pull_requests = get_open_prs(test_repo)
        print(f"✅ Successfully discovered {len(open_pull_requests)} active open PR tracks!\n")
        
        if open_pull_requests:
            # Pick the top active structural element from the array to use as our deep-dive test target
            first_pr = open_pull_requests[0]
            target_id = first_pr["pr_number"]
            
            print(f"🔬 Testing deep file extraction parameters against PR #{target_id}...")
            print(f"Headline: '{first_pr['title']}' by @{first_pr['author']}\n")
            
            # Step B: Validate our new diff extraction processing system
            raw_diff_sample = get_pr_diff(test_repo, target_id)
            print("✅ Code diff content stream compiled flawlessly!")
            print("--- PRINTING CODE MODIFICATION WINDOW PREVIEW ---")
            
            # Print just the initial 600 characters so the command prompt remains clean and legible
            print(raw_diff_sample[:600])
            print("\n-------------------------------------------------")
            print("🎉 Validation Complete! The entire GitHub client engine layer functions perfectly.")
            
        else:
            print("⚠️ No open PR targets found available to inspect inside this codebase.")
            
    except Exception as e:
        print(f"❌ Structural Execution Exception Encountered: {e}")