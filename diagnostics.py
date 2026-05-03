import subprocess
import os
import re
import winreg
from service_logic import run_command, get_service_status, is_process_running, get_windivert_status

def check_bfe():
    code, out, _ = run_command('sc query BFE')
    if code == 0 and 'RUNNING' in out.upper():
        return {"status": "ok", "message": "Base Filtering Engine is running"}
    return {"status": "error", "message": "Base Filtering Engine is not running - required for zapret"}

def check_proxy():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Internet Settings", 0, winreg.KEY_READ)
        proxy_enable, _ = winreg.QueryValueEx(key, "ProxyEnable")
        proxy_server, _ = winreg.QueryValueEx(key, "ProxyServer")
        winreg.CloseKey(key)
        
        if proxy_enable == 1:
            return {"status": "warning", "message": f"System proxy is enabled: {proxy_server}"}
    except:
        pass
    return {"status": "ok", "message": "No system proxy detected"}

def check_tcp_timestamps():
    code, out, _ = run_command('netsh interface tcp show global')
    if code == 0 and 'enabled' in out.lower() and 'timestamps' in out.lower():
        return {"status": "ok", "message": "TCP timestamps are enabled"}
    return {"status": "warning", "message": "TCP timestamps are disabled - enabling..."}

def enable_tcp_timestamps():
    run_command('netsh interface tcp set global timestamps=enabled')

def check_conflicting_processes():
    conflicts = []
    
    processes_to_check = [
        ("AdguardSvc.exe", "Adguard may conflict with Discord"),
        ("Killer", "Killer network software conflicts with zapret"),
    ]
    
    for proc, desc in processes_to_check:
        code, out, _ = run_command(f'tasklist /FI "IMAGENAME eq {proc}"')
        if code == 0 and proc in out:
            conflicts.append({"process": proc, "description": desc})
    
    if conflicts:
        return {"status": "error", "issues": conflicts}
    return {"status": "ok", "issues": []}

def check_conflicting_services():
    conflicts = []
    
    service_patterns = [
        ("Killer", "Killer service conflicts with zapret"),
        ("Intel", "Connectivity", "Intel Connectivity conflicts with zapret"),
        ("TracSrvWrapper", "Check Point conflicts with zapret"),
        ("EPWD", "Check Point conflicts with zapret"),
        ("SmartByte", "SmartByte conflicts with zapret"),
        ("GoodbyeDPI", "GoodbyeDPI conflicts with zapret"),
        ("discordfix_zapret", "Alternative zapret service"),
    ]
    
    code, out, _ = run_command('sc query state= all')
    if code == 0:
        for item in service_patterns:
            name = item[0]
            desc = item[1]
            
            if name in out:
                conflicts.append({"service": name, "description": desc})
    
    if conflicts:
        return {"status": "warning", "issues": conflicts}
    return {"status": "ok", "issues": []}

def check_windivert():
    windivert_status = get_windivert_status()
    process_running = is_process_running()
    
    if windivert_status == "RUNNING" and not process_running:
        return {
            "status": "warning",
            "message": "WinDivert is running but winws.exe is not active"
        }
    return {"status": "ok", "message": f"WinDivert: {windivert_status}, Process: {'Running' if process_running else 'Not running'}"}

def check_bin_files():
    from config import get_bin_path_from_mode
    
    bin_path = get_bin_path_from_mode()
    exe_found = False
    sys_found = False
    
    if os.path.exists(bin_path):
        for f in os.listdir(bin_path):
            if f.endswith('.exe') and 'winws' in f.lower():
                exe_found = True
            if f.endswith('.sys') and 'WinDivert64' in f:
                sys_found = True
    
    issues = []
    if not exe_found:
        issues.append("winws.exe not found")
    if not sys_found:
        issues.append("WinDivert64.sys not found")
    
    if issues:
        return {"status": "error", "issues": issues}
    return {"status": "ok", "message": "All binary files present"}

