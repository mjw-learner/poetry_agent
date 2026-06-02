部署说明 - mjwpoetry.com

目标：将本项目部署到一台公网 VPS（例如 Ubuntu 22.04），通过域名 mjwpoetry.com 提供 HTTPS 服务并安全运行。

先决条件：
- 一个可用的域名（mjwpoetry.com）并能修改 DNS（设置 A 记录指向 VPS 公网 IP）
- 一台 Ubuntu/Debian 系统的 VPS，具备 sudo 权限
- 在本地或服务器上安装 Git 并把项目拉到 `/home/ubuntu/poetry_agent`（示例路径）

高层步骤：
1. 在域名服务商处设置 A 记录：
   - host: @ -> 指向你的服务器公网 IP
   - (可选) www -> 同上

2. 在服务器上安装必要软件：
   sudo apt update
   sudo apt install python3-venv python3-pip nginx git

3. 部署项目（示例）：
   sudo useradd -m -s /bin/bash ubuntu || true
   sudo mkdir -p /home/ubuntu/poetry_agent
   sudo chown ubuntu:ubuntu /home/ubuntu/poetry_agent
   su - ubuntu
   git clone <your-repo-url> /home/ubuntu/poetry_agent
   cd /home/ubuntu/poetry_agent
   python3 -m venv .venv
   . .venv/bin/activate
   pip install -r requirements.txt

4. 配置 Gunicorn systemd 服务
   - 将 deploy/gunicorn.service 复制到 /etc/systemd/system/gunicorn.service
   - 修改其中的路径与用户为你的实际路径/用户
   sudo systemctl daemon-reload
   sudo systemctl start gunicorn
   sudo systemctl enable gunicorn

5. 配置 Nginx
   - 将 deploy/nginx_mjwpoetry.conf 复制到 /etc/nginx/sites-available/mjwpoetry
   - 修改 root 与路径为你的实际路径
   sudo ln -s /etc/nginx/sites-available/mjwpoetry /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx

6. 获取 HTTPS 证书（Let's Encrypt）
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d mjwpoetry.com -d www.mjwpoetry.com

7. 防火墙
   sudo ufw allow 'Nginx Full'
   sudo ufw enable

8. 配置环境变量（在 /etc/systemd/system/gunicorn.service 或使用 systemd drop-in）
   - 将 DASHSCOPE_API_KEY, FLASK_ENV 等放在 /etc/environment 或 systemd 环境中（避免把 key 放在 repo）

9. 检查服务
   - sudo systemctl status gunicorn
   - sudo journalctl -u gunicorn -f
   - sudo systemctl status nginx

常见问题与建议：
- 不要把 `.env` 提交到 Git。将敏感的 API Key 放到服务器的环境变量或 secrets 管理里。
- 为了更高可用性可使用 supervisor 或 docker-compose 来管理进程，或部署到容器集群。
- 如果你使用 OAuth 登录，需要在登录供应商处把回调地址设置为 https://mjwpoetry.com/callback（替换为实际路由）。

我可以继续：
- 为你生成 nginx 配置和 systemd 单元（已在 deploy/ 下）。
- 帮你把项目打包为 Docker 镜像并给出 docker-compose.yml（如果你更偏好容器部署）。
- 指导你完成 DNS 指向与 certbot 获取证书步骤。

请选择：
A) 我想用 systemd+nginx（默认）部署到 VPS，请给出详细命令与我输入的内容，我来一步步帮你。
B) 我想用 Docker + docker-compose 部署，请生成 Dockerfile 与 docker-compose.yml。
C) 我自己操作，请把完整清单牌发给我，我照着做。
