sudo ss -lntp
sudo ss -tnp | grep 57500
ping -c 5 192.168.100.1
curl --max-time 10 -sS http://localhost:8086/health
curl --max-time 10 -sS http://localhost:3000/api/health
