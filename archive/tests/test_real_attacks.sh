#!/bin/bash
# AegisMTD - Real Attack Test Script
# Run this from another machine to test your AWS deployment

echo "🎯 AegisMTD Real Attack Detection Test"
echo "======================================"
echo

if [ -z "$1" ]; then
    echo "Usage: $0 <your-aws-ec2-ip>"
    echo "Example: $0 54.123.45.67"
    exit 1
fi

TARGET_IP=$1
echo "Target: $TARGET_IP"
echo

echo "[TEST 1] Port Scan Detection"
echo "Running nmap scan..."
nmap -sS -p 1-1000 $TARGET_IP
echo "✓ Port scan completed - should appear on dashboard"
echo

echo "[TEST 2] SSH Honeypot"
echo "Attempting SSH connection to honeypot..."
timeout 10 ssh -o ConnectTimeout=5 root@$TARGET_IP -p 2222 << EOF
ls
whoami
cat /etc/passwd
exit
EOF
echo "✓ SSH honeypot test completed"
echo

echo "[TEST 3] Web Attack Simulation"
echo "Testing web vulnerabilities..."
curl -s "http://$TARGET_IP/admin" > /dev/null
curl -s "http://$TARGET_IP/phpmyadmin" > /dev/null
curl -s "http://$TARGET_IP/.env" > /dev/null
curl -s "http://$TARGET_IP/config.php" > /dev/null
curl -s "http://$TARGET_IP/backup/" > /dev/null
echo "✓ Web attack tests completed"
echo

echo "[TEST 4] Web Honeypot"
echo "Testing web honeypot on port 8080..."
curl -s "http://$TARGET_IP:8080/admin" > /dev/null
curl -s "http://$TARGET_IP:8080/login" > /dev/null
echo "✓ Web honeypot tests completed"
echo

echo "[TEST 5] FTP Honeypot"
echo "Testing FTP honeypot..."
timeout 5 ftp -n $TARGET_IP 2121 << EOF
user admin
pass password123
quit
EOF
echo "✓ FTP honeypot test completed"
echo

echo "[TEST 6] Telnet Honeypot"
echo "Testing Telnet honeypot..."
timeout 5 telnet $TARGET_IP 2323 << EOF
admin
password123
exit
EOF
echo "✓ Telnet honeypot test completed"
echo

echo "[TEST 7] MySQL Honeypot"
echo "Testing MySQL honeypot..."
timeout 5 mysql -h $TARGET_IP -P 3306 -u root -p123456 2>/dev/null
echo "✓ MySQL honeypot test completed"
echo

echo "======================================"
echo "🎯 ALL TESTS COMPLETED!"
echo "======================================"
echo
echo "Check your dashboard at: http://$TARGET_IP"
echo
echo "You should see:"
echo "  ✓ New attacks from your IP"
echo "  ✓ Globe marker at your location"
echo "  ✓ Increased risk score"
echo "  ✓ Honeypot hits logged"
echo "  ✓ Your IP in blocked list (after multiple attacks)"
echo
echo "Real-time cyber defense is working! 🛡️"