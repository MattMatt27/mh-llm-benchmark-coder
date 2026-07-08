"""Configuration loading for the benchmark coding harness."""

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from dotenv import load_dotenv


@dataclass
class ModelConfig:
    name: str
    provider: str  # "anthropic" or "google"
    model_id: str
    temperature: float = 0.0
    max_tokens: int = 4096
    api_key: str | None = None      # Explicit key, or None to use env var
    api_key_env: str | None = None   # Env var name to read key from


@dataclass
class WebVerificationConfig:
    enabled: bool = False
    search_api_key_env: str = "SEARCH_API_KEY"


@dataclass
class HarnessConfig:
    models: list[ModelConfig] = field(default_factory=list)
    papers_dir: Path = Path("./papers")
    data_dictionary_path: Path = Path("./references/data_dictionary.md")
    inclusion_criteria_path: Path | None = None
    input_csv: Path | None = None
    outputs_dir: Path = Path("./outputs")
    repeats: int = 3
    web_verification: WebVerificationConfig = field(
        default_factory=WebVerificationConfig
    )


def load_config(path: str = "config.yaml") -> HarnessConfig:
    """Load configuration from a YAML file."""
    # Load .env from the same directory as the config file
    config_path = Path(path)
    load_dotenv(config_path.parent / ".env")
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    models = []
    for m in raw.get("models", []):
        # Resolve API key: explicit value > env var name > provider default
        api_key = m.get("api_key")
        api_key_env = m.get("api_key_env")
        if not api_key and api_key_env:
            api_key = os.environ.get(api_key_env)
        models.append(ModelConfig(
            name=m["name"],
            provider=m["provider"],
            model_id=m["model_id"],
            temperature=m.get("temperature", 0.0),
            max_tokens=m.get("max_tokens", 4096),
            api_key=api_key,
            api_key_env=api_key_env,
        ))

    paths = raw.get("paths", {})
    batch = raw.get("batch", {})
    web_cfg = raw.get("web_verification", {})

    inclusion_criteria = paths.get("inclusion_criteria")
    input_csv = paths.get("input_csv")

    return HarnessConfig(
        models=models,
        papers_dir=Path(paths.get("papers_dir", "./papers")),
        data_dictionary_path=Path(
            paths.get("data_dictionary", "./references/data_dictionary.md")
        ),
        inclusion_criteria_path=Path(inclusion_criteria) if inclusion_criteria else None,
        input_csv=Path(input_csv) if input_csv else None,
        outputs_dir=Path(paths.get("outputs_dir", "./outputs")),
        repeats=batch.get("repeats", 3),
        web_verification=WebVerificationConfig(
            enabled=web_cfg.get("enabled", False),
            search_api_key_env=web_cfg.get("search_api_key_env", "SEARCH_API_KEY"),
        ),
    )
