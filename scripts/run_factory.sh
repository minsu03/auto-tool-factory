#!/bin/zsh
source ~/.zshrc
cd ~/auto-tool-factory || exit 1

python3 scripts/1_find_and_build.py
python3 scripts/3_build_index.py

git add .
git commit -m "auto: add new micro tool ($(date '+%Y-%m-%d %H:%M'))"
git push origin main
