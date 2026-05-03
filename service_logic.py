import subprocess
import os
import re
import sys
import config

SERVICE_NAME = config.SERVICE_NAME
DISPLAY_NAME = config.DISPLAY_NAME
SERVICE_DESCRIPTION = config.SERVICE_DESCRIPTION

def run_command(cmd, capture=True):
    try:
        if capture:
            result = subprocess.run(
                cmd, shell=True, capture_output=True,
                text=True, encoding='utf-8', errors='ignore'
            )
            return result.returncode, result.stdout, result.stderr
        else:
            subprocess.run(cmd, shell=True, check=True)
            return 0, "", ""
    except Exception as e:
        return 1, "", str(e)

def get_service_status():
    code, out, _ = run_command(f'sc query {SERVICE_NAME}')
    if code == 0:
        match = re.search(r'STATE\s*:\s*(\d+)\s*(\w+)', out)
        if match:
            state_num, state_text = match.groups()
            return state_text.strip().upper(), int(state_num)
    return "NOT_FOUND", 0

def get_windivert_status():
    code, out, _ = run_command('sc query WinDivert')
    if code == 0:
        match = re.search(r'STATE\s*:\s*(\d+)\s*(\w+)', out)
        if match:
            return match.group(2).strip().upper()
    return "NOT_FOUND"

def is_process_running():
    code, _, _ = run_command('tasklist /FI "IMAGENAME eq winws.exe" | findstr /I "winws.exe"')
    return code == 0

def get_winws_pid():
    code, out, _ = run_command('tasklist /FI "IMAGENAME eq winws.exe" /FO CSV /NH')
    if code == 0:
        match = re.search(r'"winws\.exe","(\d+)"', out)
        if match:
            return match.group(1)
    return None

def check_bin_files():
    bin_path = config.get_bin_path()
    sys_file = None
    exe_file = None
    
    if os.path.exists(bin_path):
        for f in os.listdir(bin_path):
            if f.endswith('.sys') and 'WinDivert64' in f:
                sys_file = os.path.join(bin_path, f)
            if f.endswith('.exe') and 'winws' in f.lower():
                exe_file = os.path.join(bin_path, f)
    
    return exe_file, sys_file

def install_service(mode_name):
    exe_file, sys_file = check_bin_files()
    if not exe_file:
        return False, "winws.exe not found in bin folder"
    if not sys_file:
        return False, "WinDivert64.sys not found in bin folder"
    
    run_command('net stop ' + SERVICE_NAME)
    run_command('sc delete ' + SERVICE_NAME)
    
    game_filter = get_game_filter_settings()
    args = config.build_winws_args(mode_name, game_filter['tcp'], game_filter['udp'])
    
    if not args:
        return False, f"Mode {mode_name} not found in config"
    
    run_command('chcp 437 > nul')
    
    cmd = f'sc create {SERVICE_NAME} binPath= "{exe_file}" DisplayName= "{DISPLAY_NAME}" start= auto'
    code, out, err = run_command(cmd)
    if code != 0:
        return False, f"Failed to create service: {err}"
    
    run_command(f'sc description {SERVICE_NAME} "{SERVICE_DESCRIPTION}"')
    run_command(f'reg add "HKLM\\System\\CurrentControlSet\\Services\\{SERVICE_NAME}" /v zapret-mode /t REG_SZ /d "{mode_name}" /f')
    
    enable_tcp_timestamps()
    
    enable_tcp_timestamps()
    
    script_path = os.path.join(config.get_base_dir(), ".config", "start.bat")
    config_dir = os.path.join(config.get_base_dir(), ".config")
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
    
    args_quoted = " ".join(f'"{a}"' if " " in a else a for a in args.split(" --"))
    args_quoted = args_quoted.replace('" --', '" --')
    
    with open(script_path, 'w') as f:
        f.write(f'@echo off\ncd /d "{config.get_bin_path()}"\n"{exe_file}" {args_quoted}')
    
    script_path_quoted = f'"{script_path}"'
    cmd = f'sc config {SERVICE_NAME} binPath= "cmd /c {script_path_quoted}"'
    run_command(cmd)
    
    code, out, err = run_command(f'net start {SERVICE_NAME}')
    if code != 0:
        return False, f"Failed to start service: {err}"
    
    return True, f"Service installed and started with mode: {mode_name}"

