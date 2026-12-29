cd /d/CLAUDE/HOS; P=$(netstat -ano | grep ":5342 .*LISTEN" | awk '{print $NF}' | head -1); [ -n "$P" ] && taskkill //F //PID $P >/dev/null; (npx next start -p 5342 > .snimci/prod.log 2>&1 &); sleep 3
