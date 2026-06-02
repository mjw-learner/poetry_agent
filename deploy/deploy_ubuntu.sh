#!/usr/bin/env bash
# 自动部署脚本 (Ubuntu 22.04)
# 使用前请修改变量：REPO_URL, APP_PATH, DEPLOY_USER, DOMAIN
set -euo pipefail
REPO_URL="<your-repo-url>"
APP_PATH="/home/deployer/poetry_agent"
DEPLOY_USER="deployer"
DOMAIN="mjwpoetry.com"

echo "确保你以有 sudo 权限的用户运行此脚本"
sudo apt update
sudo apt install -y python3-venv python3-pip nginx git ufw certbot python3-certbot-nginx

# 创建用户并目录
sudo adduser --disabled-password --gecos "" $DEPLOY_USER || true
sudo mkdir -p $APP_PATH
sudo chown $DEPLOY_USER:$DEPLOY_USER $(dirname $APP_PATH)

# 切换到部署用户拉取代码
sudo -u $DEPLOY_USER bash -lc "git clone $REPO_URL $APP_PATH || (cd $APP_PATH && git pull)"

sudo -u $DEPLOY_USER bash -lc "cd $APP_PATH && python3 -m venv .venv && . .venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt gunicorn"

# 复制 systemd unit
sudo cp $APP_PATH/deploy/gunicorn.service /etc/systemd/system/gunicorn.service
sudo sed -i "s|/home/ubuntu/poetry_agent|$APP_PATH|g" /etc/systemd/system/gunicorn.service
sudo sed -i "s|User=www-data|User=$DEPLOY_USER|g" /etc/systemd/system/gunicorn.service
sudo sed -i "s|Group=www-data|Group=$DEPLOY_USER|g" /etc/systemd/system/gunicorn.service
sudo sed -i "s|/home/ubuntu/poetry_agent/.venv/bin|$APP_PATH/.venv/bin|g" /etc/systemd/system/gunicorn.service

sudo systemctl daemon-reload
sudo systemctl enable --now gunicorn

# Nginx 配置
sudo cp $APP_PATH/deploy/nginx_mjwpoetry.conf /etc/nginx/sites-available/$DOMAIN
sudo sed -i "s|/home/ubuntu/poetry_agent|$APP_PATH|g" /etc/nginx/sites-available/$DOMAIN
sudo ln -sf /etc/nginx/sites-available/$DOMAIN /etc/nginx/sites-enabled/$DOMAIN
sudo nginx -t
sudo systemctl restart nginx

# 获取证书
sudo certbot --nginx -d $DOMAIN -d www.$DOMAIN --non-interactive --agree-tos -m admin@$DOMAIN || true

# 防火墙
sudo ufw allow 'Nginx Full'
sudo ufw --force enable

echo "部署完成。请将 DASHSCOPE_API_KEY 写入 /etc/environment 或编辑 /etc/systemd/system/gunicorn.service 来注入环境变量，然后 sudo systemctl restart gunicorn"
