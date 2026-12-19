from app.models import AreaUnit

AREA_TO_SQFT: dict[AreaUnit, float] = {
    AreaUnit.SQ_FT: 1.0,
    AreaUnit.SQ_M: 10.7639,
    AreaUnit.ACRE: 43560.0,
    AreaUnit.HECTARE: 107639.1,
    AreaUnit.GUNTHA: 1089.0,
    AreaUnit.CENT: 435.6,
}


def convert_to_sqft(area_value: float, area_unit: AreaUnit) -> float:
    if area_value <= 0:
        raise ValueError("area_value must be greater than 0")
    factor = AREA_TO_SQFT.get(area_unit)
    if factor is None:
        raise ValueError(f"Unsupported area unit: {area_unit}")
    return round(area_value * factor, 4)