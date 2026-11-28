def average(values):
    return sum(values) / len(values) if values else 0.0


def peak(values):
    return max(values, default=0.0)


def moving_average(values, window=5):
    if len(values) < window:
        return values

    return [
        sum(values[i - window + 1 : i + 1]) / window
        for i in range(window - 1, len(values))
    ]


def smooth_data(times, values, window=5):
    if len(values) < window:
        return times, values

    smooth_values = moving_average(values, window)
    smooth_times = times[window - 1 :]

    return smooth_times, smooth_values
