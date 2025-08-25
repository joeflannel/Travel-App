from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta, datetime


@dataclass
class ScheduleResult:
	new_ease_factor: float
	new_repetitions: int
	new_interval_days: int
	new_due_date: date


def clamp(value: float, minimum: float, maximum: float) -> float:
	return max(minimum, min(value, maximum))


def sm2_schedule(
	current_ease_factor: float,
	current_repetitions: int,
	current_interval_days: int,
	quality: int,
) -> ScheduleResult:
	"""
	Compute the next review schedule using the SM-2 algorithm.

	Quality: 0..5
	"""
	quality = int(quality)
	if quality < 0 or quality > 5:
		raise ValueError("quality must be between 0 and 5 inclusive")

	# Update ease factor
	new_ease_factor = current_ease_factor + (
		0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
	)
	new_ease_factor = clamp(new_ease_factor, 1.3, 3.0)

	if quality < 3:
		new_repetitions = 0
		new_interval_days = 1
	else:
		new_repetitions = current_repetitions + 1
		if new_repetitions == 1:
			new_interval_days = 1
		elif new_repetitions == 2:
			new_interval_days = 6
		else:
			new_interval_days = int(round(current_interval_days * new_ease_factor))

	new_due_date = datetime.utcnow().date() + timedelta(days=new_interval_days)

	return ScheduleResult(
		new_ease_factor=new_ease_factor,
		new_repetitions=new_repetitions,
		new_interval_days=new_interval_days,
		new_due_date=new_due_date,
	)


