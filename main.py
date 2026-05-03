import os
import sys
import ctypes

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

if not is_admin():
    print("Requesting administrator privileges...")
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, __file__, None, 1)
    sys.exit(0)

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.layout import Layout
from rich.align import Align
from rich.prompt import Prompt, Confirm
from rich import box
import service_logic
import updater
import diagnostics
import config

console = Console()

ASCII_ART = """
██ ██████╗  ██████╗ ██████╗ ████████╗███████╗██████╗ 
██ ██╔══██╗██╔═══██╗██╔══██╗╚══██╔══╝██╔════╝██╔══██╗
██ ██████╔╝██║   ██║██████╔╝   ██║   █████╗  ██║  ██║
██ ██╔══██╗██║   ██║██╔═══╝    ██║   ██╔══╝  ██║  ██║
██ ██║  ██║╚██████╔╝██║        ██║   ███████╗██████╔╝
╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═╝        ╚═╝   ╚══════╝╚═════╝ 
"""

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    console.clear()
    
    console.print()
    console.print(Align.center(Text(ASCII_ART, style="cyan bold")))
    console.print(Align.center(Text("DPI BYPASS MANAGER", style="yellow bold", justify="center")))
    console.print()
    
    status_info = service_logic.get_status_info()
    mode = config.MODE
    
    header_table = Table(box=box.DOUBLE, show_header=False, width=console.width - 2)
    header_table.add_column()
    header_table.add_row(f"[cyan]v{config.VERSION}[/cyan]  [white]Mode:[/white] [yellow]{mode}[/yellow]  [white]Game:[/white] [green]{status_info['game_filter']['mode'].upper()}[/green]  [white]IPSet:[/white] [green]{status_info['ipset_mode'].upper()}[/green]")
    
    console.print(Align.center(header_table))
    console.print()

def get_menu_items():
    status_info = service_logic.get_status_info()
    
    items = [
        ("", "[cyan]═══ SERVICE ═══[/cyan]"),
        ("1", "🚀 Install Service"),
        ("2", "🛑 Remove Service"),
        ("3", "📊 Check Status"),
        ("", "[cyan]═══ SETTINGS ═══[/cyan]"),
        ("4", f"⚙️  Configuration"),
        ("5", f"🎮 Game Filter  [{status_info['game_filter']['mode'].upper()}]"),
        ("6", f"🌐 IPSet Mode   [{status_info['ipset_mode'].upper()}]"),
        ("", "[cyan]═══ LISTS ═══[/cyan]"),
        ("D", "📋 Manage Domain Lists"),
        ("", "[cyan]═══ UPDATES ═══[/cyan]"),
        ("7", "📥 Update IPSet"),
        ("8", "📥 Update Hosts"),
        ("9", "🔄 Check Updates"),
        ("", "[cyan]═══ TOOLS ═══[/cyan]"),
        ("A", "🔧 Diagnostics"),
        ("T", "📝 Run Tests"),
        ("L", "📋 View Logs"),
        ("", "[cyan]════════════════════════════════════════[/cyan]"),
        ("0", "🚪 Exit"),
    ]
    
    return items

def print_menu():
    print_header()
    
    items = get_menu_items()
    
    for key, text in items:
        if key:
            console.print(Align.center(f"  [white][[/white][yellow]{key}[/yellow][white]][/white] {text}"))
        else:
            console.print(Align.center(text))
    
    console.print()

def get_mode_options():
    modes = []
    for mode in config.AVAILABLE_MODES:
        display = mode.replace("general", "gen").replace("(", "").replace(")", "").strip()
        modes.append((mode, display))
    return modes

def select_mode():
    clear_screen()
    console.print("\n[yellow]Select bypass mode:[/yellow]\n")
    
    modes = get_mode_options()
    for i, (mode, display) in enumerate(modes, 1):
        console.print(f"  [cyan]{i}[/cyan]. {display}")
    
    console.print()
    choice = Prompt.ask("[yellow]Enter mode number[/yellow]", default="1")
    
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(modes):
            return modes[idx][0]
    except:
        pass
    
    return modes[0][0]

