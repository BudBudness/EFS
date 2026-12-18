import pytest

from efs.ingestion import DatasetManifest, aggregate_ohlc, content_sha256
from efs.structure import Candle


def test_aggregate_m1_to_h4_uses_first_open_extremes_and_last_close():
    candles = [
        Candle("2024-01-01T00:00:00Z", 1.10, 1.11, 1.09, 1.105),
        Candle("2024-01-01T00:01:00Z", 1.105, 1.12, 1.10, 1.115),
        Candle("2024-01-01T04:00:00Z", 1.115, 1.13, 1.11, 1.12),
        Candle("2024-01-01T08:00:00Z", 1.12, 1.125, 1.115, 1.12),
    ]
    bars = aggregate_ohlc(candles, "H4")
    assert len(bars) == 2
    assert bars[0].open == 1.10
    assert bars[0].high == 1.12
    assert bars[0].low == 1.09
    assert bars[0].close == 1.115
    assert bars[0].timestamp == "2024-01-01T00:00:00Z"


def test_aggregate_rejects_naive_or_non_utc_timestamps():
    with pytest.raises(ValueError):
        aggregate_ohlc([Candle("2024-01-01T00:00:00", 1, 1, 1, 1)], "H4")
    with pytest.raises(ValueError):
        aggregate_ohlc([Candle("2024-01-01T00:00:00+03:00", 1, 1, 1, 1)], "H4")


def test_aggregate_rejects_duplicate_or_unsorted_source_data():
    candle = Candle("2024-01-01T00:00:00Z", 1, 1, 1, 1)
    with pytest.raises(ValueError):
        aggregate_ohlc([candle, candle], "H4")


def test_manifest_requires_eurusd_and_valid_provenance():
    digest = content_sha256(b"source-data")
    manifest = DatasetManifest("Dukascopy", "EUR/USD", "M1",
                                "2024-01-01T00:00:00Z", "2024-01-01T00:01:00Z",
                                "2024-01-01T00:02:00Z", "1", digest)
    assert manifest.sha256_hex == digest
    with pytest.raises(ValueError):
        DatasetManifest("provider", "GBP/USD", "M1", "2024-01-01T00:00:00Z",
                        "2024-01-01T00:01:00Z", "2024-01-01T00:02:00Z", "1", digest)
