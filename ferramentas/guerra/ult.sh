T=/tmp/claude-tool-results/009b672d-98de-5209-b230-5136ddb14725; set -- $1 $(ls -tr $T | grep javascript_tool | tail -2 | sed 's/.*-\([0-9a-f]*\)\.txt/\1/'); python3 junta.py $1 $2 $3
