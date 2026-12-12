"""OSINTProbe - public footprint aggregator (lab-only: probe your OWN identity)."""

import argparse
import hashlib
import re
from datetime import datetime

import requests

HEADERS = {"User-Agent": "OSINTProbe/1.0 (student project)"}
TIMEOUT = 10

# Public profile URLs to check ({username} is replaced).
SITES = {
    "GitHub": "https://github.com/{username}",
    "GitLab": "https://gitlab.com/{username}",
    "Reddit": "https://www.reddit.com/user/{username}",
    "Dev.to": "https://dev.to/{username}",
    "Medium": "https://medium.com/@{username}",
}


def get_title(html):
    """Return the page <title> as a short evidence snippet."""
    match = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    return " ".join(match.group(1).split())[:100] if match else "(no title)"


def check_site(name, template, username):
    """Request one profile URL; return a result dict with status and evidence."""
    url = template.format(username=username)
    result = {"source": name, "url": url, "status": None,
              "found": False, "evidence": ""}
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    except requests.RequestException as error:
        result["evidence"] = f"request failed: {error.__class__.__name__}"
        return result
    result["status"] = response.status_code
    # Found only if 200 AND the username really appears in the page
    # (this catches sites that return 200 for missing profiles).
    if response.status_code == 200 and username.lower() in response.text.lower():
        result["found"] = True
        result["evidence"] = "title: " + get_title(response.text)
    else:
        result["evidence"] = f"HTTP {response.status_code}, no profile evidence"
    return result


def check_github_api(username):
    """Query the public GitHub API and record the public fields."""
    url = f"https://api.github.com/users/{username}"
    result = {"source": "GitHub API", "url": url, "status": None,
              "found": False, "evidence": ""}
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    except requests.RequestException as error:
        result["evidence"] = f"request failed: {error.__class__.__name__}"
        return result
    result["status"] = response.status_code
    if response.status_code == 200:
        data = response.json()
        result["found"] = True
        result["evidence"] = (f"name={data.get('name')}, "
                              f"public_repos={data.get('public_repos')}, "
                              f"created={data.get('created_at')}")
    else:
        result["evidence"] = f"HTTP {response.status_code}"
    return result


def check_gravatar(email):
    """MD5 the trimmed, lowercased email and query the public Gravatar profile."""
    email_hash = hashlib.md5(email.strip().lower().encode()).hexdigest()
    url = f"https://api.gravatar.com/v3/profiles/{email_hash}"
    result = {"source": "Gravatar", "url": url, "status": None,
              "found": False, "evidence": ""}
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    except requests.RequestException as error:
        result["evidence"] = f"request failed: {error.__class__.__name__}"
        return result
    result["status"] = response.status_code
    if response.status_code == 200:
        data = response.json()
        result["found"] = True
        result["evidence"] = f"display_name={data.get('display_name')}"
    else:
        result["evidence"] = f"HTTP {response.status_code}, no public profile"
    return result


def run_probe(username, email):
    """Run every check that applies and return the list of results."""
    results = []
    if username:
        results.extend(check_site(n, t, username) for n, t in SITES.items())
        results.append(check_github_api(username))
    if email:
        results.append(check_gravatar(email))
    return results


def format_report(results, username, email):
    """Build the report text: summary first, then every check."""
    found = [r for r in results if r["found"]]
    lines = [
        "OSINTProbe report",
        f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
        f"Username: {username or '-'}   Email: {email or '-'}",
        f"Found: {len(found)}   Not found: {len(results) - len(found)}",
        "",
    ]
    for r in results:
        label = "FOUND    " if r["found"] else "NOT FOUND"
        lines.append(f"[{label}] {r['source']} (status {r['status']})")
        lines.append(f"    {r['url']}")
        lines.append(f"    evidence: {r['evidence']}")
    return "\n".join(lines)


def parse_args():
    parser = argparse.ArgumentParser(
        description="OSINTProbe - check your own public footprint.")
    parser.add_argument("-u", "--username", help="username to check")
    parser.add_argument("-e", "--email", help="email to check on Gravatar")
    parser.add_argument("-o", "--output", default="report.txt",
                        help="report file (default: report.txt)")
    args = parser.parse_args()
    if not args.username and not args.email:
        parser.error("give a username (-u) or an email (-e)")
    return args


def main():
    args = parse_args()
    results = run_probe(args.username, args.email)
    report = format_report(results, args.username, args.email)
    print(report)
    with open(args.output, "w", encoding="utf-8") as file:
        file.write(report + "\n")
    print(f"\nReport saved to {args.output}")


if __name__ == "__main__":
    main()
