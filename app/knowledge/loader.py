from pathlib import Path
from typing import Any, Dict

import yaml


CLIENTS_DIR = Path(__file__).resolve().parent / "clients"


def load_client(client_id: str) -> Dict[str, Any]:
    """
    Load a client profile from the Knowledge Layer.
    """

    profile_path = CLIENTS_DIR / client_id / "profile.yaml"

    if not profile_path.exists():
        raise FileNotFoundError(
            f"Client profile not found: {profile_path}"
        )

    with profile_path.open("r", encoding="utf-8") as profile_file:
        client_data = yaml.safe_load(profile_file)

    if not isinstance(client_data, dict):
        raise ValueError(
            f"Client profile must contain a YAML object: {profile_path}"
        )

    return client_data