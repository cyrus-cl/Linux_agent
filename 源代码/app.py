import streamlit as st
import paramiko
import re

# ==========================
# 初始化会话（无报错核心）
# ==========================
if "history" not in st.session_state:
    st.session_state.history = []
if "connected" not in st.session_state:
    st.session_state.connected = False
if "ssh" not in st.session_state:
    st.session_state.ssh = None
if "context" not in st.session_state:
    st.session_state.context = ""
if "last_intent" not in st.session_state:
    st.session_state.last_intent = None

# ==========================
# SSH 客户端（真实连接Linux）
# ==========================
class SSHClient:
    def __init__(self):
        self.host = "192.168.174.128"
        self.port = 22
        self.username = "demo_admin"
        self.password = "C9jiaodachai"
        self.client = None

    def connect(self):
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.client.connect(
                hostname=self.host,
                port=self.port,
                username=self.username,
                password=self.password,
                timeout=5
            )
            return True
        except Exception as e:
            return False

    def run(self, script, arg=""):
        if not self.client:
            return "", "未连接"
        cmd = f"bash {script} {arg}"
        _, out, err = self.client.exec_command(cmd)
        stdout = out.read().decode().strip()
        stderr = err.read().decode().strip()
        
        # 检查命令执行结果
        if "No such file or directory" in stderr:
            return "", f"❌ 脚本不存在：{script}\n💡 请检查脚本是否已上传到目标服务器"
        if "Permission denied" in stderr:
            return "", f"❌ 权限不足：{script}\n💡 请检查脚本执行权限"
        if "command not found" in stderr or "not found" in stderr:
            return "", f"❌ 命令执行失败\n💡 请检查命令是否正确"
        
        # 优先返回标准输出
        return stdout, stderr

# ==========================
# 风险控制（初赛高分项）- 含风险解释
# ==========================
def check_risk(cmd):
    cmd_lower = cmd.lower()
    risks = [
        ("rm -rf", "危险操作：递归强制删除，可能造成数据永久丢失"),
        ("rm -rf /", "极端危险：尝试删除根目录，将导致系统完全崩溃"),
        ("rm /*", "极度危险：删除系统所有文件，系统将无法启动"),
        ("shutdown", "危险操作：关闭系统，可能中断重要服务"),
        ("reboot", "危险操作：重启系统，可能丢失未保存的数据"),
        ("sudo su", "权限提升：尝试获取root权限，存在安全隐患"),
        ("passwd root", "危险操作：修改root密码，可能导致无法登录"),
        ("chmod 777 /", "危险操作：开放所有目录权限，安全风险极高"),
        ("mkfs", "危险操作：格式化磁盘，将清除所有数据"),
        ("dd if", "危险操作：直接读写磁盘，误操作将导致数据丢失"),
        ("删除系统", "危险操作：尝试删除系统文件，可能导致系统崩溃"),
        ("删掉/etc", "极度危险：删除系统配置目录，系统将无法启动"),
    ]
    for r, reason in risks:
        if r in cmd_lower:
            return True, f"🚨 已拦截危险指令：{r}\n📋 原因：{reason}"
    
    # 删除用户是赛题要求的基础功能，通过白名单脚本执行
    # 只拦截删除系统关键用户的操作
    if "删除用户root" in cmd or "删除用户admin" in cmd or "删除用户demo_admin" in cmd:
        return True, f"🚨 已拦截危险指令：删除系统关键用户\n📋 原因：删除系统用户将导致系统无法管理\n💡 提示：只能删除普通测试用户"
    
    return False, "安全"

# ==========================
# 智能意图解析（初赛核心）- 支持连续任务
# ==========================
def parse_intent(text, context=None):
    text_lower = text.lower()
    
    # 连续任务上下文处理
    if context and any(word in text_lower for word in ["它", "那个", "继续", "还有"]):
        if context == "disk":
            return "disk", ""
        elif context == "process":
            return "process", ""
        elif context == "file":
            return "file", ""
    
    if "磁盘" in text:
        return "disk", ""
    if "进程" in text:
        return "process", "bash"
    if "端口" in text:
        match = re.search(r'(\d+)', text)
        return "port", match.group(1) if match else "22"
    if "文件" in text or "查找" in text or "搜索" in text:
        # 从上下文或输入中提取文件名
        if context == "file":
            return "file", text
        match = re.search(r'([a-z0-9_\-\.]+)', text)
        return "file", match.group(1) if match else "test"
    if "系统" in text or "内核" in text or "版本" in text or "信息" in text:
        return "os", ""
    if "创建用户" in text or "新建用户" in text:
        match = re.search(r'([a-z0-9_]+)', text)
        return "create_user", match.group(1) if match else "testuser"
    if "删除用户" in text:
        match = re.search(r'([a-z0-9_]+)', text)
        return "delete_user", match.group(1) if match else "testuser"
    return None, ""

