#!/bin/bash

# 推送 stock_monitor 代码到 GitHub 仓库的脚本

echo "要将 stock_monitor 代码推送到 GitHub，请执行以下步骤："

echo
echo "1. 生成GitHub个人访问令牌 (Personal Access Token)"
echo "   - 访问 https://github.com/settings/tokens"
echo "   - 点击 'Generate new token'"
echo "   - 选择适当的权限 (repo, workflow 等)"
echo "   - 复制生成的令牌"

echo
echo "2. 运行以下命令来推送代码："
echo "   cd /root/clawd/stock_monitor"
echo "   git remote set-url origin https://<your_username>:<your_token>@github.com/yuanyuanxiao2022/stock_monitor.git"
echo "   git push -u origin master"

echo
echo "或者，你也可以将公钥添加到你的GitHub账户："
echo "1. 将以下公钥添加到 GitHub:"
echo "   cat ~/.ssh/id_rsa.pub"
echo "2. 访问 https://github.com/settings/keys"
echo "3. 点击 'New SSH key'"
echo "4. 将公钥内容粘贴到 'Key' 字段"
echo "5. 运行以下命令推送代码:"
echo "   cd /root/clawd/stock_monitor"
echo "   git remote set-url origin git@github.com:yuanyuanxiao2022/stock_monitor.git"
echo "   git push -u origin master"

echo
echo "当前代码已经添加到本地Git仓库，准备推送。"
echo "仓库路径: /root/clawd/stock_monitor"
echo "当前分支: master"
echo "待推送文件: $(cd /root/clawd/stock_monitor && git status --porcelain | wc -l) 个文件已准备推送"