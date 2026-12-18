"""Log what pip installs."""

import functools

import _devlog


def logged(install):
    """Wrap pip's own function, so that each run leaves a record of what it really installed."""

    @functools.wraps(install)
    def wrapper(*args, **kwargs):
        done = install(*args, **kwargs)
        _devlog.write("install", names=sorted(item.name for item in done), **_devlog.origin("add"))
        return done

    return wrapper