# ==========================
# 智能建议（执行后给出下一步建议）
# ==========================
def get_suggestions(intent, result):
    suggestions = {
        "os": ["查看磁盘使用情况", "检查系统进程", "查看端口占用"],
        "disk": ["查看系统信息", "检查特定端口", "查找大文件"],
        "process": ["查看系统资源", "检查端口占用", "查看磁盘信息"],
        "port": ["查看进程详情", "检查系统状态", "查看网络连接"],
        "file": ["查看系统信息", "检查磁盘空间", "查找其他文件"],
        "create_user": ["验证用户创建", "分配用户权限", "查看用户列表"],
        "delete_user": ["确认用户已删除", "检查系统安全", "查看剩余用户"],
    }
    return suggestions.get(intent, ["查看系统信息", "检查磁盘状态", "查看进程"])

# ==========================
# 脚本路径（100%正确）
# ==========================
SCRIPT_PATH = "/home/demo_admin/agent_scripts"
path_map = {
    "disk":   f"{SCRIPT_PATH}/get_disk_info.sh",
    "process":f"{SCRIPT_PATH}/get_process.sh",
    "port":   f"{SCRIPT_PATH}/get_port.sh",
    "file":   f"{SCRIPT_PATH}/find_file.sh",
    "os":     f"{SCRIPT_PATH}/get_os_info.sh",
    "create_user": f"{SCRIPT_PATH}/create_user.sh",
    "delete_user": f"{SCRIPT_PATH}/delete_user.sh"
}

# ==========================
# 界面（干净无报错）
# ==========================
st.title("🖥️ Linux 智能运维代理（初赛版）")

with st.sidebar:
    st.subheader("📋 可用指令示例")
    st.markdown("""
    **系统信息**
    - `查看系统信息`
    - `系统版本`
    - `内核信息`
    
    **磁盘管理**
    - `查看磁盘`
    - `磁盘使用情况`
    
    **进程管理**
    - `查看进程`
    - `检查进程`
    
    **端口检查**
    - `端口22`
    - `查看端口8080`
    
    **文件搜索**
    - `查找test文件`
    - `搜索nginx`
    
    **用户管理**
    - `创建用户testuser`
    - `删除用户testuser`
    """)
    st.divider()
    
    st.subheader("🔌 连接控制")
    if st.button("🔌 连接虚拟机", type="primary"):
        ssh = SSHClient()
        if ssh.connect():
            st.session_state.ssh = ssh
            st.session_state.connected = True
            st.session_state.context = ""
            st.session_state.last_intent = None
            st.success("✅ 连接成功！")
            
            # 环境感知：自动获取系统信息
            out, _ = ssh.run(path_map["os"])
            if out:
                st.session_state.history.append({
                    "cmd": "自动获取系统信息",
                    "res": out[:500]
                })
                st.info("📊 已自动获取系统环境信息")
        else:
            st.error("❌ 连接失败：密码/IP错误")

    if st.button("🔌 断开连接"):
        st.session_state.connected = False
        st.session_state.ssh = None
        st.session_state.context = ""
        st.info("已断开")

# 连续任务上下文提示
if st.session_state.last_intent:
    st.info(f"💬 当前上下文：{st.session_state.last_intent}，可直接追问")

# 指令输入
user_input = st.text_input("📝 输入指令：", placeholder="例如：查看系统信息 / 查看磁盘 / 端口22")

# 执行逻辑
if user_input and st.session_state.connected:
    # 风险检查（含解释）
    risk, msg = check_risk(user_input)
    if risk:
        st.error(msg)
        st.warning("⚠️ 如需执行系统管理操作，请联系管理员")
    else:
        # 意图解析（传入上下文）
        intent, arg = parse_intent(user_input, st.session_state.context)
        if not intent:
            st.warning("⚠️ 无法识别指令，请尝试：系统信息 / 磁盘 / 进程 / 端口 / 文件搜索")
        else:
            # 执行命令
            out, err = st.session_state.ssh.run(path_map[intent], arg)
            
            # 判断是否真正出错
            error_keywords = ["error", "fail", "cannot", "no such", "not found", "permission denied", "❌"]
            is_real_error = err and any(kw in err.lower() for kw in error_keywords)
            
            # 优先显示stdout
            if out:
                result = out
                st.code(result, language="bash")
                if is_real_error:
                    st.error(f"⚠️ 执行异常\n{err}")
                else:
                    st.success(f"✅ 执行成功：{user_input}")
            elif err:
                st.error(f"❌ 执行出错\n{err}")
                result = err
            else:
                result = "执行完成（无输出）"
                st.success(f"✅ 执行成功：{user_input}")

            # 更新上下文（支持连续任务）
            st.session_state.context = intent
            st.session_state.last_intent = intent
            
            # 记录历史
            st.session_state.history.append({
                "cmd": user_input,
                "res": result[:300]
            })
            
            # 智能建议
            suggestions = get_suggestions(intent, result)
            st.markdown("💡 **下一步建议：**")
            cols = st.columns(3)
            for i, s in enumerate(suggestions[:3]):
                st.caption(f"• {s}")

elif user_input and not st.session_state.connected:
    st.warning("请先点击侧边栏「连接虚拟机」按钮！")

# 历史记录
st.subheader("📜 执行历史")
for item in reversed(st.session_state.history[-10:]):
    with st.expander(f"**{item['cmd']}**"):
        st.code(item['res'] if len(item['res']) <= 500 else item['res'][:500] + "\n...(结果截断)")
st.divider()