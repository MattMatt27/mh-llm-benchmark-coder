"""Multi-turn coding workflow orchestration.

Implements the 6-phase benchmark coding workflow:
1. Extract paper text
2. Load data dictionary and build system prompt
3. Web verification (optional)
4. Systematic coding (9 clusters, one turn each)
5. Validation with fix attempt
6. Format and save output
"""

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .config import HarnessConfig
from .prompts import (
    CLUSTER_DEFINITIONS,
    build_cluster_prompt,
    build_cluster_schema,
    build_inclusion_assessment_prompt,
    build_system_sections,
    build_validation_fix_prompt,
    build_web_verification_prompt,
)
from .providers.base import BaseProvider, Message, Response
from .transcript import TranscriptLogger
from .verification import VERIFICATION_TOOLS, execute_verification_tool

# Add project root to path so we can import scripts
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))


class CodingWorkflow:
    """Orchestrates the full coding workflow for one paper."""

    def __init__(
        self,
        provider: BaseProvider,
        config: HarnessConfig,
        paper_path: Path,
        output_dir: Path,
        benchmark_name: str = "",
        prepopulated_fields: dict | None = None,
    ):
        self.provider = provider
        self.config = config
        self.paper_path = paper_path
        self.output_dir = output_dir
        self.benchmark_name = benchmark_name
        self.prepopulated_fields = prepopulated_fields or {}
        self.messages: list[Message] = []
        self.coded_fields: dict = {}
        self.external_sources: list[str] = []
        self.transcript = TranscriptLogger(output_dir / "transcript.jsonl")
        self.system = None
        self.system_hash = ""
        self.total_usage = {
            "input_tokens": 0,
            "output_tokens": 0,
            "cache_read_tokens": 0,
            "cache_creation_tokens": 0,
        }

    def run(self) -> dict:
        """Execute the full 6-phase workflow. Returns the coding result."""
        start_time = datetime.now(timezone.utc)

        # Phase 1: Extract paper text
        print(f"  Phase 1: Extracting text from {self.paper_path.name}...")
        paper_text = self._extract_paper()

        # Phase 2: Load data dictionary and build system prompt
        print("  Phase 2: Loading data dictionary...")
        data_dict = self.config.data_dictionary_path.read_text(encoding="utf-8")
        inclusion_criteria = ""
        if (
            hasattr(self.config, "inclusion_criteria_path")
            and self.config.inclusion_criteria_path
            and self.config.inclusion_criteria_path.exists()
        ):
            inclusion_criteria = self.config.inclusion_criteria_path.read_text(
                encoding="utf-8"
            )
        system_sections = build_system_sections(
            data_dict,
            paper_text,
            benchmark_name=self.benchmark_name,
            inclusion_criteria=inclusion_criteria,
        )

        # Inject prepopulated fields
        if self.prepopulated_fields:
            for field_name, value in self.prepopulated_fields.items():
                self.coded_fields[field_name] = {
                    "value": value,
                    "evidence": [],
                    "confidence": "high",
                    "notes": "Prepopulated from input CSV.",
                    "source": "prepopulated",
                }
        self.system = self.provider.format_system_with_cache(system_sections)
        self.system_hash = hashlib.sha256(
            json.dumps(
                [s["text"][:200] for s in system_sections]
            ).encode()
        ).hexdigest()[:16]

        # Set up Gemini context cache if available
        if hasattr(self.provider, "create_cache"):
            full_system = "\n\n".join(s["text"] for s in system_sections)
            self.provider.create_cache(full_system)

        # Log run metadata
        self.transcript.log_metadata({
            "paper": self.paper_path.name,
            "model": self.provider.model_id,
            "system_hash": self.system_hash,
            "start_time": start_time.isoformat(),
            "config": {
                "temperature": self.provider.temperature
                if hasattr(self.provider, "temperature")
                else 0,
                "max_tokens": self.provider.max_tokens
                if hasattr(self.provider, "max_tokens")
                else 4096,
                "web_verification": self.config.web_verification.enabled,
            },
        })

        # Phase 3: Web verification
        if self.config.web_verification.enabled:
            print("  Phase 3: Web verification...")
            self._phase_web_verification()
        else:
            print("  Phase 3: Web verification (skipped)")

        # Phase 3.5: Inclusion criteria assessment
        if inclusion_criteria:
            print("  Phase 3.5: Inclusion criteria assessment...")
            self._phase_inclusion_assessment()
        else:
            print("  Phase 3.5: Inclusion assessment (skipped, no criteria)")

        # Phase 4: Systematic coding
        for cluster_num in range(1, 10):
            cluster_name = CLUSTER_DEFINITIONS[cluster_num]["name"]
            print(
                f"  Phase 4: Coding Cluster {cluster_num}/9 "
                f"({cluster_name})..."
            )
            self._phase_code_cluster(cluster_num)

        # Phase 5: Validation
        print("  Phase 5: Validating...")
        self._phase_validate()

        # Phase 6: Format output
        print("  Phase 6: Formatting output...")
        result = self._phase_format_output(start_time)

        # Cleanup Gemini cache if applicable
        if hasattr(self.provider, "delete_cache"):
            self.provider.delete_cache()

        print(
            f"  Done. Tokens: {self.total_usage['input_tokens']} in / "
            f"{self.total_usage['output_tokens']} out / "
            f"{self.total_usage['cache_read_tokens']} cached"
        )
        return result

    def _extract_paper(self) -> str:
        """Phase 1: Extract text from PDF."""
        from scripts.extract_paper import (
            assess_extraction_quality,
            extract_with_pdfplumber,
            extract_with_pdftotext,
            extract_with_pypdf,
        )

        text = None
        for extractor in [
            extract_with_pdfplumber,
            extract_with_pypdf,
            extract_with_pdftotext,
        ]:
            try:
                text = extractor(str(self.paper_path))
                if text and assess_extraction_quality(text) > 0.5:
                    break
                text = None
            except Exception:
                continue

        if not text:
            raise RuntimeError(
                f"Could not extract readable text from {self.paper_path}"
            )
        return text

    @staticmethod
    def _strip_markdown_fences(text: str) -> str:
        """Strip markdown code fences from a response, returning raw JSON."""
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            json_lines = []
            in_block = False
            for line in lines:
                if line.startswith("```") and not in_block:
                    in_block = True
                    continue
                elif line.startswith("```") and in_block:
                    break
                elif in_block:
                    json_lines.append(line)
            if json_lines:
                return "\n".join(json_lines)
        return text

    def _phase_inclusion_assessment(self):
        """Phase 3.5: Assess whether the benchmark meets inclusion criteria."""
        prompt = build_inclusion_assessment_prompt(self.benchmark_name)
        self.messages.append(Message(role="user", content=prompt))

        response = self.provider.send(
            system=self.system,
            messages=self.messages,
        )
        self._track_usage(response)
        self.transcript.log_turn(
            phase="inclusion_assessment",
            turn_type="inclusion_assessment",
            cluster_num=None,
            prompt=prompt,
            response=response,
            system_hash=self.system_hash,
        )
        self.messages.append(
            Message(role="assistant", content=response.content)
        )

        raw = self._strip_markdown_fences(response.content)
        try:
            assessment = json.loads(raw)
            self.coded_fields.update(assessment)
            result = assessment.get("challenges_inclusion", {}).get("value", "")
            if result == "challenges_criteria":
                notes = assessment.get("challenges_inclusion", {}).get("notes", "")
                print(f"    ⚠ Model challenges inclusion: {notes[:100]}...")
        except json.JSONDecodeError:
            self.transcript.log_error(
                "inclusion_assessment",
                f"Failed to parse JSON response: {response.content[:500]}",
            )

    def _track_usage(self, response: Response):
        """Accumulate token usage from a response."""
        self.total_usage["input_tokens"] += response.usage.input_tokens
        self.total_usage["output_tokens"] += response.usage.output_tokens
        self.total_usage["cache_read_tokens"] += response.usage.cache_read_tokens
        self.total_usage[
            "cache_creation_tokens"
        ] += response.usage.cache_creation_tokens

    def _phase_web_verification(self):
        """Phase 3: Structured web verification with tool use."""
        prompt = build_web_verification_prompt()
        self.messages.append(Message(role="user", content=prompt))

        max_tool_rounds = 5
        for _ in range(max_tool_rounds):
            response = self.provider.send(
                system=self.system,
                messages=self.messages,
                tools=VERIFICATION_TOOLS,
            )
            self._track_usage(response)
            self.transcript.log_turn(
                phase="web_verification",
                turn_type="web_verification",
                cluster_num=None,
                prompt=prompt if self.transcript.turn_counter == 0 else "(tool continuation)",
                response=response,
                system_hash=self.system_hash,
            )

            if response.tool_calls:
                self.messages.append(Message(
                    role="assistant",
                    content=response.content,
                    tool_calls=response.tool_calls,
                ))
                tool_results = []
                for tc in response.tool_calls:
                    result = execute_verification_tool(
                        tc["name"], tc["arguments"]
                    )
                    tool_results.append({
                        "tool_use_id": tc["id"],
                        "content": result,
                    })
                    self.external_sources.append(
                        f"{tc['name']}({json.dumps(tc['arguments'])})"
                    )
                self.messages.append(Message(
                    role="user",
                    content="",
                    tool_results=tool_results,
                ))
            else:
                self.messages.append(
                    Message(role="assistant", content=response.content)
                )
                try:
                    verification = json.loads(response.content)
                    self.external_sources.extend(
                        verification.get("sources_consulted", [])
                    )
                except (json.JSONDecodeError, TypeError):
                    pass
                break

    def _phase_code_cluster(self, cluster_num: int):
        """Phase 4: Code one cluster in one conversation turn."""
        skip_fields = set(self.prepopulated_fields.keys())
        prompt = build_cluster_prompt(cluster_num, skip_fields=skip_fields)

        if prompt is None:
            # All fields in this cluster are prepopulated
            print(f"    Cluster {cluster_num}: all fields prepopulated, skipping.")
            return
        self.messages.append(Message(role="user", content=prompt))

        response = self.provider.send(
            system=self.system,
            messages=self.messages,
        )
        self._track_usage(response)
        self.transcript.log_turn(
            phase="systematic_coding",
            turn_type="cluster_coding",
            cluster_num=cluster_num,
            prompt=prompt,
            response=response,
            system_hash=self.system_hash,
        )
        self.messages.append(
            Message(role="assistant", content=response.content)
        )

        # Parse the JSON response
        raw = self._strip_markdown_fences(response.content)
        try:
            cluster_coding = json.loads(raw)
            self.coded_fields.update(cluster_coding)
        except json.JSONDecodeError:
            self.transcript.log_error(
                f"cluster_{cluster_num}",
                f"Failed to parse JSON response: {response.content[:500]}",
            )
            # Retry once
            retry_prompt = (
                "Your previous response was not valid JSON. "
                "Please re-code the same cluster and return ONLY "
                "valid JSON with no markdown fencing or extra text."
            )
            self.messages.append(Message(role="user", content=retry_prompt))
            retry_response = self.provider.send(
                system=self.system,
                messages=self.messages,
            )
            self._track_usage(retry_response)
            self.transcript.log_turn(
                phase="systematic_coding",
                turn_type="cluster_coding_retry",
                cluster_num=cluster_num,
                prompt=retry_prompt,
                response=retry_response,
                system_hash=self.system_hash,
            )
            self.messages.append(
                Message(role="assistant", content=retry_response.content)
            )
            retry_raw = self._strip_markdown_fences(retry_response.content)
            try:
                cluster_coding = json.loads(retry_raw)
                self.coded_fields.update(cluster_coding)
            except json.JSONDecodeError:
                self.transcript.log_error(
                    f"cluster_{cluster_num}",
                    "Retry also failed to produce valid JSON. "
                    "Cluster fields will be missing.",
                )

    def _phase_validate(self):
        """Phase 5: Validate coding and attempt one fix if needed."""
        from scripts.validate_coding import validate_coding

        coding = {"coded_fields": self.coded_fields}
        issues, warnings = validate_coding(coding)

        if issues:
            print(f"    {len(issues)} errors, attempting fix...")
            fix_prompt = build_validation_fix_prompt(issues, warnings)
            self.messages.append(Message(role="user", content=fix_prompt))

            response = self.provider.send(
                system=self.system,
                messages=self.messages,
            )
            self._track_usage(response)
            self.transcript.log_turn(
                phase="validation",
                turn_type="validation_fix",
                cluster_num=None,
                prompt=fix_prompt,
                response=response,
                system_hash=self.system_hash,
            )
            self.messages.append(
                Message(role="assistant", content=response.content)
            )

            try:
                fixes = json.loads(response.content)
                for field_name, field_data in fixes.items():
                    if isinstance(field_data, dict):
                        self.coded_fields[field_name] = field_data
            except json.JSONDecodeError:
                self.transcript.log_error(
                    "validation",
                    "Could not parse validation fix response.",
                )

            # Re-validate
            coding = {"coded_fields": self.coded_fields}
            final_issues, final_warnings = validate_coding(coding)
            if final_issues:
                print(
                    f"    {len(final_issues)} errors remain after fix attempt."
                )
            else:
                print("    All errors resolved.")
        else:
            print(f"    No errors. {len(warnings)} warnings.")

    def _phase_format_output(self, start_time: datetime) -> dict:
        """Phase 6: Format and save the final output."""
        end_time = datetime.now(timezone.utc)

        # Build the output structure
        coded = self.coded_fields
        benchmark_id = ""
        benchmark_name = ""
        if "benchmark_id" in coded:
            benchmark_id = coded["benchmark_id"].get("value", "")
        if "benchmark_name" in coded:
            benchmark_name = coded["benchmark_name"].get("value", "")

        output = {
            "benchmark_id": benchmark_id,
            "benchmark_name": benchmark_name,
            "paper_file": self.paper_path.name,
            "model": self.provider.model_id,
            "coding_timestamp": end_time.isoformat(),
            "duration_seconds": (end_time - start_time).total_seconds(),
            "coded_fields": {},
            "external_sources_consulted": self.external_sources,
            "token_usage": self.total_usage,
        }

        # Pre-coding field: inclusion assessment
        if "challenges_inclusion" in coded:
            ci = coded["challenges_inclusion"]
            evidence = ci.get("evidence", [])
            if isinstance(evidence, str):
                evidence = [evidence] if evidence.strip() else []
            entry = {
                "value": ci.get("value", ""),
                "evidence": evidence,
                "confidence": ci.get("confidence", ""),
                "notes": ci.get("notes", ""),
            }
            if ci.get("source"):
                entry["source"] = ci["source"]
            output["coded_fields"]["challenges_inclusion"] = entry
        else:
            output["coded_fields"]["challenges_inclusion"] = {
                "value": "",
                "evidence": [],
                "confidence": "",
                "notes": "MISSING - not coded",
            }

        # All fields in cluster order
        for cluster_num in range(1, 10):
            for field_name in CLUSTER_DEFINITIONS[cluster_num]["fields"]:
                if field_name in coded:
                    evidence = coded[field_name].get("evidence", [])
                    if isinstance(evidence, str):
                        evidence = [evidence] if evidence.strip() else []
                    entry = {
                        "value": coded[field_name].get("value", ""),
                        "evidence": evidence,
                        "confidence": coded[field_name].get("confidence", ""),
                        "notes": coded[field_name].get("notes", ""),
                    }
                    if coded[field_name].get("source"):
                        entry["source"] = coded[field_name]["source"]
                    output["coded_fields"][field_name] = entry
                else:
                    output["coded_fields"][field_name] = {
                        "value": "",
                        "evidence": [],
                        "confidence": "",
                        "notes": "MISSING - not coded",
                    }

        # Summary stats
        all_fields = []
        for cluster in CLUSTER_DEFINITIONS.values():
            all_fields.extend(cluster["fields"])
        total = len(all_fields)
        coded_count = sum(
            1
            for f in all_fields
            if output["coded_fields"].get(f, {}).get("value")
        )
        high = sum(
            1
            for f in all_fields
            if output["coded_fields"].get(f, {}).get("confidence") == "high"
        )
        med = sum(
            1
            for f in all_fields
            if output["coded_fields"].get(f, {}).get("confidence") == "medium"
        )
        low = sum(
            1
            for f in all_fields
            if output["coded_fields"].get(f, {}).get("confidence") == "low"
        )
        output["summary"] = {
            "total_fields": total,
            "fields_coded": coded_count,
            "confidence_high": high,
            "confidence_medium": med,
            "confidence_low": low,
            "completeness_pct": round(100 * coded_count / total, 1)
            if total
            else 0,
        }

        # Save coding JSON
        coding_path = self.output_dir / "coding.json"
        with open(coding_path, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

        # Save metadata
        meta_path = self.output_dir / "metadata.json"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "paper": self.paper_path.name,
                    "model": self.provider.model_id,
                    "start_time": start_time.isoformat(),
                    "end_time": end_time.isoformat(),
                    "duration_seconds": output["duration_seconds"],
                    "token_usage": self.total_usage,
                    "system_hash": self.system_hash,
                    "completeness_pct": output["summary"]["completeness_pct"],
                },
                f,
                indent=2,
            )

        return output