def install_service():
    clear_screen()
    console.print("\n[yellow]Installing Zapret service...[/yellow]\n")
    
    mode = select_mode()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Installing...", total=100)
        
        progress.update(task, description="Parsing configuration...")
        import time
        time.sleep(0.3)
        progress.update(task, advance=20)
        
        progress.update(task, description="Setting up service...")
        time.sleep(0.3)
        progress.update(task, advance=30)
        
        success, message = service_logic.install_service(mode)
        
        progress.update(task, advance=50 if success else 100)
    
    if success:
        console.print(f"\n[green]✓ {message}[/green]")
    else:
        console.print(f"\n[red]✗ {message}[/red]")
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def remove_service():
    clear_screen()
    console.print("\n[yellow]Removing Zapret service...[/yellow]\n")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Removing...", total=100)
        
        progress.update(task, description="Stopping service...")
        import time
        time.sleep(0.3)
        progress.update(task, advance=30)
        
        progress.update(task, description="Cleaning up...")
        time.sleep(0.3)
        progress.update(task, advance=30)
        
        success, message = service_logic.remove_service()
        
        progress.update(task, advance=40 if success else 100)
    
    console.print(f"\n[green]✓ {message}[/green]")
    console.print()
    console.print("Press Enter to continue...")
    input()

def check_status():
    clear_screen()
    console.print("\n[yellow]Checking system status...[/yellow]\n")
    
    status = service_logic.get_status_info()
    
    status_table = Table(title="Status Overview", box=box.ROUNDED)
    status_table.add_column("Component", style="cyan", width=25)
    status_table.add_column("Status", width=50)
    
    service_status = status['service_status']
    service_color = "green" if service_status == "RUNNING" else "red"
    
    status_table.add_row("Service", f"[{service_color}]{service_status}[/{service_color}]")
    status_table.add_row("WinDivert", f"[{'green' if status['windivert_status'] == 'RUNNING' else 'yellow'}]{status['windivert_status']}[/{'green' if status['windivert_status'] == 'RUNNING' else 'yellow'}]")
    status_table.add_row("winws.exe", f"[{'green' if status['process_running'] else 'red'}]{'Running' if status['process_running'] else 'Not running'}[/{'green' if status['process_running'] else 'red'}]")
    status_table.add_row("winws.exe", f"[{'green' if status['exe_found'] else 'red'}]{'Found' if status['exe_found'] else 'NOT FOUND'}[/{'green' if status['exe_found'] else 'red'}]")
    status_table.add_row("WinDivert64.sys", f"[{'green' if status['sys_found'] else 'red'}]{'Found' if status['sys_found'] else 'NOT FOUND'}[/{'green' if status['sys_found'] else 'red'}]")
    status_table.add_row("Game Filter", f"[yellow]{status['game_filter']['mode'].upper()}[/yellow]")
    status_table.add_row("IPSet Mode", f"[yellow]{status['ipset_mode'].upper()}[/yellow]")
    
    console.print(status_table)
    console.print()
    console.print("Press Enter to continue...")
    input()

def show_configuration():
    clear_screen()
    
    config_table = Table(title="Current Configuration", box=box.ROUNDED)
    config_table.add_column("Setting", style="cyan", width=30)
    config_table.add_column("Value", width=50)
    
    config_table.add_row("Version", config.VERSION)
    config_table.add_row("Mode", config.MODE)
    config_table.add_row("Service Name", config.SERVICE_NAME)
    config_table.add_row("SNI", config.SNI)
    config_table.add_row("Auto Update", "Enabled" if config.AUTO_UPDATE else "Disabled")
    config_table.add_row("GitHub Repo", config.GITHUB_REPO)
    
    console.print("\n")
    console.print(config_table)
    console.print()
    console.print("Press Enter to continue...")
    input()

