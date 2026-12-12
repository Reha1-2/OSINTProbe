import sys
import hashlib
from datetime import datetime
import requests

HEADERS = {"User-Agent": "OSINTProbe/1.0 (educational project)"}

SITES = {
    "GitHub": {
        "check": "https://github.com/{}",
        "profile": "https://github.com/{}",
        "type": "status",
    },
    "Reddit": {
        "check": "https://www.reddit.com/user/{}/about.json",
        "profile": "https://www.reddit.com/user/{}",
        "type": "status",
    },
    "GitLab": {
        "check": "https://gitlab.com/api/v4/users?username={}",
        "profile": "https://gitlab.com/{}",
        "type": "gitlab",
    },
    "Dev.to": {
        "check": "https://dev.to/{}",
        "profile": "https://dev.to/{}",
        "type": "status",
    },
}


def check_username(username):
    lines = []
    for site, info in SITES.items():
        check_url = info["check"].format(username)
        profile_url = info["profile"].format(username)
        try:
            r = requests.get(check_url, headers=HEADERS, timeout=10)
            if r.status_code == 200:
                if info["type"] == "gitlab":
                    found = len(r.json()) > 0
                else:
                    found = True
                if found:
                    lines.append(f"[FOUND]      {site}: {profile_url}")
                else:
                    lines.append(f"[NOT FOUND]  {site}")
            elif r.status_code == 404:
                lines.append(f"[NOT FOUND]  {site}")
            else:
                lines.append(f"[UNKNOWN]    {site} (status {r.status_code})")
        except (requests.RequestException, ValueError):
            lines.append(f"[ERROR]      {site} could not be checked")
    return lines


def check_email(email):
    lines = []
    email_hash = hashlib.md5(email.strip().lower().encode()).hexdigest()
    lines.append(f"MD5 hash: {email_hash}")
    avatar_url = f"https://gravatar.com/avatar/{email_hash}?d=404"
    try:
        r = requests.get(avatar_url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            lines.append("[FOUND]      Gravatar profile exists")
            lines.append(f"             Profile: https://gravatar.com/{email_hash}")
        elif r.status_code == 404:
            lines.append("[NOT FOUND]  No Gravatar for this email")
        else:
            lines.append(f"[UNKNOWN]    Gravatar (status {r.status_code})")
    except requests.RequestException:
        lines.append("[ERROR]      Gravatar could not be reached")
    return lines


def github_info(username):
    lines = []
    url = f"https://api.github.com/users/{username}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            d = r.json()
            fields = [
                ("Name", d.get("name")),
                ("Bio", d.get("bio")),
                ("Company", d.get("company")),
                ("Location", d.get("location")),
                ("Website", d.get("blog")),
                ("Public repos", d.get("public_repos")),
                ("Followers", d.get("followers")),
                ("Following", d.get("following")),
                ("Account created", d.get("created_at")),
                ("Profile", d.get("html_url")),
            ]
            for label, value in fields:
                lines.append(f"{label + ':':<17}{value if value not in (None, ' ') else 'N/A'}")
        elif r.status_code == 404:
            lines.append("[NOT FOUND]  GitHub user does not exist")
        elif r.status_code == 403:
            lines.append("[UNKNOWN]    GitHub API limit reached, try later")
        else:
            lines.append(f"[UNKNOWN]    GitHub (status {r.status_code})")
    except (requests.RequestException, ValueError):
        lines.append("[ERROR]      GitHub API could not be reached")
    return lines


def save_report(mode, target, lines):
    with open("report.txt", "w", encoding="utf-8") as f:
        f.write("OSINTProbe Report\n")
        f.write(f"Mode: {mode}\n")
        f.write(f"Target: {target}\n")
        f.write(f"Date: {datetime.now():%Y-%m-%d %H:%M}\n\n")
        f.write("\n".join(lines) + "\n")


def run_full(username, email=None):
    lines = ["=== Username check ==="]
    lines += check_username(username)
    lines += ["", "=== GitHub details ==="]
    lines += github_info(username)
    if email:
        lines += ["", "=== Email check ==="]
        lines += check_email(email)
    return lines


def print_usage():
    print("Usage:")
    print("  python main.py user <username>")
    print("  python main.py email <email>")
    print("  python main.py github <username>")
    print("  python main.py full <username> [email]")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print_usage()
    else:
        mode = sys.argv[1].lower()
        target = sys.argv[2]
        extra = sys.argv[3] if len(sys.argv) > 3 else None
        if mode == "user":
            print(f"\nChecking username: {target}\n")
            results = check_username(target)
        elif mode == "email":
            print(f"\nChecking email: {target}\n")
            results = check_email(target)
        elif mode == "github":
            print(f"\nFetching GitHub info: {target}\n")
            results = github_info(target)
        elif mode == "full":
            print(f"\nRunning full scan: {target}\n")
            results = run_full(target, extra)
        else:
            print_usage()
            sys.exit(1)
        print("\n".join(results))
        save_report(mode, target, results)
        print("\nReport saved to report.txt")