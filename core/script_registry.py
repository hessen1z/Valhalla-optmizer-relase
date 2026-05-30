from core.path_manager import PATHS
import os

SCRIPTS = {
    "8gb_ram": "8GB Ram.reg",
    "16gb_ram": "16GB Ram.reg",
    "32gb_ram": "32GB Ram.reg",
    "boost": "boost.ps1",
    "checkup_fix": "checkup_full.bat",
    "dccontrol": "dcontrol.py",
    "disable_notifications": "disable_notifications.ps1",
    "disable_widgets": "disable_widgets.ps1",
    "dpc_isr_cmd": "dpc_isr.cmd",
    "dpc_isr_latency": "DPC-ISR lat.reg",
    "dscleaner": "dscleaner.bat",
    "ethernet_usb_optimizer": "ethernet_usb_optimizer.bat",
    "gamemode_off": "gamemode_off.ps1",
    "gamemode_on": "gamemode_on.ps1",
    "gaming_optimizer": "GamingOptimizer.ps1",
    "gpu_cpu_cleaner": "gpu cpu win cleaner.ps1",
    "hdd_gui": "hdd_gui.ps1",
    "hdd_optimize": "hdd_optimize.ps1",
    "kernel": "Kernel.reg",
    "kernel_tweaks": "kernel_tweaks.cmd",
    "lowest_qu24": "LOWEST QU 24 hex.reg",
    "main_gaming_service": "mainGamingServicesOptimizer.ps1",
    "maxpower": "maxpowerplane.cmd",
    "mega_cleaner": "mega cleaner.ps1",
    "menu": "menu.ps1",
    "moon": "moon.ps1",
    "network_gui": "network_gui.ps1",
    "nfcleaner": "nfcleaner.bat",
    "ram_8gb": "ram_8gb.cmd",
    "ram_16gb": "ram_16gb.cmd",
    "ram_32gb": "ram_32gb.cmd",
    "ram_custom": "ram_custom.ps1",
    "regy": "Regy.reg",
    "restore_backup_cleaner": "restore backup cleaaner.ps1",
    "restore_default_power": "Restore Default power throttling.ps1",
    "restore_all": "restore_all.ps1",
    "restore_colors": "RestoreColors.ps1",
    "run_ps1": "run.ps1.bat",
    "run_gaming_optimizer": "RunGamingOptimizer.cmd",
    "sscleaner": "sscleaner.bat",
    "ssd_optimize": "ssd_optimize.ps1",
    "super_optimize": "super optimize.ps1",
    "sv_valhalla": "sv valhalla.ps1",
    "taskbar_cleanup": "taskbar_cleanup.ps1",
    "third_dpc": "ThrdDpcDi.reg",
    "threaddpc": "threaddpc.cmd",
    "turnoff_power": "Turn OFF Power Throttling.ps1",
    "val_cleaner": "VAL_cleaner.bat",
    "valcleaner": "valcleaner.bat",
    "valhalla_background_repair": "VALHALLA_Background_Repair.ps1",
    "valhalla_extra_gaming": "VALHALLA_Extra_Gaming_Tweaks.ps1",
    "master_optimizer": "VALHALLA_Master_Optimizer.ps1",
    "valhalla_network_gui": "VALHALLA_Network_GUI.ps1",
    "valhalla_network_tweaks": "VALHALLA networkGaming Tweaks.ps1",
    "vrr_toggle": "vrr_toggle.bat",
    "wifi_optimizer": "wifi_optimizer.bat",
    "win10": "win 10.ps1",
    "win_backup_restore": "win backup_restore point cleaner.cmd",
    "win32_priority": "win32_priority.cmd",
    "wsval_tweaks": "wsval_tweaks.ps1",
    "cpu_boost": "../assets/assistant/Responsiveness.reg"
}

def _normalize(text: str) -> str:
    text = str(text).lower().strip()
    text = os.path.basename(text)
    text = os.path.splitext(text)[0]
    text = text.replace("-", "_")
    text = text.replace(" ", "_")
    text = text.replace("__", "_")
    return text

