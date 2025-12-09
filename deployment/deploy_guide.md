# AWS EC2 Deployment Guide

This guide provides step-by-step instructions for deploying the Sentiment Analysis Tool on AWS EC2.

## Prerequisites

- AWS Account with EC2 access
- Basic knowledge of Linux command line
- SSH client installed on your local machine

## Step 1: Launch EC2 Instance

1. **Log in to AWS Console** and navigate to EC2 Dashboard

2. **Launch Instance:**
   - Click "Launch Instance"
   - **Name:** sentiment-analysis-server
   - **AMI:** Ubuntu Server 22.04 LTS (Free tier eligible)
   - **Instance Type:** t2.medium (recommended) or t2.small (minimum)
   - **Key Pair:** Create new or use existing key pair (download .pem file)
   - **Network Settings:**
     - Allow SSH (port 22) from your IP
     - Allow HTTP (port 80) from anywhere
     - Allow HTTPS (port 443) from anywhere (optional)
     - Allow Custom TCP (port 5000) from anywhere (for testing)

3. **Storage:** 20 GB gp3 (recommended)

4. **Launch the instance**

## Step 2: Connect to EC2 Instance

```bash
# Change permissions on your key file
chmod 400 your-key-pair.pem

# Connect via SSH
ssh -i your-key-pair.pem ubuntu@your-ec2-public-ip
```

## Step 3: Install Dependencies

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python 3 and pip
sudo apt install python3 python3-pip python3-venv -y

# Install system dependencies for matplotlib and other packages
sudo apt install python3-dev build-essential libssl-dev libffi-dev -y
sudo apt install python3-tk -y

# Install Git (if you're cloning from repository)
sudo apt install git -y

# Install Nginx (optional, for production deployment)
sudo apt install nginx -y
```

## Step 4: Upload Application Files

### Option A: Using SCP (from your local machine)

```bash
# Create a zip of your project
# On your local machine:
cd C:\Users\shiva\.gemini\antigravity\scratch
tar -czf sentiment-analysis-tool.tar.gz sentiment-analysis-tool/

# Upload to EC2
scp -i your-key-pair.pem sentiment-analysis-tool.tar.gz ubuntu@your-ec2-public-ip:~/

# On EC2, extract the files
ssh -i your-key-pair.pem ubuntu@your-ec2-public-ip
tar -xzf sentiment-analysis-tool.tar.gz
cd sentiment-analysis-tool
```

### Option B: Using Git (if hosted on GitHub)

```bash
git clone https://github.com/yourusername/sentiment-analysis-tool.git
cd sentiment-analysis-tool
```

## Step 5: Set Up Python Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Download NLTK data
python3 -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('punkt_tab')"
```

## Step 6: Train the Model

```bash
# Train the sentiment analysis model
python3 -c "from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()"
```

This will create `data/trained_model.pkl` which will be used by the Flask app.

## Step 7: Test the Application

```bash
# Run Flask development server
python3 app.py
```

Open your browser and navigate to: `http://your-ec2-public-ip:5000`

If it works, press `CTRL+C` to stop the development server.

## Step 8: Production Deployment with Gunicorn

### Install and Configure Gunicorn

```bash
# Gunicorn should already be in requirements.txt
# Test Gunicorn
gunicorn --bind 0.0.0.0:5000 app:app
```

### Create Systemd Service

```bash
# Create service file
sudo nano /etc/systemd/system/sentiment-analysis.service
```

Add the following content:

```ini
[Unit]
Description=Sentiment Analysis Tool - Gunicorn
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/sentiment-analysis-tool
Environment="PATH=/home/ubuntu/sentiment-analysis-tool/venv/bin"
ExecStart=/home/ubuntu/sentiment-analysis-tool/venv/bin/gunicorn --workers 3 --bind 0.0.0.0:5000 app:app

[Install]
WantedBy=multi-user.target
```

### Start and Enable Service

```bash
# Reload systemd
sudo systemctl daemon-reload

# Start the service
sudo systemctl start sentiment-analysis

# Enable on boot
sudo systemctl enable sentiment-analysis

# Check status
sudo systemctl status sentiment-analysis
```

