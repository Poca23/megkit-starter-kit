#!/bin/sh
# Cœur MEGKit : ne pas modifier

cp deploy/pre-push .git/hooks/pre-push
chmod +x .git/hooks/pre-push
echo "Hook pre-push installé."