def remove_service():
    status, _ = get_service_status()
    
    if status == "RUNNING":
        run_command('net stop ' + SERVICE_NAME)
    
    run_command('sc delete ' + SERVICE_NAME)
    
    if is_process_running():
        pid = get_winws_pid()
        if pid:
            run_command(f'taskkill /PID {pid} /F')
    
    run_command('net stop WinDivert', capture=False)
    run_command('sc delete WinDivert')
    run_command('net stop WinDivert14', capture=False)
    run_command('sc delete WinDivert14')
    
    start_script = os.path.join(config.get_base_dir(), ".config", "start.bat")
    if os.path.exists(start_script):
        os.remove(start_script)
    
    return True, "Service and related components removed"

def get_game_filter_settings():
    mode = config.get_game_filter_mode()
    
    if mode == "all":
        return {"filter": "1024-65535", "tcp": "1024-65535", "udp": "1024-65535", "mode": "all"}
    elif mode == "tcp":
        return {"filter": "1024-65535", "tcp": "1024-65535", "udp": "12", "mode": "tcp"}
    elif mode == "udp":
        return {"filter": "1024-65535", "tcp": "12", "udp": "1024-65535", "mode": "udp"}
    else:
        return {"filter": "12", "tcp": "12", "udp": "12", "mode": "off"}

def set_game_filter(mode):
    success = config.set_game_filter_mode(mode)
    if success:
        config.save_state()
    return success, f"Game filter set to {mode.upper() if mode != 'off' else 'OFF'}"

def get_ipset_status():
    lists_path = config.get_lists_path()
    list_file = os.path.join(lists_path, "ipset-all.txt")
    
    if not os.path.exists(list_file):
        return "any"
    
    try:
        with open(list_file, 'r') as f:
            lines = [l.strip() for l in f.readlines() if l.strip()]
        
        if len(lines) == 0:
            return "any"
        
        if len(lines) == 1 and lines[0] == "203.0.113.113/32":
            return "none"
        
        return "loaded"
    except:
        return "unknown"

def set_ipset_mode(mode):
    lists_path = config.get_lists_path()
    list_file = os.path.join(lists_path, "ipset-all.txt")
    backup_file = list_file + ".backup"
    
    current_mode = get_ipset_status()
    
    if mode == "loaded":
        if os.path.exists(backup_file):
            if os.path.exists(list_file):
                os.remove(list_file)
            os.rename(backup_file, list_file)
        else:
            return False, "No backup file to restore"
    elif mode == "none":
        if current_mode == "loaded":
            if os.path.exists(backup_file):
                os.remove(backup_file)
            os.rename(list_file, backup_file)
        
        with open(list_file, 'w') as f:
            f.write("203.0.113.113/32\n")
    elif mode == "any":
        with open(list_file, 'w') as f:
            pass
    
    return True, f"IPSet mode set to {mode}"

def enable_tcp_timestamps():
    run_command('chcp 437 > nul')
    code, out, _ = run_command('netsh interface tcp show global | findstr /i "timestamps" | findstr /i "enabled"')
    if code != 0:
        run_command('netsh interface tcp set global timestamps=enabled')

def get_status_info():
    status, _ = get_service_status()
    windivert_status = get_windivert_status()
    process_running = is_process_running()
    exe_file, sys_file = check_bin_files()
    game_filter = get_game_filter_settings()
    ipset_mode = get_ipset_status()
    
    return {
        "service_status": status,
        "windivert_status": windivert_status,
        "process_running": process_running,
        "exe_found": exe_file is not None,
        "sys_found": sys_file is not None,
        "game_filter": game_filter,
        "ipset_mode": ipset_mode,
    }