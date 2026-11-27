from dataclasses import dataclass
from enum import Enum
import math
from typing import Callable, Optional

class PlaceType(Enum):
    RESTAURANT = "RESTAURANT"
    GAS_STATION = "GAS_STATION"
    HOTEL = "HOTEL"
    HOSPITAL = "HOSPITAL"
    PARK = "PARK"

@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def distance_to(self, other: "Point") -> float:
        return math.hypot(self.x - other.x, self.y - other.y)

@dataclass(frozen=True)
class Place:
    id: str
    name: str
    location: Point
    type: PlaceType

@dataclass(frozen=True)
class BoundingBox:
    center: Point
    half_w: float
    half_h: float

    @property
    def x1(self) -> float:
        return self.center.x - self.half_w

    @property
    def x2(self) -> float:
        return self.center.x + self.half_w

    @property
    def y1(self) -> float:
        return self.center.y - self.half_h

    @property
    def y2(self) -> float:
        return self.center.y + self.half_h

    def contains(self, point: Point) -> bool:
        return self.x1 <= point.x <= self.x2 and self.y1 <= point.y <= self.y2

    def intersects(self, other: "BoundingBox") -> bool:
        return not (
            other.x1 > self.x2
            or other.x2 < self.x1
            or other.y1 > self.y2
            or other.y2 < self.y1
        )

class QuadNode:
    def __init__(self, boundary: BoundingBox, capacity: int = 4) -> None:
        self.boundary = boundary
        self.capacity = capacity
        self.places: list[Place] = []
        self.divided = False
        self.children: list["QuadNode"] = []

    def insert(self, place: Place) -> bool:
        if not self.boundary.contains(place.location):
            return False
        if not self.divided and len(self.places) < self.capacity:
            self.places.append(place)
            return True
        if not self.divided:
            self._subdivide()

        return any(child.insert(place) for child in self.children)

    def _subdivide(self) -> None:
        hw = self.boundary.half_w / 2.0
        hh = self.boundary.half_h / 2.0
        cx, cy = self.boundary.center.x, self.boundary.center.y
        self.children = [
            QuadNode(BoundingBox(Point(cx - hw, cy - hh), hw, hh), self.capacity),
            QuadNode(BoundingBox(Point(cx + hw, cy - hh), hw, hh), self.capacity),
            QuadNode(BoundingBox(Point(cx - hw, cy + hh), hw, hh), self.capacity),
            QuadNode(BoundingBox(Point(cx + hw, cy + hh), hw, hh), self.capacity),
        ]
        self.divided = True

        for p in self.places:
            for child in self.children:
                if child.insert(p):
                    break
        self.places.clear()

    def query(self, box: BoundingBox, found: list[Place]) -> None:
        if not self.boundary.intersects(box):
            return
        if self.divided:
            for child in self.children:
                child.query(box, found)
        else:
            for p in self.places:
                if box.contains(p.location):
                    found.append(p)

class LocationQuadTree:
    def __init__(self, center: Point, width: float, height: float, capacity: int = 4) -> None:
        self.root = QuadNode(BoundingBox(center, width / 2.0, height / 2.0), capacity)

    def add_place(self, place: Place) -> bool:
        return self.root.insert(place)

    def find_in_range(self, box: BoundingBox) -> list[Place]:
        found: list[Place] = []
        self.root.query(box, found)
        return found

    def find_nearest_neighbors(
        self,
        location: Point,
        k: int,
        predicate: Optional[Callable[[Place], bool]] = None,
    ) -> list[Place]:
        check = predicate if predicate is not None else (lambda _: True)
        candidates: list[Place] = []
        radius = 0.1

        while len(candidates) < k and radius < 10.0:
            in_box = self.find_in_range(BoundingBox(location, radius, radius))
            candidates = [p for p in in_box if check(p)]
            radius *= 2.0

        candidates.sort(key=lambda p: p.location.distance_to(location))
        return candidates[:k]

    def find_nearest_by_type(self, location: Point, place_type: PlaceType, k: int = 5) -> list[Place]:
        return self.find_nearest_neighbors(location, k, lambda p: p.type == place_type)
