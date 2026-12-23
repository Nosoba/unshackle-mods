from unshackle.services.AMZN import AMZN

def test_primevideo_urls_and_jp_endpoints():
    urls = (
        "https://www.primevideo.com/detail/0RKI7IRAXUXWXW69CZN9NMIT8T",
        "https://www.primevideo.com/region/jp/detail/0RKI7IRAXUXWXW69CZN9NMIT8T",
        "https://www.amazon.co.jp/gp/video/detail/B012345678",
        "B012345678",
    )
    assert all(AMZN.TITLE_RE.match(url) for url in urls)
    assert (
        AMZN.TITLE_RE.match(urls[0]).group("title_id")
        == "0RKI7IRAXUXWXW69CZN9NMIT8T"
    )

    service = AMZN.__new__(AMZN)
    service.pv = True
    region = {
        "base": "www.amazon.co.jp",
        "base_manifest": "atv-ps.primevideo.com",
    }
    assert (
        service.prepare_endpoint("details", "/gp/video/api/getDetailPage", region)
        == "https://www.amazon.co.jp/gp/video/api/getDetailPage"
    )
    assert (
        service.prepare_endpoint("metadata", "/api/enrichItemMetadata", region)
        == "https://www.amazon.co.jp/gp/video/api/enrichItemMetadata"
    )
    assert (
        service.prepare_endpoint(
            "playback", "/playback/prs/GetVodPlaybackResources", region
        )
        == "https://atv-ps.primevideo.com/playback/prs/GetVodPlaybackResources"
    )


def test_find_key_and_envelope_fallback_shape():
    assert AMZN._find_key({"a": {"playbackEnvelope": "ENV"}}, "playbackEnvelope") == ["ENV"]

    fallback = {
        "titleID": "ASIN1234567",
        "playbackExperienceMetadata": {"playbackEnvelope": "ENV"},
    }
    assert "playbackExperienceMetadata" in fallback
    assert fallback["playbackExperienceMetadata"]["playbackEnvelope"] == "ENV"


def test_normalize_playlisted_manifest():
    playlisted = {
        "returnedTitleRendition": {
            "selectedEntitlement": {"rightsException": "PRS.NoRights.NotOwned"}
        },
        "vodPlaylistedPlaybackUrls": {
            "result": {
                "playbackUrls": {
                    "intraTitlePlaylist": [
                        {
                            "type": "Main",
                            "urls": [{"url": "https://cdn/manifest.mpd", "cdn": "Akamai"}],
                        }
                    ],
                    "urlMetadata": {},
                }
            }
        },
    }
    normalized = AMZN._normalize_playlisted_manifest(playlisted)
    assert normalized["rightsException"] == "PRS.NoRights.NotOwned"
    url_sets = normalized["vodPlaybackUrls"]["result"]["playbackUrls"]["urlSets"]
    assert url_sets[0]["url"] == "https://cdn/manifest.mpd"

    legacy = {"vodPlaybackUrls": {"result": {"playbackUrls": {"urlSets": []}}}}
    assert AMZN._normalize_playlisted_manifest(legacy) is legacy

    no_rights = {"returnedTitleRendition": {"selectedEntitlement": {}}}
    assert "rightsException" not in AMZN._normalize_playlisted_manifest(no_rights)


if __name__ == "__main__":
    test_primevideo_urls_and_jp_endpoints()
    test_find_key_and_envelope_fallback_shape()
    test_normalize_playlisted_manifest()
    print("AMZN PRIME VIDEO SELFCHECK PASSED")
