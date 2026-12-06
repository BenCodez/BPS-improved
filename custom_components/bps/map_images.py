"""Private floor-plan image paths and restart-safe legacy migration."""

import hashlib
import logging
import os
from pathlib import Path
import shutil
import tempfile

_LOGGER = logging.getLogger(__name__)

PRIVATE_MAPS_DIR = "bps_maps"
MAP_IMAGE_EXTS = {
    ".png", ".jpg", ".jpeg", ".jfif", ".jpe", ".gif", ".webp", ".bmp", ".svg", ".avif",
}


def private_maps_dir(hass) -> Path:
    """Return the non-public config directory for floor-plan images."""
    return Path(hass.config.path(PRIVATE_MAPS_DIR))


def _image_name(name) -> bool:
    return (
        isinstance(name, str) and bool(name) and not name.startswith(".")
        and not any(char in name for char in ("/", "\\", "\x00"))
        and Path(name).suffix.lower() in MAP_IMAGE_EXTS
    )


def map_image_path(directory, name) -> Path | None:
    """Return a single regular image path, or a safe as-yet unused path."""
    directory = Path(directory)
    if not _image_name(name) or directory.is_symlink():
        return None
    path = directory / name
    if path.is_symlink() or (path.exists() and not path.is_file()):
        return None
    return path


def _digest(path: Path) -> bytes:
    with path.open("rb") as image:
        return hashlib.file_digest(image, "sha256").digest()


def _sync_directory(directory: Path) -> None:
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _publish_copy(source: Path, destination: Path, expected: bytes) -> None:
    # Stage on the destination filesystem, including when the public folder
    # is on another mount. A failed copy must never look like a real map.
    with tempfile.NamedTemporaryFile(dir=destination.parent, prefix=".bps-map-", delete=False) as writer:
        staged = Path(writer.name)
        try:
            with source.open("rb") as reader:
                shutil.copyfileobj(reader, writer)
            writer.flush()
            os.fsync(writer.fileno())
            if _digest(staged) != expected:
                raise OSError("Staged BPS map did not verify")
            # Publish a complete file without overwriting a concurrent arrival.
            try:
                os.link(staged, destination)
            except FileExistsError:
                if destination.is_symlink() or _digest(destination) != expected:
                    raise
            _sync_directory(destination.parent)
        finally:
            staged.unlink(missing_ok=True)


def _archive_dir(private: Path) -> Path:
    archive = private / ".legacy-conflicts"
    archive.mkdir(mode=0o700, exist_ok=True)
    if archive.is_symlink() or not archive.is_dir():
        raise OSError("BPS conflict directory must be a real directory")
    _sync_directory(private)
    return archive


def migrate_public_images(legacy: Path, private: Path) -> None:
    """Copy complete legacy images privately, then retire the verified originals.

    A differing same-name private image remains authoritative. The former
    public image is preserved as a digest-named file in a private conflict
    directory and is not advertised as another floor.
    """
    if private.is_symlink():
        raise OSError("BPS private map directory must not be a symbolic link")
    existed = private.is_dir()
    private.mkdir(mode=0o700, exist_ok=True)
    if not existed:
        _sync_directory(private.parent)
    if not legacy.is_dir():
        return
    if legacy.is_symlink() or private.samefile(legacy):
        raise OSError("BPS legacy map directory is symbolic or aliases private storage")
    for source in sorted(legacy.iterdir()):
        if source.is_symlink() or not source.is_file() or not _image_name(source.name):
            continue
        try:
            expected = _digest(source)
            destination = private / source.name
            collision = destination.is_symlink() or (
                destination.exists() and (not destination.is_file() or _digest(destination) != expected)
            )
            if collision:
                destination = _archive_dir(private) / (expected.hex() + source.suffix.lower())
            if destination.is_symlink():
                raise OSError("BPS migration destination is a symbolic link")
            if not destination.exists():
                _publish_copy(source, destination, expected)
            if _digest(destination) != expected or _digest(source) != expected:
                raise OSError("BPS map changed before migration could be verified")
            # A prior run might have finished publishing but not cleanup.
            _sync_directory(destination.parent)
            source.unlink()
            if collision:
                _LOGGER.warning(
                    "Preserved legacy BPS map %s as %s because its private filename was already occupied",
                    source.name, destination,
                )
        except OSError as err:
            _LOGGER.warning("Could not retire legacy BPS map %s; leaving it for retry: %s", source.name, err)
