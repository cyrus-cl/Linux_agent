# 操作系统智能代理

## 项目简介

本项目是一款基于自然语言交互的 Linux 智能运维代理系统，用户可以通过 Web 界面使用自然语言指令完成系统管理操作，无需记忆复杂命令。

## 功能特性

### 基础功能
- **系统信息查询** - 查看主机名、操作系统、内核版本等
- **磁盘管理** - 查看磁盘使用情况和分区信息
- **进程管理** - 查看系统进程列表
- **端口检查** - 查看指定端口的监听状态
- **文件搜索** - 在用户目录下搜索文件
- **用户管理** - 创建和删除测试用户

### 安全特性
- **风险拦截** - 危险操作（如 `rm -rf /`）自动拦截
- **权限控制** - 白名单机制，禁止越权操作
- **可解释性** - 每个操作都有清晰的执行结果反馈

### 交互特性
- **自然语言** - 支持中文自然语言输入
- **连续任务** - 支持上下文连续追问
- **操作历史** - 记录所有操作便于追溯

## 目录结构

```
源代码/
├── app.py                 # 主程序（Streamlit Web界面）
├── requirements.txt        # Python依赖
└── agent_scripts/          # Linux执行脚本
    ├── get_os_info.sh      # 系统信息
    ├── get_disk_info.sh    # 磁盘信息
    ├── get_process.sh      # 进程查询
    ├── get_port.sh         # 端口查询
    ├── find_file.sh        # 文件搜索
    ├── create_user.sh      # 创建用户
    └── delete_user.sh      # 删除用户
```

## 环境要求

- **Windows/Linux**: Python 3.8+
- **目标服务器**: Ubuntu 20.04+ (通过SSH连接)
- **SSH访问**: 需要有效的服务器登录凭据

## 安装步骤

### 1. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 2. 配置服务器信息

编辑 `app.py`，修改以下配置：
```python
self.host = "服务器IP地址"
self.username = "用户名"
self.password = "密码"
```

### 3. 上传脚本到服务器

将 `agent_scripts/` 目录下的所有 `.sh` 脚本上传到服务器的 `/home/demo_admin/agent_scripts/` 目录，并赋予执行权限：

```bash
chmod +x /home/demo_admin/agent_scripts/*.sh
```

### 4. 配置sudo免密（用于用户管理功能）

在服务器上执行：
```bash
echo "用户名 ALL=(ALL) NOPASSWD: /usr/sbin/useradd, /usr/sbin/userdel" | sudo tee /etc/sudoers.d/用户名
sudo chmod 440 /etc/sudoers.d/用户名
```

## 运行

```bash
streamlit run app.py
```

浏览器自动打开 http://localhost:8501

## 使用示例

| 输入指令 | 功能 |
|---------|------|
| 查看系统信息 | 获取系统基本信息 |
| 查看磁盘 | 查看磁盘使用情况 |
| 查看进程 | 列出系统进程 |
| 端口22 | 检查端口22状态 |
| 查找test文件 | 在用户目录搜索文件 |
| 创建用户testuser | 创建测试用户 |
| 删除用户testuser | 删除测试用户 |

## 技术栈

- **前端**: Streamlit
- **远程连接**: Paramiko (SSH)
- **脚本**: Bash Shell
- **目标环境**: Ubuntu Server

## License

MIT License
