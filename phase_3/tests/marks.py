"""Read the points of a line in a chart."""
import numpy as np
from matplotlib.lines import Line2D


def read_points(line: Line2D) -> list[list[float]]:
    points: list[list[float]] = np.asarray(line.get_xydata()).tolist()
    return points
