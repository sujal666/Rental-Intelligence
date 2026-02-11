import pandas as pd

from rental_intel.model.encoding import LocalityTargetEncoder


def test_target_encoder_oof_and_unknown() -> None:
    x = pd.Series(["A", "B", "A", "C", "B", "C", "C"])
    y = pd.Series([10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0])

    enc = LocalityTargetEncoder(smoothing=5.0, n_splits=3, random_state=123)
    oof = enc.fit_transform(x, y)

    assert oof.shape == (len(x),)
    art = enc.artifact()
    assert isinstance(art.mapping, dict)
    assert "A" in art.mapping

    transformed = enc.transform(pd.Series(["A", "UNKNOWN"]))
    assert transformed.shape == (2,)
    assert transformed[1] == art.global_mean

