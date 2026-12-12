import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import time

import pandas as pd

DESIGN_GROUND_TEMPERATURE = 10.0
WATTS_TO_KILOWATTS = 0.001


@dataclass(frozen=True)
class ThermostatRange:
    start_time: time
    end_time: time
    temperature: float
    include_start: bool = True


TimeRange = ThermostatRange
TemperatureRange = ThermostatRange


def _time_to_minutes(value: time) -> int:
    if not isinstance(value, time):
        raise TypeError("Thermostat range start and end values must be time values.")
    minutes = value.hour * 60 + value.minute
    if value.second or value.microsecond:
        raise ValueError("Thermostat range boundaries must use whole-minute precision.")
    return (
        1440 if value.hour == 0 and value.minute == 0 and value != time.min else minutes
    )


def _normalise_range(value: object) -> ThermostatRange:
    include_start = True
    if isinstance(value, ThermostatRange):
        start = value.start_time
        end = value.end_time
        temperature = value.temperature
        include_start = value.include_start
    elif isinstance(value, Mapping):
        start = value.get("start_time", value.get("start"))
        end = value.get("end_time", value.get("end"))
        temperature = value.get("temperature", value.get("temp"))
    elif isinstance(value, (tuple, list)) and len(value) == 3:
        start, end, temperature = value
        include_start = True
    else:
        raise ValueError(
            "Each thermostat range must provide a start time, end time, and temperature."
        )

    if not isinstance(start, time) or not isinstance(end, time):
        raise TypeError("Thermostat range start and end values must be time values.")
    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
        raise TypeError("Thermostat range temperatures must be numbers.")
    temperature = float(temperature)
    if not math.isfinite(temperature):
        raise ValueError("Thermostat range temperatures must be finite.")
    return ThermostatRange(start, end, temperature, include_start)


def validate_thermostat_ranges(
    temperature_ranges: Iterable[object],
) -> tuple[ThermostatRange, ...]:
    ranges = tuple(_normalise_range(value) for value in temperature_ranges)
    if not ranges:
        raise ValueError("At least one thermostat time range is required.")

    segments: list[tuple[int, int, float]] = []
    for range_value in ranges:
        start = _time_to_minutes(range_value.start_time)
        end = _time_to_minutes(range_value.end_time)

        # Midnight at the end of a range means the end of the day.
        if end == 0:
            end = 1440
        if start == end:
            raise ValueError("Thermostat time ranges must have non-zero duration.")
        if start > end:
            segments.extend(
                (
                    (start, 1440, range_value.temperature),
                    (0, end, range_value.temperature),
                )
            )
        else:
            segments.append((start, end, range_value.temperature))

    segments.sort(key=lambda segment: (segment[0], segment[1]))
    previous_end = 0
    for start, end, _ in segments:
        if start > previous_end:
            raise ValueError("Thermostat time ranges must contiguously cover 24 hours.")
        if start < previous_end:
            raise ValueError("Thermostat time ranges must not overlap.")
        previous_end = end
    if previous_end != 1440:
        raise ValueError("Thermostat time ranges must contiguously cover 24 hours.")
    return ranges


validate_time_ranges = validate_thermostat_ranges


def _resolve_temperature_ranges(
    temperature_ranges: Iterable[object] | None,
    min_day_temperature: float | None,
    min_night_temperature: float | None,
) -> tuple[ThermostatRange, ...]:
    if temperature_ranges is not None:
        return validate_thermostat_ranges(temperature_ranges)
    if min_day_temperature is None or min_night_temperature is None:
        raise ValueError(
            "Thermostat time ranges or day/night temperatures are required."
        )
    return validate_thermostat_ranges(
        (
            ThermostatRange(time(0, 0), time(6, 0), float(min_night_temperature)),
            ThermostatRange(
                time(6, 0),
                time(22, 0),
                float(min_day_temperature),
                include_start=False,
            ),
            ThermostatRange(time(22, 0), time(0, 0), float(min_night_temperature)),
        )
    )