## Step 9: Configure Nginx (Optional but Recommended)

### Create Nginx Configuration

```bash
sudo nano /etc/nginx/sites-available/sentiment-analysis
```

Add the following:

```nginx
server {
    listen 80;
    server_name your-ec2-public-ip;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /home/ubuntu/sentiment-analysis-tool/static;
        expires 30d;
    }

    client_max_body_size 16M;
}
```

### Enable Configuration

```bash
# Create symbolic link
sudo ln -s /etc/nginx/sites-available/sentiment-analysis /etc/nginx/sites-enabled/

# Remove default configuration
sudo rm /etc/nginx/sites-enabled/default

# Test Nginx configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

## Step 10: Configure Firewall

```bash
# Allow Nginx
sudo ufw allow 'Nginx Full'

# Allow SSH
sudo ufw allow OpenSSH

# Enable firewall
sudo ufw enable
```

## Step 11: Access Your Application

Your application should now be accessible at:
- **HTTP:** `http://your-ec2-public-ip`
- **Direct (if not using Nginx):** `http://your-ec2-public-ip:5000`

## Optional: Set Up SSL with Let's Encrypt

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificate (requires domain name)
sudo certbot --nginx -d yourdomain.com

# Auto-renewal is configured automatically
```

## Monitoring and Logs

### View Application Logs

```bash
# View Gunicorn service logs
sudo journalctl -u sentiment-analysis -f

# View Nginx access logs
sudo tail -f /var/log/nginx/access.log

# View Nginx error logs
sudo tail -f /var/log/nginx/error.log
```

### Restart Services

```bash
# Restart application
sudo systemctl restart sentiment-analysis

# Restart Nginx
sudo systemctl restart nginx
```

## Troubleshooting

### Application won't start

```bash
# Check service status
sudo systemctl status sentiment-analysis

# Check logs
sudo journalctl -u sentiment-analysis -n 50

# Verify Python environment
source /home/ubuntu/sentiment-analysis-tool/venv/bin/activate
python3 -c "import flask; print(flask.__version__)"
```

### Port already in use

```bash
# Find process using port 5000
sudo lsof -i :5000

# Kill the process
sudo kill -9 <PID>
```

### Permission issues

```bash
# Fix ownership
sudo chown -R ubuntu:www-data /home/ubuntu/sentiment-analysis-tool

# Fix permissions
chmod -R 755 /home/ubuntu/sentiment-analysis-tool
```

### Model not found

```bash
# Retrain the model
cd /home/ubuntu/sentiment-analysis-tool
source venv/bin/activate
python3 -c "from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()"
```

## Security Best Practices

1. **Change Flask Secret Key:** Edit `app.py` and set a strong random secret key
2. **Restrict SSH Access:** Only allow SSH from your IP in EC2 security group
3. **Keep System Updated:** Regularly run `sudo apt update && sudo apt upgrade`
4. **Use Environment Variables:** Store sensitive configuration in environment variables
5. **Enable HTTPS:** Use SSL certificate for production deployment
6. **Regular Backups:** Backup your trained model and data regularly

## Cost Optimization

- **Use t2.micro** for testing (free tier eligible)
- **Stop instance** when not in use
- **Use Reserved Instances** for long-term deployment
- **Monitor CloudWatch** for resource usage

## Updating the Application

```bash
# SSH into EC2
ssh -i your-key-pair.pem ubuntu@your-ec2-public-ip

# Navigate to project
cd sentiment-analysis-tool

# Pull latest changes (if using Git)
git pull

# Activate virtual environment
source venv/bin/activate

# Install any new dependencies
pip install -r requirements.txt

# Restart service
sudo systemctl restart sentiment-analysis
```

## Support

For issues or questions:
- Check application logs
- Review AWS EC2 documentation
- Verify security group settings
- Ensure all dependencies are installed

---

**Deployment Complete!** Your Sentiment Analysis Tool is now live on AWS EC2.
