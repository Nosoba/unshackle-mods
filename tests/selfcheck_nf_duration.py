"""Self-check for NF._title_duration (duration/estimated-size feature)."""

from types import SimpleNamespace

from unshackle.services.NF import NF

CASES = [
    # markers in ms beat credits offset in s
    ({"skipMarkers": {"intro": {"end": 1_500_000}}, "creditsOffset": 1400}, 1500),
    # multiple markers -> largest end
    ({"skipMarkers": {"a": {"end": 900_000}, "b": {"end": 1_800_000}}}, 1800),
    # credits offset only (seconds, float)
    ({"creditsOffset": 1420.5}, 1420),
    # nothing usable -> None
    ({}, None),
    # creditsOffset 0 -> 0 -> None
    ({"creditsOffset": 0}, None),
    # skipMarkers missing/None
    ({"skipMarkers": None}, None),
    # non-dict title.data
    ("garbage", None),
]

for data, expected in CASES:
    got = NF._title_duration(SimpleNamespace(data=data))
    assert got == expected, f"data={data!r}: got {got!r}, want {expected!r}"

print("selfcheck_nf_duration: OK")
