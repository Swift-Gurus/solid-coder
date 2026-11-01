"""
solid-name: ModelProfileLoader
solid-category: service
solid-spec: [SPEC-014]
solid-description: Resolves and loads a model profile, returning either a named model's configuration or the project default when no name is supplied.
"""

from __future__ import annotations

import sys
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

_HARNESS_DIR = Path(__file__).resolve().parents[3] / "testSupport/harness"
_MCP_SERVER = Path(__file__).resolve().parents[3] / "mcp-server"
_MCP_HEALTH_CONFIG = _MCP_SERVER / "health" / "config"
for _p in (_HARNESS_DIR, _MCP_SERVER, _MCP_HEALTH_CONFIG):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from llm_config import LlmConfig
from solid_coder_paths import CONFIG_DIR, CONFIG_LOCAL_TOML

from testSupport.harness.principle.interfaces import ModelProfileLoading, TomlLoading
from testSupport.harness.principle.models import ModelProfile

_SELECTED_PROFILE: ContextVar[ModelProfile | None] = ContextVar(
    "selected_live_model_profile", default=None
)


class ModelProfileLoader(ModelProfileLoading):
    """Loads a model profile's [llm] section through LlmConfig, so every field (e.g.
    timeout) is always present with production's own default when the TOML omits it —
    matching exactly how the real pre-write gate resolves its own config."""

    def __init__(
        self,
        project_root: Path,
        toml_loader: TomlLoading,
        profile_dir: Path | None = None,
    ) -> None:
        self._project_root = project_root
        self._toml_loader = toml_loader
        self._profile_dir = profile_dir or (project_root / "testSupport/harness/models")

    @classmethod
    @contextmanager
    def use_profile(cls, profile: ModelProfile):
        token = _SELECTED_PROFILE.set(profile)
        try:
            yield
        finally:
            _SELECTED_PROFILE.reset(token)

    def load(self, model_name: str | None) -> ModelProfile:
        selected = _SELECTED_PROFILE.get()
        if selected is not None:
            return selected
        if model_name is not None:
            profile_path = self._profile_dir / (model_name + ".toml")
            if not profile_path.exists():
                raise RuntimeError(f"Model profile not found: {profile_path}")
            data = self._toml_loader.load_toml(profile_path)
            llm = LlmConfig(**data.get("llm", {})).model_dump()
            return ModelProfile(
                output_dir_name=model_name,
                profile_path=profile_path,
                llm=llm,
                inference=data.get("inference", {}),
            )
        project_toml = self._project_root / CONFIG_DIR / CONFIG_LOCAL_TOML
        data = self._toml_loader.load_toml(project_toml)
        llm = LlmConfig(**data.get("llm", {})).model_dump()
        return ModelProfile(
            output_dir_name=llm["backend"],
            profile_path=project_toml if project_toml.exists() else None,
            llm=llm,
            inference=data.get("inference", {}),
        )
