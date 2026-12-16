"""Run Group 04's app on one proposal ID without changing their folder.

Uses their README command (python -m app.editorial_agent <ID>) with their own
data, but sets the working directory to this folder so the JSON log lands in
evidence/peer_review/runs/ instead of PEER_REVIEW/project/runs/.
The Groq key is read from the repository's .env and never printed.
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PROJECT = REPO / 'PEER_REVIEW' / 'project'

env = dict(os.environ)
for line in (REPO / '.env').read_text(encoding='utf-8').splitlines():
    if line.strip().startswith('GROQ_API_KEY='):
        env['GROQ_API_KEY'] = line.split('=', 1)[1].strip().strip('"').strip("'")
if not env.get('GROQ_API_KEY'):
    sys.exit('GROQ_API_KEY not found in .env')
env['PYTHONPATH'] = str(PROJECT)
env['PYTHONIOENCODING'] = 'utf-8'

proposal_id = sys.argv[1]
subprocess.run([sys.executable, '-m', 'app.editorial_agent', proposal_id,
                '--data-dir', str(PROJECT / 'data')], cwd=HERE, env=env, check=False)
