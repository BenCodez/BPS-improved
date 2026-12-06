"""Functional migration tests with disposable maps, not a live HA path."""

import asyncio

import bps
from bps import map_images
from conftest import make_hass


def _dirs(tmp_path):
    legacy = tmp_path / "www" / "bps_maps"
    legacy.mkdir(parents=True)
    return legacy, tmp_path / "bps_maps"


def test_migration_preserves_map_bytes_and_does_not_touch_other_data(tmp_path):
    legacy, private = _dirs(tmp_path)
    image = legacy / "Main floor.JPEG"
    image.write_bytes(b"floor")
    metadata = legacy / "bpsdata.txt"
    metadata.write_text("{}")

    map_images.migrate_public_images(legacy, private)
    map_images.migrate_public_images(legacy, private)

    assert not image.exists()
    assert (private / image.name).read_bytes() == b"floor"
    assert metadata.read_text() == "{}"
    assert bps.BPSMapsListAPI._list_map_files(private) == [image.name]


def test_same_bytes_retry_does_not_duplicate_image(tmp_path):
    legacy, private = _dirs(tmp_path)
    private.mkdir()
    (legacy / "Floor.png").write_bytes(b"same")
    (private / "Floor.png").write_bytes(b"same")
    map_images.migrate_public_images(legacy, private)
    assert not (legacy / "Floor.png").exists()
    assert list(private.iterdir()) == [private / "Floor.png"]


def test_different_existing_map_kept_and_legacy_saved_privately(tmp_path):
    legacy, private = _dirs(tmp_path)
    private.mkdir()
    (legacy / "Floor.png").write_bytes(b"old")
    (private / "Floor.png").write_bytes(b"current")
    map_images.migrate_public_images(legacy, private)

    assert not (legacy / "Floor.png").exists()
    assert (private / "Floor.png").read_bytes() == b"current"
    assert [p.read_bytes() for p in (private / ".legacy-conflicts").iterdir()] == [b"old"]
    assert bps.BPSMapsListAPI._list_map_files(private) == ["Floor.png"]


def test_copy_interruption_leaves_original_and_retry_succeeds(tmp_path, monkeypatch):
    legacy, private = _dirs(tmp_path)
    image = legacy / "Floor.png"
    image.write_bytes(b"complete image")
    real_copy = map_images.shutil.copyfileobj

    def interrupted(reader, writer):
        writer.write(reader.read(4))
        raise OSError("simulated interruption")

    monkeypatch.setattr(map_images.shutil, "copyfileobj", interrupted)
    map_images.migrate_public_images(legacy, private)
    assert image.read_bytes() == b"complete image"
    assert list(private.iterdir()) == []

    monkeypatch.setattr(map_images.shutil, "copyfileobj", real_copy)
    map_images.migrate_public_images(legacy, private)
    assert not image.exists()
    assert (private / image.name).read_bytes() == b"complete image"


def test_cleanup_interruption_keeps_both_verified_copies_until_retry(tmp_path, monkeypatch):
    legacy, private = _dirs(tmp_path)
    image = legacy / "Floor.png"
    image.write_bytes(b"complete image")
    real_unlink = type(image).unlink

    def fail_original_only(path, *args, **kwargs):
        if path == image:
            raise OSError("simulated cleanup interruption")
        return real_unlink(path, *args, **kwargs)

    monkeypatch.setattr(type(image), "unlink", fail_original_only)
    map_images.migrate_public_images(legacy, private)
    assert image.read_bytes() == (private / image.name).read_bytes() == b"complete image"

    monkeypatch.setattr(type(image), "unlink", real_unlink)
    map_images.migrate_public_images(legacy, private)
    assert not image.exists()
    assert (private / image.name).read_bytes() == b"complete image"


def test_private_route_returns_verified_image_and_caching_headers(tmp_path, monkeypatch):
    hass = make_hass(tmp_path)
    private = map_images.private_maps_dir(hass)
    private.mkdir()
    image = private / "Main floor.png"
    image.write_bytes(b"image")
    monkeypatch.setattr(bps.web, "FileResponse", lambda path, headers: (path, headers))
    request = type("Request", (), {"app": {"hass": hass}})()

    # HA handles authorization before entering the view. The fake runtime
    # checks the view contract, not the live middleware.
    assert bps.BPSMapImageAPI.requires_auth is True
    path, headers = asyncio.run(bps.BPSMapImageAPI().get(request, image.name))
    assert path.read_bytes() == b"image"
    assert headers["Cache-Control"] == "private, no-store"
    assert "sandbox" in headers["Content-Security-Policy"]
    absent = asyncio.run(bps.BPSMapImageAPI().get(request, "Unused.png"))
    assert absent.status == 404
