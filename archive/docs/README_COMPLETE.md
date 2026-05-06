# AegisMTD - Dual-Mode Deception-Based Cloud Cyber Defense Platform

🛡️ **Advanced Deception-Based Cyber Defense with Dual-Mode Operation**

## Overview

AegisMTD is a production-ready cybersecurity platform that provides both realistic attack simulation for demonstrations and real-time attack detection with deception-based defense capabilities. The platform follows a "Detect → Classify → Score → Deceive → Observe → Respond → Visualize" workflow.

## 🎯 Core Features

### Dual-Mode Operation
- **🎭 Demo Mode**: Safe simulation environment with realistic attack scenarios
- **🛡️ Real Defense Mode**: Live attack detection with automated response

### Deception-Based Defense
- **Honeypot Services**: SSH, Web, and Login honeypots
- **Decoy Endpoints**: Fake admin panels, APIs, and services  
- **Traffic Diversion**: Redirect suspicious users to controlled environments
- **Interaction Logging**: Capture attacker behavior and credentials

### Moving Target Defense
- **Dynamic Endpoints**: Automatic service mutation
- **Port Remapping**: Deception service rotation
- **Alias Changes**: Dynamic service naming
- **Mutation Logging**: Track all defense changes

### Real-Time Visualization
- **3D Globe**: Global attack visualization
- **Live Dashboard**: Real-time metrics and charts
- **Activity Feed**: Recent security events
- **Incident Reports**: Automated security reporting

## 🏗️ Architecture

```
Internet → Nginx Proxy → Flask Backend → Detection Engine
                    ↓
            Frontend Dashboard ← Event Pipeline ← Threat Classifier
                    ↓                    ↓
            Visualization ← Database ← Response Orchestrator
                                        ↓
                            Firewall + Deception + MTD
```

## 🚀 Quick Start

### Option 1: Windows Quick Start
```bash
# Double-click to start
start_aegis.bat
```

### Option 2: Docker Compose
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Option 3: Manual Start
```bash
cd backend
pip install -r requirements.txt
python app.py
```

## 🌐 Access Points

- **Main Dashboard**: http://localhost:5000
- **Settings Page**: http://localhost:5000/settings.html
- **API Status**: http://localhost:5000/api/status
- **Honeypot Web**: http://localhost:8080

## 📊 Dashboard Features

### Risk Summary
- Overall risk score (0-100)
- Current threat level indicator
- Active threats counter
- Blocked IPs count
- Honeypot hits tracking

### Global Threat Map
- 3D interactive globe
- Real-time attack locations
- Click for event details
- Geographic threat distribution

### Analytics Charts
- Attack trend timeline
- Attack type distribution
- Threat severity levels
- Source region analysis

### Operations Panel
- Recent activity stream
- Top attackers list
- Firewall rules status
- Active incidents
- Container health

## 🔧 Configuration

### Mode Switching
1. Navigate to Settings page
2. Select Demo Mode or Real Defense Mode
3. Configure feature toggles:
   - Deception Technology
   - Firewall Protection
   - Moving Target Defense
   - Live Updates

### Demo Mode Setup
- Automatically generates realistic attacks
- Shows global threat patterns
- Safe for presentations
- No real network impact

### Real Mode Setup
- Monitors actual network traffic
- Detects suspicious activity
- Blocks malicious IPs
- Diverts attackers to honeypots

## 🛡️ Security Features

### Attack Detection
- SQL injection patterns
- XSS attempts
- Brute force attacks
- Port scanning
- Directory traversal
- Suspicious user agents
- Request flooding

### Response Actions
- **Monitor**: Log and track
- **Alert**: Dashboard notification
- **Rate Limit**: Slow down attackers
- **Block**: Temporary/permanent IP blocking
- **Divert**: Redirect to honeypots
- **Incident**: Create security incident

### Deception Services
- **Web Honeypot**: Fake admin interfaces
- **Login Honeypot**: Credential capture
- **Shell Honeypot**: Interactive fake terminals
- **API Honeypots**: Fake service endpoints

## 🐳 Docker Deployment

### Services
- **backend**: Flask API server
- **frontend**: Nginx web server
- **honeypot-web**: Web honeypot service
- **honeypot-ssh**: SSH honeypot service (optional)

### Volumes
- `./data`: Database and persistent data
- `./logs`: Application and security logs

### Networks
- Internal bridge network for service communication
- Exposed ports: 80 (web), 5000 (API), 8080 (honeypot), 2222 (SSH honeypot)

## ☁️ AWS Deployment

### Automated Deployment
```bash
# Deploy to AWS EC2
chmod +x deploy_aws.sh
./deploy_aws.sh deploy

# Cleanup resources
./deploy_aws.sh cleanup
```

