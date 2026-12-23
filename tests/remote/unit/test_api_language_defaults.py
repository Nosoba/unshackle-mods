"""The API's language defaults must match the CLI's.

A regression guard for the mods default: dl's --lang and the API use ["orig"],
while an explicit language remains unchanged. Audio keeps an empty a_lang so it
inherits lang.

The check casts defaults without running perform_download(), which needs a
service, credentials and a network.
"""

from __future__ import annotations

from typing import Any

import pytest

from unshackle.commands.dl import dl
from unshackle.core.dl_options import DEFAULT_DOWNLOAD_PARAMS, cast_dl_params

pytestmark = pytest.mark.unit

# Params the API is expected to mirror from the CLI. a_lang is deliberately not
# here, see test_a_lang_stays_empty_on_purpose.
MIRRORED = ("lang", "v_lang", "s_lang")


def cli_default(name: str) -> list[Any]:
    """dl's click default for ``name``, normalised to a list.

    click stores a scalar default as-is (--lang is the string "orig"), while the
    param itself is a LANGUAGE_RANGE that yields a list. The API always stores the
    list form, so the scalar is wrapped before comparing.
    """
    for param in dl.cli.params:
        if getattr(param, "name", None) == name:
            value = param.default
            return list(value) if isinstance(value, (list, tuple)) else [value]
    raise AssertionError(f"dl has no --{name.replace('_', '-')} option; the API default has nothing to mirror")


@pytest.mark.parametrize("name", MIRRORED)
def test_api_default_matches_the_cli(name: str) -> None:
    assert DEFAULT_DOWNLOAD_PARAMS[name] == cli_default(name), (
        f"the API's {name} default disagrees with dl's --{name.replace('_', '-')}: "
        f"{DEFAULT_DOWNLOAD_PARAMS[name]} vs {cli_default(name)}"
    )


@pytest.mark.parametrize("name", MIRRORED)
def test_cast_preserves_the_declared_default(name: str) -> None:
    """The cast feeds ctx.params, then the dl.result() keyword splat."""
    assert cast_dl_params(dl.cli, {})[name] == DEFAULT_DOWNLOAD_PARAMS[name]


def test_default_lang_is_the_original_language() -> None:
    """The mods default selects the title's original language."""
    assert DEFAULT_DOWNLOAD_PARAMS["lang"] == ["orig"]


def test_a_lang_stays_empty_on_purpose() -> None:
    """Empty is what lets an API caller's ``lang`` reach the audio tracks.

    dl computes ``audio_languages = a_lang or lang``, so an empty a_lang cascades to
    lang. The CLI's --a-lang mods default is "best", but copying that into the API
    would make a_lang always truthy and silently stop ``lang`` from ever filtering
    audio for API callers.
    """
    assert DEFAULT_DOWNLOAD_PARAMS["a_lang"] == []
    assert cli_default("a_lang") == ["best"], "if this changed, revisit the cascade reasoning above"
