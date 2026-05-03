import os
import sys

VERSION = "1.0.0"

SERVICE_NAME = "zapret"
DISPLAY_NAME = "EliBoost DPI Bypass"
SERVICE_DESCRIPTION = "EliBoost DPI bypass service for Discord and YouTube"

BASE_DIR = ""

def get_base_dir():
    global BASE_DIR
    if not BASE_DIR:
        if getattr(sys, 'frozen', False):
            # PyInstaller bundle: use directory of the executable
            BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
        else:
            BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    return BASE_DIR

MODE = "FAKE TLS AUTO ALT"

AVAILABLE_MODES = [
    "general",
    "FAKE TLS AUTO",
    "FAKE TLS AUTO ALT",
    "FAKE TLS AUTO ALT2",
    "FAKE TLS AUTO ALT3",
    "SIMPLE FAKE",
    "SIMPLE FAKE ALT",
    "SIMPLE FAKE ALT2",
    "ALT",
    "ALT2",
    "ALT3",
    "ALT4",
    "ALT5",
    "ALT6",
    "ALT7",
    "ALT8",
    "ALT9",
    "ALT10",
    "ALT11",
]

SNI = "www.google.com"
HOST = ""

GAME_FILTER = {
    "enabled": True,
    "mode": "all",
    "port_range": "1024-65535",
}

IPSET = {
    "mode": "loaded",
    "exclude_user": [],
}

GITHUB_REPO = "YOUR_USERNAME/zapret-discord-youtube"

VERSION_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/.service/version.txt"
IPSET_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/.service/ipset-service.txt"
HOSTS_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/.service/hosts"
RELEASE_PAGE = f"https://github.com/{GITHUB_REPO}/releases/latest"

AUTO_UPDATE = True
UPDATE_CHECK_INTERVAL = 24

BIN_PATH = ""
LISTS_PATH = ""

_state = {
    "game_filter_mode": "all",
    "check_updates_enabled": True,
}

def get_bin_path():
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, "bin") + "\\"
    return get_base_dir() + "\\bin\\"

def get_lists_path():
    global LISTS_PATH
    if not LISTS_PATH:
        LISTS_PATH = get_base_dir() + "\\lists\\"
    return LISTS_PATH

def get_bin_path_from_mode():
    return get_bin_path()

def get_game_filter_mode():
    return _state["game_filter_mode"]

def set_game_filter_mode(mode):
    valid_modes = ["all", "tcp", "udp", "off"]
    if mode in valid_modes:
        _state["game_filter_mode"] = mode
        return True
    return False

def is_check_updates_enabled():
    return _state["check_updates_enabled"]

def set_check_updates_enabled(enabled):
    _state["check_updates_enabled"] = bool(enabled)

def save_state():
    settings_dir = os.path.join(get_base_dir(), ".config")
    if not os.path.exists(settings_dir):
        os.makedirs(settings_dir)
    import json
    state_file = os.path.join(settings_dir, "state.json")
    with open(state_file, 'w') as f:
        json.dump(_state, f)

def load_state():
    state_file = os.path.join(get_base_dir(), ".config", "state.json")
    if os.path.exists(state_file):
        try:
            import json
            with open(state_file, 'r') as f:
                loaded = json.load(f)
                _state.update(loaded)
        except:
            pass

load_state()

