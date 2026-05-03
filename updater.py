import urllib.request
import os
import config

def fetch_url(url, timeout=10):
    try:
        req = urllib.request.Request(url, headers={'Cache-Control': 'no-cache'})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.read().decode('utf-8', errors='ignore').strip()
    except Exception as e:
        return None

def check_updates():
    remote_version = fetch_url(config.VERSION_URL)
    
    if not remote_version:
        return {
            "available": False,
            "error": "Failed to fetch version info",
            "current": config.VERSION,
            "remote": None
        }
    
    current = config.VERSION.replace('.', '')
    remote = remote_version.replace('.', '')
    
    try:
        current_num = int(current)
        remote_num = int(remote)
        update_available = remote_num > current_num
    except:
        update_available = remote_version != config.VERSION
    
    return {
        "available": update_available,
        "current": config.VERSION,
        "remote": remote_version,
        "release_url": f"{config.RELEASE_PAGE.rstrip('/')}/tag/{remote_version}" if update_available else None,
        "download_url": config.RELEASE_PAGE
    }

def update_ipset_list(progress_callback=None):
    lists_path = config.get_lists_path()
    list_file = os.path.join(lists_path, "ipset-all.txt")
    
    if progress_callback:
        progress_callback("Fetching IPSet list from GitHub...")
    
    content = fetch_url(config.IPSET_URL)
    
    if not content:
        return False, "Failed to download IPSet list"
    
    with open(list_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    line_count = len([l for l in content.split('\n') if l.strip()])
    
    return True, f"IPSet list updated with {line_count} entries"

def update_hosts_file(progress_callback=None):
    if progress_callback:
        progress_callback("Fetching hosts file from GitHub...")
    
    content = fetch_url(config.HOSTS_URL)
    
    if not content:
        return False, "Failed to download hosts file"
    
    temp_file = os.path.join(config.get_base_dir(), ".config", "temp_hosts.txt")
    
    config_dir = os.path.join(config.get_base_dir(), ".config")
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
    
    with open(temp_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    hosts_path = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 
                             'System32', 'drivers', 'etc', 'hosts')
    
    try:
        with open(hosts_path, 'r', encoding='utf-8', errors='ignore') as f:
            current_hosts = f.read()
        
        if content.strip() in current_hosts:
            return True, "Hosts file is already up to date"
        
        return True, "Hosts file downloaded. Please manually update your system hosts file.", temp_file
    except Exception as e:
        return False, f"Error checking hosts file: {e}"

def is_auto_update_enabled():
    return config.is_check_updates_enabled()

def set_auto_update(enabled):
    config.set_check_updates_enabled(enabled)
    config.save_state()
    return True, "Auto-update check " + ("enabled" if enabled else "disabled")

def check_auto_update(progress_callback=None):
    if not is_auto_update_enabled():
        return None
    
    if progress_callback:
        progress_callback("Checking for updates...")
    
    result = check_updates()
    
    if result["available"]:
        return result
    
    return None