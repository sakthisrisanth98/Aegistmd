#!/bin/bash

# AegisMTD AWS EC2 Deployment Script
# This script deploys the AegisMTD platform on AWS EC2

set -e

echo "=========================================="
echo "🛡️ AegisMTD AWS EC2 Deployment Script"
echo "=========================================="

# Configuration
INSTANCE_TYPE="t3.medium"
AMI_ID="ami-0c02fb55956c7d316"  # Amazon Linux 2
KEY_NAME="aegis-key"
SECURITY_GROUP="aegis-security-group"
REGION="us-east-1"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Helper functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if AWS CLI is installed
check_aws_cli() {
    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI is not installed. Please install it first."
        exit 1
    fi
    
    log_info "AWS CLI found"
}

# Check AWS credentials
check_aws_credentials() {
    if ! aws sts get-caller-identity &> /dev/null; then
        log_error "AWS credentials not configured. Please run 'aws configure'"
        exit 1
    fi
    
    log_info "AWS credentials configured"
}

# Create security group
create_security_group() {
    log_info "Creating security group..."
    
    # Check if security group already exists
    if aws ec2 describe-security-groups --group-names $SECURITY_GROUP --region $REGION &> /dev/null; then
        log_warn "Security group $SECURITY_GROUP already exists"
        return
    fi
    
    # Create security group
    SECURITY_GROUP_ID=$(aws ec2 create-security-group \
        --group-name $SECURITY_GROUP \
        --description "AegisMTD Security Group" \
        --region $REGION \
        --query 'GroupId' \
        --output text)
    
    # Add inbound rules
    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 22 \
        --cidr 0.0.0.0/0 \
        --region $REGION
    
    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 80 \
        --cidr 0.0.0.0/0 \
        --region $REGION
    
    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 443 \
        --cidr 0.0.0.0/0 \
        --region $REGION
    
    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 5000 \
        --cidr 0.0.0.0/0 \
        --region $REGION
    
    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 8080 \
        --cidr 0.0.0.0/0 \
        --region $REGION
    
    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 2222 \
        --cidr 0.0.0.0/0 \
        --region $REGION
    
    log_info "Security group created: $SECURITY_GROUP_ID"
}

# Create key pair
create_key_pair() {
    log_info "Creating key pair..."
    
    # Check if key pair already exists
    if aws ec2 describe-key-pairs --key-names $KEY_NAME --region $REGION &> /dev/null; then
        log_warn "Key pair $KEY_NAME already exists"
        return
    fi
    
    # Create key pair and save private key
    aws ec2 create-key-pair \
        --key-name $KEY_NAME \
        --region $REGION \
        --query 'KeyMaterial' \
        --output text > ${KEY_NAME}.pem
    
    chmod 400 ${KEY_NAME}.pem
    
    log_info "Key pair created: ${KEY_NAME}.pem"
}

# Launch EC2 instance
launch_instance() {
    log_info "Launching EC2 instance..."
    
    # User data script for instance initialization
    USER_DATA=$(cat << 'EOF'
#!/bin/bash
yum update -y
yum install -y docker git

# Start Docker
systemctl start docker
systemctl enable docker
usermod -a -G docker ec2-user

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/download/1.29.2/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Clone AegisMTD repository (you'll need to update this with your repo)
cd /home/ec2-user
git clone https://github.com/yourusername/AegisMTD.git
chown -R ec2-user:ec2-user AegisMTD

# Create directories
mkdir -p /home/ec2-user/AegisMTD/logs
mkdir -p /home/ec2-user/AegisMTD/data
chown -R ec2-user:ec2-user /home/ec2-user/AegisMTD

# Start AegisMTD
cd /home/ec2-user/AegisMTD
docker-compose up -d

# Create startup script
cat > /home/ec2-user/start_aegis.sh << 'SCRIPT'
#!/bin/bash
cd /home/ec2-user/AegisMTD
docker-compose up -d
echo "AegisMTD started successfully!"
echo "Dashboard: http://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)"
echo "Settings: http://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)/settings.html"
SCRIPT

chmod +x /home/ec2-user/start_aegis.sh
chown ec2-user:ec2-user /home/ec2-user/start_aegis.sh

EOF
)
    
    # Launch instance
    INSTANCE_ID=$(aws ec2 run-instances \
        --image-id $AMI_ID \
        --count 1 \
        --instance-type $INSTANCE_TYPE \
        --key-name $KEY_NAME \
        --security-groups $SECURITY_GROUP \
        --user-data "$USER_DATA" \
        --region $REGION \
        --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=AegisMTD-Platform}]' \
        --query 'Instances[0].InstanceId' \
        --output text)
    
    log_info "Instance launched: $INSTANCE_ID"
    
    # Wait for instance to be running
    log_info "Waiting for instance to be running..."
    aws ec2 wait instance-running --instance-ids $INSTANCE_ID --region $REGION
    
    # Get public IP
    PUBLIC_IP=$(aws ec2 describe-instances \
        --instance-ids $INSTANCE_ID \
        --region $REGION \
        --query 'Reservations[0].Instances[0].PublicIpAddress' \
        --output text)
    
    log_info "Instance is running at: $PUBLIC_IP"
    
    echo ""
    echo "=========================================="
    echo "🎉 AegisMTD Deployment Complete!"
    echo "=========================================="
    echo "Instance ID: $INSTANCE_ID"
    echo "Public IP: $PUBLIC_IP"
    echo "SSH Command: ssh -i ${KEY_NAME}.pem ec2-user@$PUBLIC_IP"
    echo ""
    echo "🌐 Access Points:"
    echo "Dashboard: http://$PUBLIC_IP"
    echo "Settings: http://$PUBLIC_IP/settings.html"
    echo "API Status: http://$PUBLIC_IP/api/status"
    echo ""
    echo "⏳ Please wait 5-10 minutes for the platform to fully initialize"
    echo "=========================================="
}

# Cleanup function
cleanup() {
    log_info "Cleaning up resources..."
    
    if [ ! -z "$INSTANCE_ID" ]; then
        log_info "Terminating instance: $INSTANCE_ID"
        aws ec2 terminate-instances --instance-ids $INSTANCE_ID --region $REGION
        aws ec2 wait instance-terminated --instance-ids $INSTANCE_ID --region $REGION
    fi
    
    # Delete security group
    if aws ec2 describe-security-groups --group-names $SECURITY_GROUP --region $REGION &> /dev/null; then
        log_info "Deleting security group: $SECURITY_GROUP"
        aws ec2 delete-security-group --group-name $SECURITY_GROUP --region $REGION
    fi
    
    # Delete key pair
    if aws ec2 describe-key-pairs --key-names $KEY_NAME --region $REGION &> /dev/null; then
        log_info "Deleting key pair: $KEY_NAME"
        aws ec2 delete-key-pair --key-name $KEY_NAME --region $REGION
        rm -f ${KEY_NAME}.pem
    fi
    
    log_info "Cleanup complete"
}

# Main deployment function
deploy() {
    log_info "Starting AegisMTD deployment..."
    
    check_aws_cli
    check_aws_credentials
    create_security_group
    create_key_pair
    launch_instance
}

# Handle script arguments
case "${1:-deploy}" in
    deploy)
        deploy
        ;;
    cleanup)
        cleanup
        ;;
    *)
        echo "Usage: $0 [deploy|cleanup]"
        echo "  deploy  - Deploy AegisMTD to AWS EC2 (default)"
        echo "  cleanup - Remove all AWS resources"
        exit 1
        ;;
esac