# load the world-map save and enter the house of a test ROM; usage: bash tools/tload.sh <session>
export PYTHONIOENCODING=utf-8
timeout 100 py -3.11 tools/em.py $1 ready "advance 1200" "press START 3" "advance 300" "press START 3" "advance 260" "press A 3" "advance 200" "press A 3" "advance 60" "press LEFT 3" "advance 20" "press A 3" "advance 400" "press UP 40" "advance 20" "press A 3" "advance 200" shot "advance 200" shot | tail -1