def set_game_filter():
    clear_screen()
    console.print("\n[yellow]Game Filter Settings[/yellow]\n")
    console.print("  [cyan]1.[/cyan] All (TCP + UDP)")
    console.print("  [cyan]2.[/cyan] TCP only")
    console.print("  [cyan]3.[/cyan] UDP only")
    console.print("  [cyan]0.[/cyan] Disable")
    console.print()
    
    choice = Prompt.ask("[yellow]Select option[/yellow]", default="0")
    
    modes = {"1": "all", "2": "tcp", "3": "udp", "0": "off"}
    mode = modes.get(choice, "off")
    
    success, message = service_logic.set_game_filter(mode)
    
    console.print(f"\n[green]✓ {message}[/green]")
    console.print("Restart the service to apply changes.")
    console.print()
    console.print("Press Enter to continue...")
    input()

def set_ipset_mode():
    clear_screen()
    console.print("\n[yellow]IPSet Mode Settings[/yellow]\n")
    console.print("  [cyan]1.[/cyan] Loaded (use downloaded list)")
    console.print("  [cyan]2.[/cyan] None (empty list)")
    console.print("  [cyan]3.[/cyan] Any (process all)")
    console.print()
    
    choice = Prompt.ask("[yellow]Select option[/yellow]", default="1")
    
    modes = {"1": "loaded", "2": "none", "3": "any"}
    mode = modes.get(choice, "loaded")
    
    success, message = service_logic.set_ipset_mode(mode)
    
    if success:
        console.print(f"\n[green]✓ {message}[/green]")
    else:
        console.print(f"\n[red]✗ {message}[/red]")
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def update_ipset():
    clear_screen()
    console.print("\n[yellow]Updating IPSet list...[/yellow]\n")
    
    success, message = updater.update_ipset_list()
    
    if success:
        console.print(f"[green]✓ {message}[/green]")
    else:
        console.print(f"[red]✗ {message}[/red]")
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def update_hosts():
    clear_screen()
    console.print("\n[yellow]Updating Hosts file...[/yellow]\n")
    
    success, message = updater.update_hosts_file()
    
    if success:
        console.print(f"[green]✓ {message}[/green]")
    else:
        console.print(f"[red]✗ {message}[/red]")
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def check_updates():
    clear_screen()
    console.print("\n[yellow]Checking for updates...[/yellow]\n")
    
    with console.status("[cyan]Connecting to GitHub...[/cyan]"):
        result = updater.check_updates()
    
    if result.get("error"):
        console.print(f"[red]✗ {result['error']}[/red]")
    elif result["available"]:
        console.print(f"[green]✓ New version available:[/green] {result['remote']}")
        console.print(f"[yellow]  Current version:[/yellow] {result['current']}")
        console.print(f"\n[cyan]Release page:[/cyan] {result['release_url']}")
    else:
        console.print(f"[green]✓ You have the latest version[/green] ({result['current']})")
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def run_diagnostics():
    clear_screen()
    console.print("\n[yellow]Running diagnostics...[/yellow]\n")
    
    results = diagnostics.run_diagnostics()
    
    diag_table = Table(title="Diagnostic Results", box=box.ROUNDED)
    diag_table.add_column("Check", style="cyan", width=30)
    diag_table.add_column("Status", width=20)
    diag_table.add_column("Details", width=50)
    
    for result in results:
        status_style = {
            "ok": "green",
            "error": "red",
            "warning": "yellow",
            "info": "cyan"
        }.get(result["status"], "white")
        
        message = result.get("message", "")
        issues = result.get("issues", [])
        
        if issues:
            message = "; ".join([i.get("description", str(i)) for i in issues])
        
        diag_table.add_row(
            result["name"],
            f"[{status_style}]{result['status'].upper()}[/{status_style}]",
            message[:50] + "..." if len(message) > 50 else message
        )
    
    console.print(diag_table)
    
    auto_fix = Confirm.ask("\n[yellow]Run automatic fixes?[/yellow]", default=False)
    if auto_fix:
        fixes = diagnostics.fix_issues(["tcp_timestamps"])
        for fix in fixes:
            if fix.get("success"):
                console.print(f"[green]✓ {fix['message']}[/green]")
            else:
                console.print(f"[red]✗ {fix['message']}[/red]")
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def run_tests():
    clear_screen()
    console.print("\n[yellow]Running connection tests...[/yellow]\n")
    
    import subprocess
    base_dir = config.get_base_dir()
    test_script = os.path.join(base_dir, "utils", "test zapret.ps1")
    
    if os.path.exists(test_script):
        try:
            subprocess.Popen(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', test_script],
                           creationflags=subprocess.CREATE_NEW_CONSOLE)
            console.print("[green]✓ Tests started in new window[/green]")
        except Exception as e:
            console.print(f"[red]✗ Failed to start tests: {e}[/red]")
    else:
        console.print(f"[yellow]⚠ Test script not found:[/yellow] {test_script}")
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def get_list_file_path(list_name):
    lists_path = config.get_lists_path()
    file_path = os.path.join(lists_path, list_name)
    if not os.path.exists(file_path):
        with open(file_path, 'w', encoding='utf-8') as f:
            pass
    return file_path

