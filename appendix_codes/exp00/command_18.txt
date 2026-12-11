{
echo "===== UBUNTU ====="
cat /etc/os-release
echo "===== KERNEL ====="
uname -r
echo "===== DOCKER ====="
sudo docker --version
echo "===== TELEGRAF ====="
sudo docker exec telegraf telegraf --version
echo "===== INFLUXDB ====="
sudo docker exec influxdb2 influxd version
echo "===== GRAFANA ====="
curl --max-time 10 -sS http://localhost:3000/api/health
echo
echo "===== IPERF3 ====="
iperf3 --version
echo "===== PYTHON ====="
python3 --version
echo "===== TCPDUMP ====="
tcpdump --version
} 2>&1 | tee raw/04_software_versions.txt