MODES = {
    "general": {
        "desc": "Basic general bypass",
        "windows": [
            "--wf-tcp=80,443,2053,2083,2087,2096,8443",
            "--wf-udp=443,19294-19344,50000-50100",
            "--filter-udp=443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=3 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
        ],
    },
    "FAKE TLS AUTO": {
        "desc": "FAKE TLS with automatic optimization",
        "windows": [
            "--wf-tcp=80,443,2053,2083,2087,2096,8443,%GameFilterTCP% --wf-udp=443,19294-19344,50000-50100,%GameFilterUDP%",
            "--filter-udp=443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=11 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-udp=19294-19344,50000-50100 --filter-l7=discord,stun --dpi-desync=fake --dpi-desync-fake-discord={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-fake-stun={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-repeats=6",
            "--filter-tcp=2053,2083,2087,2096,8443 --hostlist-domains=discord.media --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}}",
            "--filter-tcp=443 --hostlist={{lists}}list-google.txt --ip-id=zero --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}}",
            "--filter-tcp=80,443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=11 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-tcp=80,443,8443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-tcp=%GameFilterTCP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-any-protocol=1 --dpi-desync-cutoff=n3 --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=%GameFilterUDP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=10 --dpi-desync-any-protocol=1 --dpi-desync-fake-unknown-udp={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-cutoff=n2",
        ],
    },
    "FAKE TLS AUTO ALT": {
        "desc": "FAKE TLS AUTO with alternative settings",
        "windows": [
            "--wf-tcp=80,443,2053,2083,2087,2096,8443,%GameFilterTCP% --wf-udp=443,19294-19344,50000-50100,%GameFilterUDP%",
            "--filter-udp=443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=11 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-udp=19294-19344,50000-50100 --filter-l7=discord,stun --dpi-desync=fake --dpi-desync-fake-discord={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-fake-stun={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-repeats=6",
            "--filter-tcp=2053,2083,2087,2096,8443 --hostlist-domains=discord.media --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}}",
            "--filter-tcp=443 --hostlist={{lists}}list-google.txt --ip-id=zero --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}}",
            "--filter-tcp=80,443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=11 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-tcp=80,443,8443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-tcp=%GameFilterTCP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-any-protocol=1 --dpi-desync-cutoff=n3 --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=%GameFilterUDP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=10 --dpi-desync-any-protocol=1 --dpi-desync-fake-unknown-udp={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-cutoff=n2",
        ],
    },
    "FAKE TLS AUTO ALT2": {
        "desc": "FAKE TLS AUTO ALT variant 2",
        "windows": [
            "--wf-tcp=80,443,2053,2083,2087,2096,8443,%GameFilterTCP% --wf-udp=443,19294-19344,50000-50100,%GameFilterUDP%",
            "--filter-udp=443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=11 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-udp=19294-19344,50000-50100 --filter-l7=discord,stun --dpi-desync=fake --dpi-desync-fake-discord={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-fake-stun={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-repeats=6",
            "--filter-tcp=2053,2083,2087,2096,8443 --hostlist-domains=discord.media --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}}",
            "--filter-tcp=443 --hostlist={{lists}}list-google.txt --ip-id=zero --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}}",
            "--filter-tcp=80,443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=11 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-tcp=80,443,8443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-tcp=%GameFilterTCP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-any-protocol=1 --dpi-desync-cutoff=n3 --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=%GameFilterUDP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=10 --dpi-desync-any-protocol=1 --dpi-desync-fake-unknown-udp={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-cutoff=n2",
        ],
    },
    "FAKE TLS AUTO ALT3": {
        "desc": "FAKE TLS AUTO ALT variant 3",
        "windows": [
            "--wf-tcp=80,443,2053,2083,2087,2096,8443,%GameFilterTCP% --wf-udp=443,19294-19344,50000-50100,%GameFilterUDP%",
            "--filter-udp=443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=11 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-udp=19294-19344,50000-50100 --filter-l7=discord,stun --dpi-desync=fake --dpi-desync-fake-discord={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-fake-stun={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-repeats=6",
            "--filter-tcp=2053,2083,2087,2096,8443 --hostlist-domains=discord.media --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}}",
            "--filter-tcp=443 --hostlist={{lists}}list-google.txt --ip-id=zero --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}}",
            "--filter-tcp=80,443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=11 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-tcp=80,443,8443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-tcp=%GameFilterTCP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-any-protocol=1 --dpi-desync-cutoff=n3 --dpi-desync-split-pos=1 --dpi-desync-fooling=badseq --dpi-desync-badseq-increment=2 --dpi-desync-repeats=8 --dpi-desync-fake-tls-mod=rnd,dupsid,sni={{sni}} --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=%GameFilterUDP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=10 --dpi-desync-any-protocol=1 --dpi-desync-fake-unknown-udp={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-cutoff=n2",
        ],
    },
    "SIMPLE FAKE": {
        "desc": "Simple fake bypass",
        "windows": [
            "--wf-tcp=80,443,%GameFilterTCP% --wf-udp=443,%GameFilterUDP%",
            "--filter-tcp=80 --dpi-desync=fake --dpi-desync-repeats=3",
            "--filter-tcp=443 --dpi-desync=fake --dpi-desync-repeats=3",
            "--filter-udp=443 --dpi-desync=fake --dpi-desync-repeats=3",
            "--filter-tcp=%GameFilterTCP% --ipset={{lists}}ipset-all.txt --dpi-desync=fake,fakedsplit --dpi-desync-repeats=3",
            "--filter-udp=%GameFilterUDP% --ipset={{lists}}ipset-all.txt --dpi-desync=fake --dpi-desync-repeats=3",
        ],
    },
    "SIMPLE FAKE ALT": {
        "desc": "Simple fake with alternative settings",
        "windows": [
            "--wf-tcp=80,443,%GameFilterTCP% --wf-udp=443,%GameFilterUDP%",
            "--filter-tcp=80 --dpi-desync=fake --dpi-desync-repeats=4 --dpi-desync-fooling=ts",
            "--filter-tcp=443 --dpi-desync=fake --dpi-desync-repeats=4 --dpi-desync-fooling=ts",
            "--filter-udp=443 --dpi-desync=fake --dpi-desync-repeats=4",
            "--filter-tcp=%GameFilterTCP% --ipset={{lists}}ipset-all.txt --dpi-desync=fake,fakedsplit --dpi-desync-repeats=4 --dpi-desync-fooling=ts",
            "--filter-udp=%GameFilterUDP% --ipset={{lists}}ipset-all.txt --dpi-desync=fake --dpi-desync-repeats=4",
        ],
    },
    "SIMPLE FAKE ALT2": {
        "desc": "Simple fake ALT variant 2",
        "windows": [
            "--wf-tcp=80,443,%GameFilterTCP% --wf-udp=443,%GameFilterUDP%",
            "--filter-tcp=80 --dpi-desync=fake --dpi-desync-repeats=5 --dpi-desync-fooling=md5sig",
            "--filter-tcp=443 --dpi-desync=fake --dpi-desync-repeats=5 --dpi-desync-fooling=md5sig",
            "--filter-udp=443 --dpi-desync=fake --dpi-desync-repeats=5",
            "--filter-tcp=%GameFilterTCP% --ipset={{lists}}ipset-all.txt --dpi-desync=fake,fakedsplit --dpi-desync-repeats=5 --dpi-desync-fooling=md5sig",
            "--filter-udp=%GameFilterUDP% --ipset={{lists}}ipset-all.txt --dpi-desync=fake --dpi-desync-repeats=5",
        ],
    },
    "ALT": {
        "desc": "Alternative bypass mode",
        "windows": [
            "--wf-tcp=80,443,2053,2083,2087,2096,8443,%GameFilterTCP% --wf-udp=443,19294-19344,50000-50100,%GameFilterUDP%",
            "--filter-udp=443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=6 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-udp=19294-19344,50000-50100 --filter-l7=discord,stun --dpi-desync=fake --dpi-desync-fake-discord={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-fake-stun={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-repeats=6",
            "--filter-tcp=2053,2083,2087,2096,8443 --hostlist-domains=discord.media --dpi-desync=fake,fakedsplit --dpi-desync-repeats=6 --dpi-desync-fooling=ts --dpi-desync-fakedsplit-pattern=0x00 --dpi-desync-fake-tls={{bin}}tls_clienthello_www_google_com.bin",
            "--filter-tcp=443 --hostlist={{lists}}list-google.txt --ip-id=zero --dpi-desync=fake,fakedsplit --dpi-desync-repeats=6 --dpi-desync-fooling=ts --dpi-desync-fakedsplit-pattern=0x00 --dpi-desync-fake-tls={{bin}}tls_clienthello_www_google_com.bin",
            "--filter-tcp=80,443 --hostlist={{lists}}list-general.txt --hostlist={{lists}}list-general-user.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-repeats=6 --dpi-desync-fooling=ts --dpi-desync-fakedsplit-pattern=0x00 --dpi-desync-fake-tls={{bin}}stun.bin --dpi-desync-fake-tls={{bin}}tls_clienthello_www_google_com.bin --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=6 --dpi-desync-fake-quic={{bin}}quic_initial_www_google_com.bin",
            "--filter-tcp=80,443,8443 --ipset={{lists}}ipset-all.txt --hostlist-exclude={{lists}}list-exclude.txt --hostlist-exclude={{lists}}list-exclude-user.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-repeats=6 --dpi-desync-fooling=ts --dpi-desync-fakedsplit-pattern=0x00 --dpi-desync-fake-tls={{bin}}stun.bin --dpi-desync-fake-tls={{bin}}tls_clienthello_www_google_com.bin --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-tcp=%GameFilterTCP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake,fakedsplit --dpi-desync-repeats=6 --dpi-desync-any-protocol=1 --dpi-desync-cutoff=n4 --dpi-desync-fooling=ts --dpi-desync-fakedsplit-pattern=0x00 --dpi-desync-fake-tls={{bin}}stun.bin --dpi-desync-fake-tls={{bin}}tls_clienthello_www_google_com.bin --dpi-desync-fake-http={{bin}}tls_clienthello_max_ru.bin",
            "--filter-udp=%GameFilterUDP% --ipset={{lists}}ipset-all.txt --ipset-exclude={{lists}}ipset-exclude.txt --ipset-exclude={{lists}}ipset-exclude-user.txt --dpi-desync=fake --dpi-desync-repeats=12 --dpi-desync-any-protocol=1 --dpi-desync-fake-unknown-udp={{bin}}quic_initial_dbankcloud_ru.bin --dpi-desync-cutoff=n3",
        ],
    },
}

for i in range(2, 12):
    MODES[f"ALT{i}"] = MODES["ALT"].copy()
    MODES[f"ALT{i}"]["desc"] = f"ALT variant {i}"

def get_mode_config(mode_name):
    return MODES.get(mode_name)

def build_winws_args(mode_name, game_filter_tcp, game_filter_udp):
    mode = get_mode_config(mode_name)
    if not mode:
        return ""
    
    bin_path = get_bin_path().replace('\\', '\\\\')
    lists_path = get_lists_path().replace('\\', '\\\\')
    
    args = []
    for i, rule in enumerate(mode["windows"]):
        rule = rule.replace("{{bin}}", bin_path)
        rule = rule.replace("{{lists}}", lists_path)
        rule = rule.replace("{{sni}}", SNI)
        rule = rule.replace("%GameFilterTCP%", game_filter_tcp)
        rule = rule.replace("%GameFilterUDP%", game_filter_udp)
        
        if i > 0:
            rule = "--new " + rule
        args.append(rule)
    
    return " ".join(args)