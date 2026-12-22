from raven.ops.remote_path import looks_remote


def test_classification():
    for path in ["docs/sub:v1", " tmp/a:b ", "C:/a", "https://host:a", ":bad", "file"]:
        assert not looks_remote(path)
    for path in ["host:file", "user@host:/a", "scp://node/a", "sftp://node/a"]:
        assert looks_remote(path)
