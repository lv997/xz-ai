# GitHub Webhook — xz-ai 自动部署

## 架构

```
GitHub (push 到 main 分支)
  │  POST https://gzxsl.top/xzai-webhook/hook
  ▼
Nginx (端口 443，不开放新端口)
  │  proxy_pass http://127.0.0.1:8766
  ▼
webhook.py（监听 127.0.0.1:8766，仅本地）
  │  验证 X-Hub-Signature-256 签名
  ▼
git pull 拉取最新代码
```

- 无需开放额外端口，所有流量走已有 Nginx 443 端口
- webhook 只监听本地回环地址，外部不可直接访问

## 服务管理

```bash
# 查看状态
systemctl status xz-ai-webhook

# 启动 / 停止 / 重启
systemctl start xz-ai-webhook
systemctl stop xz-ai-webhook
systemctl restart xz-ai-webhook

# 查看实时日志
journalctl -u xz-ai-webhook -f
```

## 代码位置

`/var/www/xz-ai/webhook.py` — 约 25 行，一个 FastAPI 应用。

## GitHub 仓库配置步骤

1. 打开 `github.com/lv997/xz-ai` → Settings → Webhooks → **Add webhook**

2. 填写以下字段：

   | 字段 | 值 |
   |------|-----|
   | **Payload URL** | `https://gzxsl.top/xzai-webhook/hook` |
   | **Content type** | `application/json` |
   | **Secret** | 在服务器上执行以下命令获取：<br>`systemctl show xz-ai-webhook -p Environment` |
   | **SSL verification** | **Enable**（已配置 SSL 证书） |
   | **Events** | 勾选 **"Just the push event"**，并在下方限定分支 **`main`** |
   | **Active** | ✅ 勾选 |

3. 点击 **Add webhook** 保存。

## 工作原理

- GitHub 推送代码到 `main` 分支时，向 `Payload URL` 发送 POST 请求
- 请求头携带 `X-Hub-Signature-256` 签名（使用配置的 Secret 对请求体进行 HMAC-SHA256 签名）
- webhook.py 验证签名 → 匹配 `ref == refs/heads/main` → 执行 `git pull`
- `/var/www/xz-ai` 下的代码自动更新，FastAPI 服务会自动重载（`Restart=always`）

## 验证配置

配置完成后，推送一次代码到 main 分支，然后查看 webhook 日志：

```bash
journalctl -u xz-ai-webhook -n 20 --no-pager
```

如果看到类似 `"ok": true` 的输出，说明配置成功。

也可以在 GitHub 仓库页面查看 Webhook 投递记录：
Settings → Webhooks → 点击刚配置的 webhook → **Recent Deliveries**

## 修改 Secret

如要更换密钥：

```bash
# 1. 生成新密钥
NEW_SECRET=$(tr -dc 'a-zA-Z0-9' < /dev/urandom | head -c 32)

# 2. 更新 systemd 配置
sed -i "s/WEBHOOK_SECRET=.*/WEBHOOK_SECRET=$NEW_SECRET/" /etc/systemd/system/xz-ai-webhook.service

# 3. 重载并重启
systemctl daemon-reload && systemctl restart xz-ai-webhook

# 4. 在 GitHub Webhook 设置页面同步修改 Secret
```
