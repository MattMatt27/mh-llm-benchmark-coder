"""JSONL transcript logging for reproducibility."""

import json
from datetime import datetime, timezone
from pathlib import Path

from .providers.base import Response


class TranscriptLogger:
    """Logs every API call as a JSONL entry for full reproducibility."""

    def __init__(self, output_path: Path):
        self.path = output_path
        self.turn_counter = 0

    def log_metadata(self, metadata: dict):
        """Log run metadata as the first entry."""
        entry = {"type": "metadata", **metadata}
        self._write(entry)

    def log_turn(
        self,
        phase: str,
        turn_type: str,
        cluster_num: int | None,
        prompt: str,
        response: Response,
        system_hash: str,
    ):
        """Log one API round-trip."""
        self.turn_counter += 1
        entry = {
            "type": "turn",
            "turn": self.turn_counter,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "phase": phase,
            "turn_type": turn_type,
            "cluster": cluster_num,
            "prompt": prompt,
            "response_text": response.content,
            "tool_calls": response.tool_calls,
            "stop_reason": response.stop_reason,
            "usage": {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
                "cache_read_tokens": response.usage.cache_read_tokens,
                "cache_creation_tokens": response.usage.cache_creation_tokens,
            },
            "system_prompt_hash": system_hash,
        }
        self._write(entry)

    def log_error(self, phase: str, error: str):
        """Log an error event."""
        entry = {
            "type": "error",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "phase": phase,
            "error": error,
        }
        self._write(entry)

    def _write(self, entry: dict):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
