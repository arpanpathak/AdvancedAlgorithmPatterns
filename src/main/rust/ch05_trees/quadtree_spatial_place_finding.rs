// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum PlaceType {
    Restaurant,
    GasStation,
    Hotel,
    Hospital,
    Park,
}

#[derive(Clone, Copy)]
pub struct Point {
    pub x: f64,
    pub y: f64,
}

impl Point {
    pub fn distance_to(self, other: Point) -> f64 {
        (self.x - other.x).hypot(self.y - other.y)
    }
}

#[derive(Clone)]
pub struct Place {
    pub id: String,
    pub name: String,
    pub location: Point,
    pub place_type: PlaceType,
}

#[derive(Clone, Copy)]
pub struct BoundingBox {
    pub center: Point,
    pub half_w: f64,
    pub half_h: f64,
}

impl BoundingBox {
    fn contains(self, p: Point) -> bool {
        p.x >= self.center.x - self.half_w
            && p.x <= self.center.x + self.half_w
            && p.y >= self.center.y - self.half_h
            && p.y <= self.center.y + self.half_h
    }

    fn intersects(self, other: BoundingBox) -> bool {
        !(other.center.x - other.half_w > self.center.x + self.half_w
            || other.center.x + other.half_w < self.center.x - self.half_w
            || other.center.y - other.half_h > self.center.y + self.half_h
            || other.center.y + other.half_h < self.center.y - self.half_h)
    }
}

struct QuadNode {
    boundary: BoundingBox,
    places: Vec<Place>,
    children: Option<[NodeIndex; 4]>,
}

pub struct LocationQuadTree {
    nodes: Vec<QuadNode>,
    capacity: usize,
}

impl LocationQuadTree {
    pub fn new(center: Point, width: f64, height: f64, capacity: usize) -> Self {
        let root = QuadNode {
            boundary: BoundingBox {
                center,
                half_w: width / 2.0,
                half_h: height / 2.0,
            },
            places: Vec::with_capacity(capacity),
            children: None,
        };
        Self {
            nodes: vec![root],
            capacity,
        }
    }

    pub fn add_place(&mut self, place: Place) -> bool {
        self.insert(0, place)
    }

    fn insert(&mut self, idx: NodeIndex, place: Place) -> bool {
        if !self.nodes[idx].boundary.contains(place.location) {
            return false;
        }

        if self.nodes[idx].children.is_none() && self.nodes[idx].places.len() < self.capacity {
            self.nodes[idx].places.push(place);
            return true;
        }

        if self.nodes[idx].children.is_none() {
            self.subdivide(idx);
        }

        let Some(children) = self.nodes[idx].children else {
            return false;
        };

        for child in children {
            if self.insert(child, place.clone()) {
                return true;
            }
        }

        false
    }

    fn subdivide(&mut self, idx: NodeIndex) {
        let b = self.nodes[idx].boundary;
        let hw = b.half_w / 2.0;
        let hh = b.half_h / 2.0;
        let offsets = [(-hw, -hh), (hw, -hh), (-hw, hh), (hw, hh)];

        let base = self.nodes.len();

        for (dx, dy) in offsets {
            self.nodes.push(QuadNode {
                boundary: BoundingBox {
                    center: Point {
                        x: b.center.x + dx,
                        y: b.center.y + dy,
                    },
                    half_w: hw,
                    half_h: hh,
                },
                places: Vec::with_capacity(self.capacity),
                children: None,
            });
        }

        let children = [base, base + 1, base + 2, base + 3];
        self.nodes[idx].children = Some(children);

        let existing = std::mem::take(&mut self.nodes[idx].places);

        for place in existing {
            for child in children {
                if self.insert(child, place.clone()) {
                    break;
                }
            }
        }
    }

    pub fn find_in_range(&self, range: BoundingBox) -> Vec<Place> {
        let mut found = Vec::new();
        self.query(0, range, &mut found);
        found
    }

    fn query(&self, idx: NodeIndex, range: BoundingBox, found: &mut Vec<Place>) {
        let node = &self.nodes[idx];
        if !node.boundary.intersects(range) {
            return;
        }

        if let Some(children) = node.children {
            for child in children {
                self.query(child, range, found);
            }
        } else {
            for place in &node.places {
                if range.contains(place.location) {
                    found.push(place.clone());
                }
            }
        }
    }

    pub fn find_nearest_neighbors<F>(&self, location: Point, k: usize, filter: F) -> Vec<Place>
    where
        F: Fn(&Place) -> bool,
    {
        let mut candidates = Vec::new();
        let mut radius = 0.1_f64;

        while candidates.len() < k && radius < 10.0 {
            let range = BoundingBox {
                center: location,
                half_w: radius,
                half_h: radius,
            };
            candidates = self
                .find_in_range(range)
                .into_iter()
                .filter(|p| filter(p))
                .collect();
            radius *= 2.0;
        }

        candidates.sort_by(|a, b| {
            let da = a.location.distance_to(location);
            let db = b.location.distance_to(location);
            da.total_cmp(&db)
        });
        candidates.truncate(k);
        candidates
    }

    pub fn find_nearest_by_type(
        &self,
        location: Point,
        place_type: PlaceType,
        k: usize,
    ) -> Vec<Place> {
        self.find_nearest_neighbors(location, k, |p| p.place_type == place_type)
    }
}