def read_list_entries(list_name):
    file_path = get_list_file_path(list_name)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        return lines
    except Exception:
        return []

def write_list_entries(list_name, entries):
    file_path = get_list_file_path(list_name)
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            for entry in sorted(set(entries)):
                f.write(entry + '\n')
        return True
    except Exception as e:
        return False

def add_domain_to_list(list_name, title):
    clear_screen()
    console.print(f"\n[yellow]{title} — Add Domain[/yellow]\n")
    
    domain = Prompt.ask("[cyan]Enter domain[/cyan] (e.g. example.com)").strip().lower()
    
    if not domain:
        console.print("\n[red]✗ Empty input[/red]")
        console.print("Press Enter to continue...")
        input()
        return
    
    # Remove protocol prefixes if present
    domain = domain.replace("http://", "").replace("https://", "").replace("www.", "")
    # Remove everything after /
    if "/" in domain:
        domain = domain.split("/")[0]
    
    entries = read_list_entries(list_name)
    
    if domain in entries:
        console.print(f"\n[yellow]⚠ Domain already in list[/yellow]")
    else:
        entries.append(domain)
        if write_list_entries(list_name, entries):
            console.print(f"\n[green]✓ Added: {domain}[/green]")
        else:
            console.print(f"\n[red]✗ Failed to save[/red]")
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def remove_domain_from_list(list_name, title):
    clear_screen()
    console.print(f"\n[yellow]{title} — Remove Domain[/yellow]\n")
    
    entries = read_list_entries(list_name)
    
    if not entries:
        console.print("[yellow]⚠ List is empty[/yellow]")
        console.print()
        console.print("Press Enter to continue...")
        input()
        return
    
    console.print("[cyan]Current entries:[/cyan]")
    for i, entry in enumerate(entries, 1):
        console.print(f"  [white]{i}.[/white] {entry}")
    
    console.print()
    choice = Prompt.ask("[cyan]Enter number or domain to remove[/cyan] (or 0 to cancel)", default="0")
    
    if choice == "0":
        return
    
    removed = False
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(entries):
            removed_domain = entries.pop(idx)
            removed = True
            console.print(f"\n[green]✓ Removed: {removed_domain}[/green]")
        else:
            console.print(f"\n[red]✗ Invalid number[/red]")
    else:
        domain = choice.strip().lower().replace("http://", "").replace("https://", "").replace("www.", "")
        if "/" in domain:
            domain = domain.split("/")[0]
        
        if domain in entries:
            entries.remove(domain)
            removed = True
            console.print(f"\n[green]✓ Removed: {domain}[/green]")
        else:
            console.print(f"\n[red]✗ Domain not found[/red]")
    
    if removed:
        write_list_entries(list_name, entries)
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def view_domain_list(list_name, title):
    clear_screen()
    console.print(f"\n[yellow]{title}[/yellow]\n")
    
    entries = read_list_entries(list_name)
    
    if not entries:
        console.print("[yellow]⚠ List is empty[/yellow]")
    else:
        for i, entry in enumerate(entries, 1):
            console.print(f"  [white]{i}.[/white] {entry}")
        console.print(f"\n[cyan]Total: {len(entries)} entries[/cyan]")
    
    console.print()
    console.print("Press Enter to continue...")
    input()

