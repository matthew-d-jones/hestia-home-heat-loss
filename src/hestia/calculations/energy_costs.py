import pandas as pd

DESIGN_GROUND_TEMPERATURE = 10.0
WATTS_TO_KILOWATTS = 0.001


def calculate_required_total_kwh(
    temperature_data: pd.DataFrame,
    air_loss_coefficient: float,
    ground_loss_coefficient: float,
    min_day_temperature: float,
    min_night_temperature: float,
    heating_system_efficiency: float,
) -> float:
    temperatures = temperature_data["temperature"].astype(float)
    timestamps = pd.DatetimeIndex(temperatures.index)
    minute_of_day = (
        timestamps.hour * 60
        + timestamps.minute
        + timestamps.second / 60
        + timestamps.microsecond / 60_000_000
    )
    is_daytime = (minute_of_day > 6 * 60) & (minute_of_day < 22 * 60)
    target_temperatures = pd.Series(
        min_night_temperature,
        index=timestamps,
        dtype="float64",
    ).where(~is_daytime, min_day_temperature)

    delta_t_air = target_temperatures - temperatures
    heat_loss = (
        delta_t_air * air_loss_coefficient
        + (target_temperatures - DESIGN_GROUND_TEMPERATURE) * ground_loss_coefficient
    ).where(delta_t_air > 0.0, 0.0)
    return float(heat_loss.sum() * WATTS_TO_KILOWATTS / heating_system_efficiency)


def calculate_average_yearly_cost(
    temperature_data: pd.DataFrame,
    air_loss_coefficient: float,
    ground_loss_coefficient: float,
    min_day_temperature: float,
    min_night_temperature: float,
    heating_system_efficiency: float,
    cost_per_kwh: float,
) -> float:
    if not isinstance(temperature_data.index, pd.DatetimeIndex):
        raise TypeError("Historical temperature data must have a datetime index.")

    annual_costs = []
    for _, yearly_temperature_data in temperature_data.groupby(
        temperature_data.index.year
    ):
        annual_kwh = calculate_required_total_kwh(
            yearly_temperature_data,
            air_loss_coefficient,
            ground_loss_coefficient,
            min_day_temperature,
            min_night_temperature,
            heating_system_efficiency,
        )
        annual_costs.append(annual_kwh * cost_per_kwh / 100)

    if not annual_costs:
        raise ValueError("Historical temperature data contains no yearly records.")
    return sum(annual_costs) / len(annual_costs)


def calculate_payback_time_years(
    cost_gbp: float,
    annual_savings_gbp: float,
) -> float | None:
    """Calculate simple payback time in years from upfront cost and annual savings."""
    if cost_gbp < 0:
        raise ValueError("Improvement cost cannot be negative.")
    if cost_gbp == 0:
        return 0.0
    if annual_savings_gbp <= 0:
        return None
    return cost_gbp / annual_savings_gbp