def calculate_required_total_kwh(
    temperature_data: pd.DataFrame,
    air_loss_coefficient: float,
    ground_loss_coefficient: float,
    min_day_temperature: float | Iterable[object] | None = None,
    min_night_temperature: float | None = None,
    heating_system_efficiency: float | None = None,
    *,
    temperature_ranges: Iterable[object] | None = None,
    time_ranges: Iterable[object] | None = None,
    thermostat_ranges: Iterable[object] | None = None,
) -> float:
    supplied_ranges = (
        temperature_ranges
        if temperature_ranges is not None
        else time_ranges
        if time_ranges is not None
        else thermostat_ranges
    )
    if supplied_ranges is None and not isinstance(min_day_temperature, (int, float)):
        supplied_ranges = min_day_temperature
        if isinstance(min_night_temperature, (int, float)):
            heating_system_efficiency = float(min_night_temperature)
        min_day_temperature = None
        min_night_temperature = None

    if heating_system_efficiency is None:
        raise ValueError("Heating system efficiency is required.")
    if heating_system_efficiency <= 0:
        raise ValueError("Heating system efficiency must be greater than zero.")

    ranges = _resolve_temperature_ranges(
        supplied_ranges,
        (
            float(min_day_temperature)
            if isinstance(min_day_temperature, (int, float))
            else None
        ),
        (
            float(min_night_temperature)
            if isinstance(min_night_temperature, (int, float))
            else None
        ),
    )
    temperatures = temperature_data["temperature"].astype(float)
    timestamps = pd.DatetimeIndex(temperatures.index)
    minute_of_day = (
        timestamps.hour * 60
        + timestamps.minute
        + timestamps.second / 60
        + timestamps.microsecond / 60_000_000
    )
    target_temperatures = pd.Series(
        float(ranges[0].temperature),
        index=timestamps,
        dtype="float64",
    )
    for range_value in ranges:
        start = _time_to_minutes(range_value.start_time)
        end = _time_to_minutes(range_value.end_time)
        if end == 0:
            end = 1440
        if start < end:
            if range_value.include_start:
                in_range = (minute_of_day >= start) & (minute_of_day < end)
            else:
                in_range = (minute_of_day > start) & (minute_of_day < end)
        else:
            in_range = (minute_of_day >= start) | (minute_of_day < end)
        target_temperatures.loc[in_range] = range_value.temperature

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
    min_day_temperature: float | Iterable[object] | None = None,
    min_night_temperature: float | None = None,
    heating_system_efficiency: float | None = None,
    cost_per_kwh: float | None = None,
    *,
    temperature_ranges: Iterable[object] | None = None,
    time_ranges: Iterable[object] | None = None,
    thermostat_ranges: Iterable[object] | None = None,
) -> float:
    supplied_ranges = (
        temperature_ranges
        if temperature_ranges is not None
        else time_ranges
        if time_ranges is not None
        else thermostat_ranges
    )
    if supplied_ranges is None and not isinstance(min_day_temperature, (int, float)):
        supplied_ranges = min_day_temperature
        positional_cost = (
            float(heating_system_efficiency)
            if isinstance(heating_system_efficiency, (int, float))
            else None
        )
        if isinstance(min_night_temperature, (int, float)):
            heating_system_efficiency = float(min_night_temperature)
        if positional_cost is not None:
            cost_per_kwh = positional_cost
        min_day_temperature = None
        min_night_temperature = None

    if heating_system_efficiency is None:
        raise ValueError("Heating system efficiency is required.")
    if cost_per_kwh is None:
        raise ValueError("Cost per kWh is required.")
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
            min_day_temperature=min_day_temperature,
            min_night_temperature=min_night_temperature,
            heating_system_efficiency=heating_system_efficiency,
            temperature_ranges=supplied_ranges,
            time_ranges=time_ranges,
            thermostat_ranges=thermostat_ranges,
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
