
import subprocess
import os
import json
import pandas as pd

# Configuration: List of repositories to scan and Snyk token
repo = "/path/to/repo1"
snyk_token = "your-snyk-token"  # Replace with your actual token

# Set Snyk token as environment variable
os.environ["SNYK_TOKEN"] = snyk_token

# Prepare a list to collect all vulnerability data
vulnerabilities = []

# Function to scan a repository using Snyk CLI and parse results
def snyk_scan(repo_path):
    try:
        print(f"Scanning repository: {repo_path}")
        result = subprocess.run(
            ["snyk", "test", "--json"],
            cwd=repo_path,
            capture_output=True,
            text=True
        )

        # Return code 0 = no issues, 1 = issues found
        if result.returncode in [0, 1]:
            data = json.loads(result.stdout)
            for issue in data.get("vulnerabilities", []):
                vulnerabilities.append({
                    "Repository": os.path.basename(repo_path),
                    "Title": issue.get("title", "N/A"),
                    "Severity": issue.get("severity", "N/A"),
                    "Package": issue.get("package", "N/A"),
                    "Remediation": issue.get("fix", {}).get("upgrade", "Check details")
                })
        else:
            print(f"Error scanning {repo_path}: {result.stderr}")

    except Exception as e:
        print(f"Exception during scan of {repo_path}: {e}")

# Scan all repositories
snyk_scan(repo)

# Convert collected data to DataFrame and export to Excel
if vulnerabilities:
    df = pd.DataFrame(vulnerabilities)
    output_file = "snyk_scan_results.xlsx"
    df.to_excel(output_file, index=False, engine="openpyxl")
    print(f"✅ Scan results saved to {output_file}")
else:
    print("No vulnerabilities found or scan failed.")
