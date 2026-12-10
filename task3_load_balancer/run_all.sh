#!/bin/bash
# Start all three backend servers and the load balancer

echo "Starting backend servers..."
python3 server1.py &
PID1=$!
python3 server2.py &
PID2=$!
python3 server3.py &
PID3=$!

sleep 1
echo "Starting Load Balancer on port 9000..."
python3 load_balancer.py &
PIDLB=$!

echo ""
echo "All services started."
echo "  Server 1 : http://localhost:8001"
echo "  Server 2 : http://localhost:8002"
echo "  Server 3 : http://localhost:8003"
echo "  Load Balancer : http://localhost:9000"
echo ""
echo "Test with: curl http://localhost:9000/"
echo "Press Ctrl+C to stop all."

trap "kill $PID1 $PID2 $PID3 $PIDLB 2>/dev/null; exit" INT TERM
wait
