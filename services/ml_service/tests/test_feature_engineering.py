from rental_intel.feature_engineering import normalize_house_type


def test_normalize_house_type_basic() -> None:
    assert normalize_house_type("2 BHK Flat for Rent in Powai") == "Flat"
    assert normalize_house_type("1 BHK House for Rent") == "House"
    assert normalize_house_type("Studio Apartment for Rent") == "Studio"
    assert normalize_house_type("") == "Other"

