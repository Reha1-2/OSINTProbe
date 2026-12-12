\# OSINTProbe



OSINTProbe is a Python command-line tool that collects publicly available

information about a username or email address and saves the results to a

report file. It was built as a final project for PNY Trainings (Cyber Security).



\## Features



\- Username check on GitHub, Reddit, GitLab and Dev.to

\- GitHub profile details (name, company, location, repos, followers)

\- Email check using Gravatar (MD5 hash lookup)

\- Full scan mode that combines all modules

\- Automatic report saved to report.txt



\## Setup



&#x20;   python -m venv venv

&#x20;   .\\venv\\Scripts\\Activate.ps1

&#x20;   python -m pip install requests beautifulsoup4



\## Usage



&#x20;   python main.py user <username>

&#x20;   python main.py email <email>

&#x20;   python main.py github <username>

&#x20;   python main.py full <username> \[email]



\## Notes



\- Only public data is used. No logins, no passwords, no private data.

\- Some sites (for example Reddit) may block automated requests and

&#x20; return status 403. The tool reports these as UNKNOWN instead of

&#x20; guessing.



\## Ethical Use



Use this tool only on your own accounts or on targets you have permission

to investigate. It is built for education and security awareness.

