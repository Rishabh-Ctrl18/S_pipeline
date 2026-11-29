#!/usr/bin/env python3
"""Print the next plan file in queue/ (alphabetical order), or nothing if the queue is empty. Files starting with sample- are skipped."""
import glob, os

files = sorted(f for f in glob.glob('queue/*.json') if not os.path.basename(f).startswith('sample-'))
print(files[0] if files else '')
