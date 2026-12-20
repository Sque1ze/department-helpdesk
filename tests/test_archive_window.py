from types import SimpleNamespace

from app import archive


def test_window_samples_after_every_rotation(monkeypatch):
    now = 0.0
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: now))
    window = archive.RecentWindow()

    for start, size in ((0, 3), (90, 6), (180, 9)):
        now = float(start)
        assert window.observe(size) is None
        assert window.observe(size) is None
        assert window.observe(size) == size
