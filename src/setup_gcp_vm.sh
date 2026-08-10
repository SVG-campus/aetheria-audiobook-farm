#!/bin/bash
# ==============================================================================
# Aetheria Library - Google Cloud VM Auto-Provisioning & Worker Setup Script
# ==============================================================================
set -e

PROJECT_ID="project-757198e6-df23-4e75-b08"
ZONE="us-central1-a"
INSTANCE_NAME="aetheria-render-worker"
MACHINE_TYPE="e2-standard-4" # 4 vCPUs, 16GB RAM for fast video rendering

echo "=================================================="
echo " 🚀 Provisioning Aetheria Library Cloud Render Worker"
echo "=================================================="

# 1. Enable Compute Engine API
gcloud config set project $PROJECT_ID
gcloud services enable compute.googleapis.com

# 2. Create Compute Engine VM Instance with 100GB Disk
gcloud compute instances create $INSTANCE_NAME \
    --zone=$ZONE \
    --machine-type=$MACHINE_TYPE \
    --image-family=ubuntu-2204-lts \
    --image-project=ubuntu-os-cloud \
    --boot-disk-size=100GB \
    --boot-disk-type=pd-ssd \
    --metadata=startup-script='#!/bin/bash
apt-get update && apt-get install -y python3-pip ffmpeg git
git clone https://github.com/SVG-campus/aetheria-audiobook-farm.git /opt/aetheria
cd /opt/aetheria
pip3 install -r requirements.txt
'

echo "=================================================="
echo " ✅ VM Worker Created Successfully!"
echo "    Instance: $INSTANCE_NAME"
echo "    Zone:     $ZONE"
echo "=================================================="