# ---------- BUILD ALIAS MAP ----------
ALIASES = {}
for key, file in SCRIPTS.items():
    ALIASES[_normalize(key)] = key
    ALIASES[_normalize(file)] = key

# ---------- MANUAL EXTRA ALIASES (FP5) ----------
ALIASES["gpu_cpu_win_cleaner"] = "gpu_cpu_cleaner"
ALIASES["responsiveness"] = "cpu_boost"
ALIASES["responsiveness_reg"] = "cpu_boost"
ALIASES["rungamingoptimizer"] = "run_gaming_optimizer"
ALIASES["valgaming"] = "gaming_optimizer"
ALIASES["networkgaming"] = "valhalla_network_tweaks"
ALIASES["powerthrottlingoff"] = "turnoff_power"
ALIASES["custom"] = "ram_custom"
ALIASES["custom_reg"] = "ram_custom"
ALIASES["8gb"] = "8gb_ram"
ALIASES["16gb"] = "16gb_ram"
ALIASES["32gb"] = "32gb_ram"
ALIASES["nf_cleaner"] = "nfcleaner"
ALIASES["win10_optimize"] = "win10"
ALIASES["mega_cleaner"] = "mega_cleaner"
ALIASES["megacleaner"] = "mega_cleaner"

# ---------- AUTO DISCOVER UNKNOWN FILES ----------
for root, dirs, files in os.walk(PATHS.scripts_dir):
    for f in files:
        norm = _normalize(f)
        if norm not in ALIASES:
            dynamic_key = norm
            rel_path = os.path.relpath(os.path.join(root, f), PATHS.scripts_dir)
            SCRIPTS[dynamic_key] = rel_path
            ALIASES[norm] = dynamic_key

# ---------- SEARCH POOL FOR FUZZY MATCH (FP1) ----------
SEARCH_POOL = {}
for key, rel in SCRIPTS.items():
    norm_key = _normalize(key)
    norm_file = _normalize(rel)
    SEARCH_POOL[norm_key] = key
    SEARCH_POOL[norm_file] = key

# from core.logger import log
# log(f"Registry loaded {len(SCRIPTS)} scripts with {len(ALIASES)} aliases")


def get_script(name: str):
    file = SCRIPTS.get(name)
    if not file:
        raise ValueError(f"Unknown script key: {name}")

    full = os.path.normpath(os.path.join(PATHS.scripts_dir, file))

    if not os.path.exists(full):
        alt = os.path.normpath(os.path.join(PATHS.base_dir, file))
        if os.path.exists(alt):
            full = alt
        else:
            raise FileNotFoundError(full)

    return full

# ---------- TOKENIZER FOR FUZZY MATCH (FP2) ----------
def _tokenize(text: str):
    return set(_normalize(text).split("_"))

# ---------- SUPER RESOLVE (FP3) ----------
def resolve_script(input_value: str):
    raw = str(input_value)
    norm = _normalize(raw)
    
    # 1. direct alias
    key = ALIASES.get(norm)
    if key:
        return get_script(key), key
        
    # 2. direct search pool
    key = SEARCH_POOL.get(norm)
    if key:
        ALIASES[norm] = key
        return get_script(key), key
        
    # 3. fuzzy token compare
    incoming = _tokenize(norm)
    best_key = None
    best_score = 0
    for candidate_norm, candidate_key in SEARCH_POOL.items():
        cand_tokens = _tokenize(candidate_norm)
        score = len(incoming & cand_tokens)
        if score > best_score:
            best_score = score
            best_key = candidate_key
            
    if best_key and best_score >= 1:
        ALIASES[norm] = best_key
        # from core.logger import log
        # log(f"FUZZY RESOLVE {input_value} -> {best_key}")
        return get_script(best_key), best_key
        
    # 4. real existing path fallback
    if os.path.exists(raw):
        return raw, norm
        
    from core.logger import log
    log(f"REGISTRY MISS -> {input_value}", "WARN")
    raise ValueError(f"Unregistered script path: {input_value}")
