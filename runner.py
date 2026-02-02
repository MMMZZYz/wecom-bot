# runner.py
import sys
import subprocess
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")

SCRIPT_MAP = {
    "1": "erp_daifa_creat.py",
    "2": "erp_pod2.0_ck_creat.py",
    "3": "erp_pod2.0_gys_creat.py",
    "4": "erp_pod3.0_creat.py",
    "5": "zs_no_upsell_creat.py",
    "6": "zs_pod3.0_creat.py",
    "7": "zs_upsell_creat.py",
}

def main():
    if len(sys.argv) < 2:
        print("❌ 用法：python runner.py 1")
        print("✅ 可用指令：", ", ".join(SCRIPT_MAP.keys()))
        sys.exit(1)

    cmd = sys.argv[1].strip()
    if cmd not in SCRIPT_MAP:
        print(f"❌ 非法指令：{cmd}")
        print("✅ 可用指令：", ", ".join(SCRIPT_MAP.keys()))
        sys.exit(1)

    script_path = os.path.join(SCRIPTS_DIR, SCRIPT_MAP[cmd])
    if not os.path.exists(script_path):
        print(f"❌ 脚本不存在：{script_path}")
        sys.exit(1)

    print("=" * 60)
    print(f"🟡 指令 {cmd} 开始执行")
    print(f"📄 脚本：{os.path.basename(script_path)}")
    print(f"📁 路径：{script_path}")
    print(f"🐍 Python：{sys.executable}")
    print(f"⏰ 时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # 用 -u 防止脚本输出缓冲导致“看起来没反应”
    try:
        subprocess.run([sys.executable, "-u", script_path], check=True)
        print("=" * 60)
        print(f"✅ 指令 {cmd} 执行完成")
    except subprocess.CalledProcessError as e:
        print("=" * 60)
        print(f"❌ 指令 {cmd} 执行失败，返回码：{e.returncode}")
        sys.exit(1)

if __name__ == "__main__":
    main()