### Manual AWS Setup
1. Launch EC2 instance (t3.medium recommended)
2. Install Docker and Docker Compose
3. Clone repository
4. Run `docker-compose up -d`
5. Configure security groups for ports 80, 5000, 8080, 2222

### Security Groups
- **Port 80**: Web dashboard access
- **Port 5000**: API access (optional)
- **Port 8080**: Honeypot web interface
- **Port 2222**: SSH honeypot
- **Port 22**: SSH management access

## 📁 Project Structure

```
AegisMTD/
├── backend/                 # Python Flask backend
│   ├── core/               # Core security engines
│   │   ├── detection_engine.py
│   │   ├── classifier.py
│   │   ├── risk_engine.py
│   │   ├── response_orchestrator.py
│   │   ├── firewall_manager.py
│   │   ├── deception_controller.py
│   │   ├── mutation_engine.py
│   │   └── ...
│   ├── honeypots/          # Honeypot services
│   ├── routes/             # API endpoints
│   ├── database/           # Data models
│   ├── services/           # System services
│   └── utils/              # Utilities
├── frontend/               # Web interface
│   ├── assets/
│   │   ├── js/            # JavaScript modules
│   │   └── css/           # Stylesheets
│   ├── index.html         # Welcome page
│   ├── dashboard.html     # Main dashboard
│   └── settings.html      # Configuration
├── nginx/                  # Reverse proxy config
├── docker-compose.yml     # Container orchestration
├── deploy_aws.sh          # AWS deployment script
└── README.md              # This file
```

## 🔌 API Endpoints

### Mode Management
- `GET /api/mode` - Get current mode
- `POST /api/mode` - Switch modes
- `GET /api/settings` - Get settings
- `POST /api/settings` - Update settings

### Dashboard Data
- `GET /api/status` - Platform status
- `GET /api/dashboard/summary` - Dashboard summary
- `GET /api/threat-globe` - Globe data
- `GET /api/recent-activity` - Recent events
- `GET /api/attack-trend` - Attack trends
- `GET /api/attack-types` - Attack distribution

### Security Operations
- `GET /api/firewall/blocked` - Blocked IPs
- `POST /api/firewall/block` - Block IP
- `GET /api/incidents` - Security incidents
- `POST /api/demo/initialize` - Initialize demo data

## 📈 Monitoring & Logging

### Log Files
- `logs/security.log` - Security events
- `logs/api.log` - API requests
- `logs/honeypot.log` - Honeypot interactions
- `logs/system.log` - System events

### Metrics
- Attack frequency and types
- Response effectiveness
- Honeypot interaction rates
- System performance
- Container health

## 🔒 Security Considerations

### Production Deployment
- Change default passwords
- Enable HTTPS with SSL certificates
- Restrict API access
- Configure proper firewall rules
- Regular security updates
- Monitor log files

### Honeypot Isolation
- Honeypots run in isolated containers
- No access to real system resources
- Controlled fake environments
- Comprehensive interaction logging

## 🛠️ Development

### Requirements
- Python 3.8+
- Docker & Docker Compose
- Modern web browser with WebGL
- 2GB RAM minimum
- Network access for GeoIP lookups

### Local Development
```bash
# Backend development
cd backend
pip install -r requirements.txt
python app.py

# Frontend development
cd frontend
# Serve with any web server
python -m http.server 8000
```

## 📚 Documentation

### Attack Types Detected
- **Brute Force**: Login attempts, credential stuffing
- **Web Attacks**: SQL injection, XSS, CSRF
- **Reconnaissance**: Port scans, directory enumeration
- **Malware**: Suspicious payloads, command injection
- **Bots**: Automated scanning, scraping

### Response Strategies
- **Passive**: Monitor and log only
- **Active**: Rate limiting and blocking
- **Deceptive**: Honeypot diversion
- **Adaptive**: Dynamic defense mutation

## 🤝 Support

### Troubleshooting
1. Check service logs: `docker-compose logs`
2. Verify port availability: `netstat -tulpn`
3. Test API endpoints: `curl http://localhost:5000/api/status`
4. Check database: Verify `data/aegis.db` exists

### Common Issues
- **Port conflicts**: Change ports in docker-compose.yml
- **Permission errors**: Check file ownership and permissions
- **Memory issues**: Increase Docker memory allocation
- **Network issues**: Verify firewall and security group settings

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🎯 Use Cases

### Educational
- Cybersecurity training and demonstrations
- Attack simulation for learning
- SOC analyst training
- Capstone projects and research

### Production
- Small to medium business security
- Cloud infrastructure protection
- Threat intelligence gathering
- Security research and analysis

---

**⚠️ Security Notice**: Always run in Demo Mode for testing and presentations. Real Mode will make actual network security changes and should only be used in controlled environments.

**🛡️ AegisMTD** - Protecting your digital assets through deception and intelligence.