def check_vpn_services():
    code, out, _ = run_command('sc query state= all')
    vpns = []
    
    if code == 0:
        for line in out.split('\n'):
            if 'VPN' in line.upper():
                match = re.search(r'SERVICE_NAME:\s*(\S+)', line)
                if match:
                    vpns.append(match.group(1))
    
    if vpns:
        return {"status": "warning", "message": f"VPN services found: {', '.join(vpns)}"}
    return {"status": "ok", "message": "No VPN services detected"}

def check_dns():
    try:
        key_path = r"SYSTEM\CurrentControlSet\Services\Dnscache\InterfaceSpecificParameters"
        
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0, winreg.KEY_READ)
        
        doh_found = False
        i = 0
        while True:
            try:
                subkey_name = winreg.EnumKey(key, i)
                subkey = winreg.OpenKey(key, subkey_name, 0, winreg.KEY_READ)
                try:
                    doh_flags, _ = winreg.QueryValueEx(subkey, "DohFlags")
                    if doh_flags and doh_flags > 0:
                        doh_found = True
                except:
                    pass
                winreg.CloseKey(subkey)
            except:
                break
            i += 1
        
        winreg.CloseKey(key)
        
        if doh_found:
            return {"status": "ok", "message": "Secure DNS (DoH) configured"}
    except:
        pass
    
    return {"status": "info", "message": "Secure DNS not configured (optional)"}

def check_hosts_file():
    hosts_path = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 
                             'System32', 'drivers', 'etc', 'hosts')
    
    try:
        with open(hosts_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read().lower()
        
        issues = []
        for domain in ['youtube.com', 'youtu.be', 'discord.com']:
            if domain in content:
                issues.append(f"Hosts file contains {domain} entries")
        
        if issues:
            return {"status": "warning", "issues": issues}
    except:
        pass
    
    return {"status": "ok", "message": "No problematic hosts entries"}

def clear_discord_cache():
    results = []
    
    code, _, _ = run_command('tasklist /FI "IMAGENAME eq Discord.exe"')
    if code == 0:
        run_command('taskkill /IM Discord.exe /F')
        results.append("Discord process closed")
    
    appdata = os.environ.get('APPDATA', '')
    cache_dirs = ['Cache', 'Code Cache', 'GPUCache']
    
    for cache_dir in cache_dirs:
        path = os.path.join(appdata, 'discord', cache_dir)
        if os.path.exists(path):
            try:
                import shutil
                shutil.rmtree(path)
                results.append(f"Cleared {cache_dir}")
            except Exception as e:
                results.append(f"Failed to clear {cache_dir}: {e}")
    
    return results

def run_diagnostics():
    checks = [
        ("Base Filtering Engine", check_bfe),
        ("System Proxy", check_proxy),
        ("TCP Timestamps", check_tcp_timestamps),
        ("Conflicting Processes", check_conflicting_processes),
        ("Conflicting Services", check_conflicting_services),
        ("WinDivert Status", check_windivert),
        ("Binary Files", check_bin_files),
        ("VPN Services", check_vpn_services),
        ("DNS Configuration", check_dns),
        ("Hosts File", check_hosts_file),
    ]
    
    results = []
    
    for name, check_func in checks:
        try:
            result = check_func()
            result['name'] = name
            results.append(result)
        except Exception as e:
            results.append({
                "name": name,
                "status": "error",
                "message": f"Check failed: {e}"
            })
    
    return results

def fix_issues(issues_to_fix):
    results = []
    
    for issue in issues_to_fix:
        if issue == "tcp_timestamps":
            code, out, err = run_command('netsh interface tcp set global timestamps=enabled')
            if code == 0:
                results.append({"action": "tcp_timestamps", "success": True, "message": "TCP timestamps enabled"})
            else:
                results.append({"action": "tcp_timestamps", "success": False, "message": "Failed to enable TCP timestamps"})
        
        elif issue == "discord_cache":
            cache_results = clear_discord_cache()
            results.append({"action": "discord_cache", "success": True, "messages": cache_results})
    
    return results