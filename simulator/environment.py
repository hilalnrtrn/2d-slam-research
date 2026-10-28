"""Simple 2D world geometry made from finite line segments."""

from dataclasses import dataclass, field

Point = tuple[float, float]
Segment = tuple[Point, Point]
Rectangle = tuple[float, float, float, float]


@dataclass
class Environment:
	"""Walls are ray-cast geometry; rectangles are also filled when plotted."""

	walls: list[Segment] = field(default_factory=list)
	rectangles: list[Rectangle] = field(default_factory=list)
	name: str = "2D environment"

	def add_wall(self, start: Point, end: Point) -> None:
		if start == end:
			raise ValueError("A wall must have non-zero length")
		self.walls.append((start, end))

	def add_rectangle(self, xmin: float, ymin: float, xmax: float, ymax: float) -> None:
		if xmin >= xmax or ymin >= ymax:
			raise ValueError("Rectangle limits must have positive width and height")
		self.rectangles.append((xmin, ymin, xmax, ymax))
		corners = [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]
		for index in range(4):
			self.add_wall(corners[index], corners[(index + 1) % 4])

	def add_boundary(self, xmin: float, ymin: float, xmax: float, ymax: float) -> None:
		corners = [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]
		for index in range(4):
			self.add_wall(corners[index], corners[(index + 1) % 4])