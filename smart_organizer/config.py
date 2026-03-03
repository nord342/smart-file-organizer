"""Load and validate YAML config files."""

from pathlib import Path

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


def load_config(config_path: Path) -> dict:
    """Parse a YAML config file and return its contents as a dict."""
    if not YAML_AVAILABLE:
        raise RuntimeError(
            "PyYAML is required for config file support. "
            "Install it with: pip install pyyaml"
        )
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(config_path) as f:
        data = yaml.safe_load(f)
    return data or {}