def manage_domain_lists():
    while True:
        clear_screen()
        console.print("\n[yellow]Domain Lists Management[/yellow]\n")
        
        console.print("  [cyan]1.[/cyan] View Bypass List (list-general-user.txt)")
        console.print("  [cyan]2.[/cyan] Add to Bypass List")
        console.print("  [cyan]3.[/cyan] Remove from Bypass List")
        console.print()
        console.print("  [cyan]4.[/cyan] View Exclude List (list-exclude-user.txt)")
        console.print("  [cyan]5.[/cyan] Add to Exclude List")
        console.print("  [cyan]6.[/cyan] Remove from Exclude List")
        console.print()
        console.print("  [cyan]0.[/cyan] Back to Main Menu")
        console.print()
        
        choice = Prompt.ask("[yellow]Select option[/yellow]", default="0")
        
        if choice == "1":
            view_domain_list("list-general-user.txt", "Bypass List (User)")
        elif choice == "2":
            add_domain_to_list("list-general-user.txt", "Bypass List")
        elif choice == "3":
            remove_domain_from_list("list-general-user.txt", "Bypass List")
        elif choice == "4":
            view_domain_list("list-exclude-user.txt", "Exclude List (User)")
        elif choice == "5":
            add_domain_to_list("list-exclude-user.txt", "Exclude List")
        elif choice == "6":
            remove_domain_from_list("list-exclude-user.txt", "Exclude List")
        elif choice == "0":
            break

def view_logs():
    clear_screen()
    console.print("\n[yellow]System Status Logs[/yellow]\n")
    
    status = service_logic.get_status_info()
    
    log_table = Table(box=box.ROUNDED)
    log_table.add_column("Component", style="cyan")
    log_table.add_column("Status", style="white")
    
    log_table.add_row("Service", status['service_status'])
    log_table.add_row("WinDivert", status['windivert_status'])
    log_table.add_row("Process", "Running" if status['process_running'] else "Stopped")
    log_table.add_row("Binaries", "OK" if status['exe_found'] and status['sys_found'] else "Missing")
    log_table.add_row("Game Filter", status['game_filter']['mode'])
    log_table.add_row("IPSet", status['ipset_mode'])
    
    console.print(log_table)
    console.print()
    console.print("Press Enter to continue...")
    input()

def main():
    while True:
        try:
            print_menu()
            
            choice = Prompt.ask("[yellow]Select option[/yellow]", default="0")
            
            if choice == "0":
                clear_screen()
                console.print("\n[cyan]Thank you for using EliBoost![/cyan]\n")
                break
            elif choice == "1":
                install_service()
            elif choice == "2":
                remove_service()
            elif choice == "3":
                check_status()
            elif choice == "4":
                show_configuration()
            elif choice == "5":
                set_game_filter()
            elif choice == "6":
                set_ipset_mode()
            elif choice == "7":
                update_ipset()
            elif choice == "8":
                update_hosts()
            elif choice == "9":
                check_updates()
            elif choice.upper() == "A":
                run_diagnostics()
            elif choice.upper() == "T":
                run_tests()
            elif choice.upper() == "L":
                view_logs()
            elif choice.upper() == "D":
                manage_domain_lists()
        except KeyboardInterrupt:
            break
        except Exception as e:
            console.print(f"\n[red]Error: {e}[/red]")
            console.print("Press Enter to continue...")
            try:
                input()
            except:
                break

if __name__ == "__main__":
    try:
        main()
    finally:
        console.print()