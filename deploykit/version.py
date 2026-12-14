"""Version information for deploykit CLI."""

__version__ = "0.1.0"


def get_version_info() -> dict[str, str]:
    """Return version metadata for the CLI --version flag."""
    import platform
    import sys

    return {
        "deploykit": __version__,
        "python": sys.version.split()[0],
        "platform": platform.platform(),
    }
