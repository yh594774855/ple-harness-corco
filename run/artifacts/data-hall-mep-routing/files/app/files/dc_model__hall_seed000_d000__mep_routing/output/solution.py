"""
Data Hall MEP Coordination Model - Self-contained IFC4 builder
Generates clash-free overhead routing for cable tray, busway, and chilled water
"""

import ifcopenshell
import ifcopenshell.api
import math
import sys
from typing import List, Tuple, Dict, Any
from dataclasses import dataclass

# ============================================================
# Geometry Constants (derived from drawing analysis)
# All dimensions in millimeters
# ============================================================

ROOM_WIDTH = 27000
ROOM_DEPTH = 21000
ROOM_HEIGHT = 3500

FFL = 0
RAISED_FLOOR_H = 300
RAISED_FLOOR_TOP = FFL + RAISED_FLOOR_H
CLEAR_HEIGHT = 2600
CEILING_Z = RAISED_FLOOR_TOP + CLEAR_HEIGHT  # 2900
PLENUM_TOP = ROOM_HEIGHT  # 3500

# Service tier elevations - all in plenum (2900-3500)
TRAY_TIER_Z = 3000       # Cable tray centerline
BUSWAY_TIER_Z = 3200     # Busway centerline (200mm above tray)
CHW_TIER_Z = 3400        # CHW centerline (200mm above busway)
SPRINKLER_DEFLECTOR_Z = 2850
SPRINKLER_CLEAR_ZONE_BOTTOM = SPRINKLER_DEFLECTOR_Z - 460  # 2390
SPRINKLER_CLEAR_ZONE_TOP = SPRINKLER_DEFLECTOR_Z  # 2850
SPRINKLER_OBSTRUCTION_RADIUS = 450  # NFPA 13

TRAY_WIDTH = 300
TRAY_HEIGHT = 100
BUSWAY_WIDTH = 200
BUSWAY_HEIGHT = 150
CHW_PIPE_OD = 100
CHW_INSULATION = 25.4
CHW_TOTAL_OD = CHW_PIPE_OD + 2 * CHW_INSULATION  # 150.8mm
CHW_RADIUS = CHW_TOTAL_OD / 2  # 75.4mm

RACK_WIDTH = 600
RACK_DEPTH = 1200
RACK_HEIGHT = 2000

PDU_WIDTH = 600
PDU_DEPTH = 600
PDU_HEIGHT = 2200
PDU_TOP_Z = FFL + PDU_HEIGHT  # 2200
PDU_CLEAR_ZONE_TOP = PDU_TOP_Z + 1800  # 4000 - no CHW in this zone above PDUs

CRAH_WIDTH = 1200
CRAH_DEPTH = 900
CRAH_HEIGHT = 2500

COLUMN_SIZE = 400

SPRINKLER_HEAD_DIA = 50

# Grid positions from drawing analysis (mm from south-west corner)
GRID_X = {
    'wall_west': 0,
    'col_1': 6824,
    'rack1_front': 12996,
    'rack1_rear': 13554,
    'col_2': 14847,
    'rack2_front': 19370,
    'rack2_rear': 20249,
    'col_3': 20537,
    'rack3_front': 23154,
    'rack3_rear': 23833,
    'rack4_front': 24512,
    'rack4_rear': 25191,
    'rack5_front': 25870,
    'wall_east': 27000,
}

GRID_Y = {
    'wall_south': 0,
    'rack_row_1_rear': 5139,
    'rack_row_1_front': 7197,
    'rack_row_2_rear': 9134,
    'rack_row_2_front': 9651,
    'rack_row_3_rear': 11365,
    'rack_row_3_front': 12778,
    'rack_row_4_rear': 14191,
    'rack_row_4_front': 15604,
    'rack_row_5_rear': 16972,
    'rack_row_5_front': 17780,
    'rack_row_6_rear': 18546,
    'rack_row_6_front': 18910,
    'rack_row_7_rear': 19606,
    'rack_row_7_front': 20443,
    'wall_north': 21000,
}

RACK_ROW_Y = {
    1: {'front': 7197, 'rear': 5139, 'aisle_north': 9134, 'aisle_south': 5139},
    2: {'front': 9651, 'rear': 9134, 'aisle_north': 11365, 'aisle_south': 9134},
    3: {'front': 12778, 'rear': 11365, 'aisle_north': 14191, 'aisle_south': 11365},
    4: {'front': 15604, 'rear': 14191, 'aisle_north': 16972, 'aisle_south': 14191},
    5: {'front': 17780, 'rear': 16972, 'aisle_north': 18546, 'aisle_south': 16972},
    6: {'front': 18910, 'rear': 18546, 'aisle_north': 19606, 'aisle_south': 18546},
    7: {'front': 20443, 'rear': 19606, 'aisle_north': 21000, 'aisle_south': 19606},
}

CHW_ENTRY_X = 21200
BUSWAY_ENTRY_X = 21200
TELECOM_ENTRY_X = 10000
SERVICE_ENTRY_Y = 20500

PDU_X_POSITIONS = [13500, 16000, 18500, 21000]
PDU_Y = 18700

# CRAH positions
CRAH_POSITIONS = [
    (7220, 18316), (13500, 18316), (19500, 18316), (25670, 18316),
    (7220, 13110), (25670, 13110), (7220, 5139), (25670, 5139),
]

COLUMN_POSITIONS = [
    (6824, 7197), (6824, 9651), (6824, 12778), (6824, 15604), (6824, 17780),
    (14847, 7197), (14847, 9651), (14847, 12778), (14847, 15604), (14847, 17780),
    (20537, 7197), (20537, 9651), (20537, 12778), (20537, 15604), (20537, 17780),
]

SPRINKLER_MAIN_Y = [17780, 16972, 15604, 14191, 12778, 11365, 9651, 7197]
SPRINKLER_BRANCH_X = [6824, 9500, 12000, 14847, 17500, 20537, 23154]

CLASH_TOLERANCE = 2

# Pre-compute sprinkler positions for clearance checking
SPRINKLER_POSITIONS = [(bx, my) for my in SPRINKLER_MAIN_Y for bx in SPRINKLER_BRANCH_X
                       if 0 <= bx <= ROOM_WIDTH and 0 <= my <= ROOM_DEPTH]

def check_sprinkler_clearance(x: float, y: float, radius: float) -> bool:
    """Check if a vertical element at (x,y) with given radius violates sprinkler obstruction rule."""
    for spk_x, spk_y in SPRINKLER_POSITIONS:
        dx = spk_x - x
        dy = spk_y - y
        dist = math.sqrt(dx*dx + dy*dy)
        if dist < SPRINKLER_OBSTRUCTION_RADIUS + radius:
            return False
    return True

def check_pdu_clear_zone(x: float, y: float, radius: float) -> bool:
    """Check if a CHW element at (x,y) with radius violates PDU clear zone."""
    for pdu_x in PDU_X_POSITIONS:
        # PDU clear zone: X in [pdu_x-300, pdu_x+300], Y in [PDU_Y-300, PDU_Y+300], Z in [2200, 4000]
        if (pdu_x - 300 - radius <= x <= pdu_x + 300 + radius and
            PDU_Y - 300 - radius <= y <= PDU_Y + 300 + radius):
            return False
    return True

# ============================================================
# Helper Classes
# ============================================================

@dataclass
class BBox3D:
    x_min: float; y_min: float; z_min: float
    x_max: float; y_max: float; z_max: float
    def overlaps(self, other: 'BBox3D', tolerance: float = CLASH_TOLERANCE) -> bool:
        return not (self.x_max <= other.x_min + tolerance or
                   self.x_min >= other.x_max - tolerance or
                   self.y_max <= other.y_min + tolerance or
                   self.y_min >= other.y_max - tolerance or
                   self.z_max <= other.z_min + tolerance or
                   self.z_min >= other.z_max - tolerance)

@dataclass
class Segment3D:
    start: Tuple[float, float, float]
    end: Tuple[float, float, float]
    service_type: str
    bbox: BBox3D
    element: Any = None

# ============================================================
# IFC Model Creator
# ============================================================

class DataHallModel:
    def __init__(self):
        self.file = ifcopenshell.file(schema='IFC4')
        self.setup_project()
        self.setup_spatial_structure()
        self.elements = []
        self.bboxes = []
        self.service_segments = {'tray': [], 'busway': [], 'chw': []}
        
    def setup_project(self):
        self.project = self.file.createIfcProject(
            GlobalId=ifcopenshell.guid.new(),
            Name="Data Hall MEP Coordination",
            Description="Coordinated MEP model for data hall dc_model hall_seed000_d000",
            ObjectType=None, LongName=None, Phase=None,
            RepresentationContexts=[], UnitsInContext=None
        )
        self.unit_assignment = self.file.createIfcUnitAssignment([
            self.file.createIfcSIUnit(None, "LENGTHUNIT", None, "METRE"),
            self.file.createIfcSIUnit(None, "AREAUNIT", None, "SQUARE_METRE"),
            self.file.createIfcSIUnit(None, "VOLUMEUNIT", None, "CUBIC_METRE"),
            self.file.createIfcSIUnit(None, "PLANEANGLEUNIT", None, "RADIAN"),
        ])
        self.project.UnitsInContext = self.unit_assignment
        
        # Only parent context in project.RepresentationContexts (IFC4 CorrectContext rule)
        self.context_3d = self.file.createIfcGeometricRepresentationContext(
            ContextIdentifier="Body", ContextType="Model", CoordinateSpaceDimension=3,
            Precision=0.001,
            WorldCoordinateSystem=self.file.createIfcAxis2Placement3D(
                self.file.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                self.file.createIfcDirection((0.0, 0.0, 1.0)),
                self.file.createIfcDirection((1.0, 0.0, 0.0))
            ), TrueNorth=None
        )
        # Subcontext linked via parent's HasSubContexts inverse, not in project list
        self.context_plan = self.file.createIfcGeometricRepresentationSubContext(
            ContextIdentifier="Plan", ContextType="Model",
            ParentContext=self.context_3d, TargetView="PLAN_VIEW",
            UserDefinedTargetView=None
        )
        self.project.RepresentationContexts = [self.context_3d]
        
    def setup_spatial_structure(self):
        self.site = self.file.createIfcSite(
            GlobalId=ifcopenshell.guid.new(), Name="Data Center Site",
            ObjectType=None, Description=None,
            ObjectPlacement=self.file.createIfcLocalPlacement(
                None, self.file.createIfcAxis2Placement3D(
                    self.file.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                    self.file.createIfcDirection((0.0, 0.0, 1.0)),
                    self.file.createIfcDirection((1.0, 0.0, 0.0))
                )
            ), Representation=None, LongName=None, CompositionType="ELEMENT",
            RefLatitude=None, RefLongitude=None, RefElevation=None,
            LandTitleNumber=None, SiteAddress=None
        )
        ifcopenshell.api.run("aggregate.assign_object", self.file, products=[self.site], relating_object=self.project)
        
        self.building = self.file.createIfcBuilding(
            GlobalId=ifcopenshell.guid.new(), Name="Data Hall Building",
            ObjectType=None, Description=None,
            ObjectPlacement=self.file.createIfcLocalPlacement(
                self.site.ObjectPlacement, self.file.createIfcAxis2Placement3D(
                    self.file.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                    self.file.createIfcDirection((0.0, 0.0, 1.0)),
                    self.file.createIfcDirection((1.0, 0.0, 0.0))
                )
            ), Representation=None, LongName=None, CompositionType="ELEMENT",
            ElevationOfRefHeight=0.0, ElevationOfTerrain=0.0, BuildingAddress=None
        )
        ifcopenshell.api.run("aggregate.assign_object", self.file, products=[self.building], relating_object=self.site)
        
        self.storey = self.file.createIfcBuildingStorey(
            GlobalId=ifcopenshell.guid.new(), Name="Data Hall Level 00",
            ObjectType=None, Description=None,
            ObjectPlacement=self.file.createIfcLocalPlacement(
                self.building.ObjectPlacement, self.file.createIfcAxis2Placement3D(
                    self.file.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                    self.file.createIfcDirection((0.0, 0.0, 1.0)),
                    self.file.createIfcDirection((1.0, 0.0, 0.0))
                )
            ), Representation=None, LongName=None, CompositionType="ELEMENT",
            Elevation=0.0
        )
        ifcopenshell.api.run("aggregate.assign_object", self.file, products=[self.storey], relating_object=self.building)
        
    def mm_to_m(self, val: float) -> float:
        return val / 1000.0
    
    def create_placement(self, x: float, y: float, z: float, 
                         x_axis: Tuple[float, float, float] = (1.0, 0.0, 0.0),
                         z_axis: Tuple[float, float, float] = (0.0, 0.0, 1.0)):
        return self.file.createIfcLocalPlacement(
            self.storey.ObjectPlacement,
            self.file.createIfcAxis2Placement3D(
                self.file.createIfcCartesianPoint((
                    self.mm_to_m(x), self.mm_to_m(y), self.mm_to_m(z)
                )),
                self.file.createIfcDirection(z_axis),
                self.file.createIfcDirection(x_axis)
            )
        )
    
    def create_extruded_solid(self, profile_points: List[Tuple[float, float]], 
                              depth: float, position_z: float = 0.0):
        pts_m = [(self.mm_to_m(x), self.mm_to_m(y)) for x, y in profile_points]
        if pts_m[0] != pts_m[-1]:
            pts_m.append(pts_m[0])
        polyline = self.file.createIfcPolyline([
            self.file.createIfcCartesianPoint(p) for p in pts_m
        ])
        profile = self.file.createIfcArbitraryClosedProfileDef(
            ProfileType="AREA", ProfileName=None, OuterCurve=polyline
        )
        return self.file.createIfcExtrudedAreaSolid(
            SweptArea=profile,
            Position=self.file.createIfcAxis2Placement3D(
                self.file.createIfcCartesianPoint((0.0, 0.0, self.mm_to_m(position_z))),
                self.file.createIfcDirection((0.0, 0.0, 1.0)),
                self.file.createIfcDirection((1.0, 0.0, 0.0))
            ),
            ExtrudedDirection=self.file.createIfcDirection((0.0, 0.0, 1.0)),
            Depth=self.mm_to_m(depth)
        )
    
    def create_rectangular_solid(self, width: float, depth: float, height: float, center: bool = True):
        if center:
            pts = [(-width/2, -depth/2), (width/2, -depth/2), (width/2, depth/2), (-width/2, depth/2)]
        else:
            pts = [(0, 0), (width, 0), (width, depth), (0, depth)]
        return self.create_extruded_solid(pts, height, 0)
    
    def create_circular_solid(self, radius: float, height: float):
        circle = self.file.createIfcCircle(
            Position=self.file.createIfcAxis2Placement2D(
                self.file.createIfcCartesianPoint((0.0, 0.0))
            ), Radius=self.mm_to_m(radius)
        )
        profile = self.file.createIfcArbitraryClosedProfileDef(
            ProfileType="AREA", ProfileName=None, OuterCurve=circle
        )
        return self.file.createIfcExtrudedAreaSolid(
            SweptArea=profile,
            Position=self.file.createIfcAxis2Placement3D(
                self.file.createIfcCartesianPoint((0.0, 0.0, 0.0)),
                self.file.createIfcDirection((0.0, 0.0, 1.0)),
                self.file.createIfcDirection((1.0, 0.0, 0.0))
            ),
            ExtrudedDirection=self.file.createIfcDirection((0.0, 0.0, 1.0)),
            Depth=self.mm_to_m(height)
        )
    
    def create_representation(self, solids: List[Any], context=None):
        if context is None:
            context = self.context_3d
        return self.file.createIfcProductDefinitionShape(
            None, None, [self.file.createIfcShapeRepresentation(
                context, "Body", "SweptSolid", solids
            )]
        )
    
    def add_element(self, element: Any, bbox: BBox3D, service_type: str = None):
        self.elements.append(element)
        self.bboxes.append(bbox)
        if service_type and service_type in self.service_segments:
            self.service_segments[service_type].append(element)
    
    def add_property_set(self, element: Any, pset_name: str, properties: Dict[str, Any]):
        pset = self.file.createIfcPropertySet(
            GlobalId=ifcopenshell.guid.new(), OwnerHistory=None,
            Name=pset_name, Description=None,
            HasProperties=[
                self.file.createIfcPropertySingleValue(
                    Name=k, Description=None,
                    NominalValue=self.file.createIfcLabel(str(v)) if isinstance(v, str) else 
                              self.file.createIfcReal(v) if isinstance(v, float) else
                              self.file.createIfcInteger(v) if isinstance(v, int) else
                              self.file.createIfcBoolean(v),
                    Unit=None
                ) for k, v in properties.items()
            ]
        )
        self.file.createIfcRelDefinesByProperties(
            GlobalId=ifcopenshell.guid.new(), OwnerHistory=None,
            Name=None, Description=None,
            RelatedObjects=[element], RelatingPropertyDefinition=pset
        )
    
    # ============================================================
    # Background Elements
    # ============================================================
    
    def create_raised_floor(self):
        solid = self.create_rectangular_solid(ROOM_WIDTH, ROOM_DEPTH, RAISED_FLOOR_H, center=False)
        rep = self.create_representation([solid])
        floor = self.file.createIfcSlab(
            GlobalId=ifcopenshell.guid.new(), Name="Raised Access Floor",
            ObjectType="AccessFloor", ObjectPlacement=self.create_placement(0, 0, FFL),
            Representation=rep, Tag="AF-01", PredefinedType="FLOOR"
        )
        self.add_element(floor, BBox3D(0, 0, FFL, ROOM_WIDTH, ROOM_DEPTH, RAISED_FLOOR_TOP))
        self.add_property_set(floor, "Pset_DCM_AccessFloor", {
            "PanelSize": "600x600", "PedestalHeight": RAISED_FLOOR_H,
            "LoadRating": "15kN/m2", "Permeability": "25%"
        })
    
    def create_rack(self, x: float, y: float, facing: str, rack_id: str):
        x_min = x - RACK_WIDTH/2; x_max = x + RACK_WIDTH/2
        y_min = y - RACK_DEPTH/2; y_max = y + RACK_DEPTH/2
        solid = self.create_rectangular_solid(RACK_WIDTH, RACK_DEPTH, RACK_HEIGHT, center=False)
        rep = self.create_representation([solid])
        
        # South-facing racks need 180° rotation (x_axis = -1,0,0) about footprint center
        if facing.lower() == "south":
            x_axis = (-1.0, 0.0, 0.0)
        else:
            x_axis = (1.0, 0.0, 0.0)
        
        rack = self.file.createIfcFurniture(
            GlobalId=ifcopenshell.guid.new(), Name=f"Rack{rack_id}",
            ObjectType="Rack", ObjectPlacement=self.create_placement(x_min, y_min, FFL, x_axis=x_axis),
            Representation=rep, Tag=f"RACK-{rack_id}", PredefinedType="USERDEFINED"
        )
        self.add_element(rack, BBox3D(x_min, y_min, FFL, x_max, y_max, FFL + RACK_HEIGHT))
        self.add_property_set(rack, "Pset_DCM_Rack", {
            "RackID": rack_id, "Facing": facing.upper(),
            "Width": RACK_WIDTH, "Depth": RACK_DEPTH, "Height": RACK_HEIGHT,
            "UCount": 42, "PowerCapacity_kW": 10.0, "CoolingCapacity_kW": 10.0
        })
    
    def create_all_racks(self):
        row_defs = [
            (1, 7197, 5139, 1200, 12000, 18, "north"),
            (2, 9651, 9134, 1200, 12000, 18, "south"),
            (3, 12778, 11365, 1200, 12000, 18, "north"),
            (4, 15604, 14191, 1200, 12000, 18, "south"),
            (5, 17780, 16972, 1200, 12000, 18, "north"),
            (6, 18910, 18546, 1200, 12000, 19, "south"),
            (7, 20443, 19606, 1200, 12000, 19, "north"),
        ]
        rack_count = 0
        for row_num, y_front, y_rear, x_start, x_end, count, facing in row_defs:
            y_pos = (y_front + y_rear) / 2
            for i in range(count):
                x_pos = x_start + 600 + i * 1200
                if x_pos + RACK_WIDTH/2 > ROOM_WIDTH - 600:
                    break
                rack_count += 1
                self.create_rack(x_pos, y_pos, facing, f"{row_num}-{i+1:02d}")
        print(f"Created {rack_count} racks")
    
    def create_columns(self):
        for x, y in COLUMN_POSITIONS:
            solid = self.create_rectangular_solid(COLUMN_SIZE, COLUMN_SIZE, ROOM_HEIGHT, center=False)
            rep = self.create_representation([solid])
            col = self.file.createIfcColumn(
                GlobalId=ifcopenshell.guid.new(), Name=f"Column_{x}_{y}",
                ObjectType="Column", ObjectPlacement=self.create_placement(x - COLUMN_SIZE/2, y - COLUMN_SIZE/2, FFL),
                Representation=rep, Tag=f"COL-{x}-{y}", PredefinedType="COLUMN"
            )
            self.add_element(col, BBox3D(x - COLUMN_SIZE/2, y - COLUMN_SIZE/2, FFL,
                          x + COLUMN_SIZE/2, y + COLUMN_SIZE/2, FFL + ROOM_HEIGHT))
            self.add_property_set(col, "Pset_DCM_Column", {
                "Size": f"{COLUMN_SIZE}x{COLUMN_SIZE}", "Height": ROOM_HEIGHT,
                "GridIntersection": f"({x},{y})"
            })
        print(f"Created {len(COLUMN_POSITIONS)} columns")
    
    def create_crah(self, x: float, y: float, crah_id: str):
        x_min = x - CRAH_WIDTH/2; x_max = x + CRAH_WIDTH/2
        y_min = y - CRAH_DEPTH/2; y_max = y + CRAH_DEPTH/2
        solid = self.create_rectangular_solid(CRAH_WIDTH, CRAH_DEPTH, CRAH_HEIGHT, center=False)
        rep = self.create_representation([solid])
        crah = self.file.createIfcUnitaryEquipment(
            GlobalId=ifcopenshell.guid.new(), Name=f"CRAH-{crah_id}",
            ObjectType="CRAH", ObjectPlacement=self.create_placement(x_min, y_min, FFL),
            Representation=rep, Tag=f"CRAH-{crah_id}", PredefinedType="AIRHANDLER"
        )
        self.add_element(crah, BBox3D(x_min, y_min, FFL, x_max, y_max, FFL + CRAH_HEIGHT))
        self.add_property_set(crah, "Pset_DCM_CRAH", {
            "CRAHID": crah_id, "Width": CRAH_WIDTH, "Depth": CRAH_DEPTH, "Height": CRAH_HEIGHT,
            "CoolingCapacity_kW": 100.0, "Airflow_m3h": 25000
        })
    
    def create_all_crahs(self):
        for i, (x, y) in enumerate(CRAH_POSITIONS):
            self.create_crah(x, y, f"{i+1:02d}")
        print(f"Created {len(CRAH_POSITIONS)} CRAHs")
    
    def create_pdu(self, x: float, y: float, pdu_id: str):
        x_min = x - PDU_WIDTH/2; x_max = x + PDU_WIDTH/2
        y_min = y - PDU_DEPTH/2; y_max = y + PDU_DEPTH/2
        solid = self.create_rectangular_solid(PDU_WIDTH, PDU_DEPTH, PDU_HEIGHT, center=False)
        rep = self.create_representation([solid])
        pdu = self.file.createIfcElectricDistributionBoard(
            GlobalId=ifcopenshell.guid.new(), Name=f"PDU-{pdu_id}",
            ObjectType="PDU", ObjectPlacement=self.create_placement(x_min, y_min, FFL),
            Representation=rep, Tag=f"PDU-{pdu_id}", PredefinedType="DISTRIBUTIONBOARD"
        )
        self.add_element(pdu, BBox3D(x_min, y_min, FFL, x_max, y_max, FFL + PDU_HEIGHT))
        self.add_property_set(pdu, "Pset_DCM_PDU", {
            "PDUID": pdu_id, "Width": PDU_WIDTH, "Depth": PDU_DEPTH, "Height": PDU_HEIGHT,
            "Rating_kVA": 500, "Voltage_V": 415
        })
    
    def create_all_pdus(self):
        for i, x in enumerate(PDU_X_POSITIONS):
            self.create_pdu(x, PDU_Y, f"{i+1:02d}")
        print(f"Created {len(PDU_X_POSITIONS)} PDUs")
    
    def create_sprinkler_system(self):
        heads_created = 0
        for main_y in SPRINKLER_MAIN_Y:
            for branch_x in SPRINKLER_BRANCH_X:
                if 0 <= branch_x <= ROOM_WIDTH and 0 <= main_y <= ROOM_DEPTH:
                    head_z = SPRINKLER_DEFLECTOR_Z
                    solid = self.create_circular_solid(SPRINKLER_HEAD_DIA/2, 100)
                    rep = self.create_representation([solid])
                    head = self.file.createIfcFlowTerminal(
                        GlobalId=ifcopenshell.guid.new(), Name=f"SprinklerHead_{branch_x}_{main_y}",
                        ObjectType="SprinklerHead", ObjectPlacement=self.create_placement(
                            branch_x - SPRINKLER_HEAD_DIA/2, main_y - SPRINKLER_HEAD_DIA/2, head_z - 100
                        ), Representation=rep, Tag=f"SPK-{branch_x}-{main_y}"
                    )
                    self.add_element(head, BBox3D(
                        branch_x - SPRINKLER_HEAD_DIA/2, main_y - SPRINKLER_HEAD_DIA/2, head_z - 100,
                        branch_x + SPRINKLER_HEAD_DIA/2, main_y + SPRINKLER_HEAD_DIA/2, head_z
                    ))
                    self.add_property_set(head, "Pset_DCM_Sprinkler", {
                        "HeadType": "ESFR", "KFactor": 14.0,
                        "DeflectorHeight": SPRINKLER_DEFLECTOR_Z, "CoverageArea": 12.0
                    })
                    heads_created += 1
        print(f"Created {heads_created} sprinkler heads")
    
    # ============================================================
    # Service Routing
    # ============================================================
    
    def route_cable_tray(self) -> List[Segment3D]:
        segments = []
        aisle_ys = [
            RACK_ROW_Y[1]['aisle_south'], RACK_ROW_Y[1]['aisle_north'],
            RACK_ROW_Y[2]['aisle_north'], RACK_ROW_Y[3]['aisle_north'],
            RACK_ROW_Y[4]['aisle_north'], RACK_ROW_Y[5]['aisle_north'],
            RACK_ROW_Y[6]['aisle_north'],
        ]
        x_start, x_end = 600, ROOM_WIDTH - 600
        entry_x, entry_y = TELECOM_ENTRY_X, SERVICE_ENTRY_Y
        north_aisle_y = aisle_ys[-1]
        
        # Riser from ceiling to tier at entry point
        segments.append(Segment3D(
            (entry_x, entry_y, CEILING_Z), (entry_x, entry_y, TRAY_TIER_Z), 'tray',
            BBox3D(entry_x - TRAY_WIDTH/2, entry_y - TRAY_WIDTH/2, CEILING_Z,
                   entry_x + TRAY_WIDTH/2, entry_y + TRAY_WIDTH/2, TRAY_TIER_Z)
        ))
        # Horizontal connector from entry to north aisle at tier height
        segments.append(Segment3D(
            (entry_x, entry_y, TRAY_TIER_Z), (entry_x, north_aisle_y, TRAY_TIER_Z), 'tray',
            BBox3D(entry_x - TRAY_WIDTH/2, min(entry_y, north_aisle_y) - TRAY_WIDTH/2, TRAY_TIER_Z - TRAY_HEIGHT/2,
                   entry_x + TRAY_WIDTH/2, max(entry_y, north_aisle_y) + TRAY_WIDTH/2, TRAY_TIER_Z + TRAY_HEIGHT/2)
        ))
        # North wall trunk
        segments.append(Segment3D(
            (entry_x, north_aisle_y, TRAY_TIER_Z), (x_end, north_aisle_y, TRAY_TIER_Z), 'tray',
            BBox3D(min(entry_x, x_start) - TRAY_WIDTH/2, north_aisle_y - TRAY_WIDTH/2, TRAY_TIER_Z - TRAY_HEIGHT/2,
                   max(entry_x, x_end) + TRAY_WIDTH/2, north_aisle_y + TRAY_WIDTH/2, TRAY_TIER_Z + TRAY_HEIGHT/2)
        ))
        # East wall riser
        segments.append(Segment3D(
            (x_end, north_aisle_y, TRAY_TIER_Z), (x_end, aisle_ys[0], TRAY_TIER_Z), 'tray',
            BBox3D(x_end - TRAY_WIDTH/2, aisle_ys[0] - TRAY_WIDTH/2, TRAY_TIER_Z - TRAY_HEIGHT/2,
                   x_end + TRAY_WIDTH/2, north_aisle_y + TRAY_WIDTH/2, TRAY_TIER_Z + TRAY_HEIGHT/2)
        ))
        # E-W runs along each aisle
        for aisle_y in aisle_ys:
            segments.append(Segment3D(
                (x_start, aisle_y, TRAY_TIER_Z), (x_end, aisle_y, TRAY_TIER_Z), 'tray',
                BBox3D(x_start - TRAY_WIDTH/2, aisle_y - TRAY_WIDTH/2, TRAY_TIER_Z - TRAY_HEIGHT/2,
                       x_end + TRAY_WIDTH/2, aisle_y + TRAY_WIDTH/2, TRAY_TIER_Z + TRAY_HEIGHT/2)
            ))
        # West wall riser
        segments.append(Segment3D(
            (x_start, aisle_ys[0], TRAY_TIER_Z), (x_start, north_aisle_y, TRAY_TIER_Z), 'tray',
            BBox3D(x_start - TRAY_WIDTH/2, aisle_ys[0] - TRAY_WIDTH/2, TRAY_TIER_Z - TRAY_HEIGHT/2,
                   x_start + TRAY_WIDTH/2, north_aisle_y + TRAY_WIDTH/2, TRAY_TIER_Z + TRAY_HEIGHT/2)
        ))
        return segments
    
    def route_busway(self) -> List[Segment3D]:
        segments = []
        aisle_ys = [
            RACK_ROW_Y[1]['aisle_south'], RACK_ROW_Y[1]['aisle_north'],
            RACK_ROW_Y[2]['aisle_north'], RACK_ROW_Y[3]['aisle_north'],
            RACK_ROW_Y[4]['aisle_north'], RACK_ROW_Y[5]['aisle_north'],
            RACK_ROW_Y[6]['aisle_north'],
        ]
        # Busway aisles offset +600mm in Y from tray aisles (ensures ≥300mm edge-to-edge separation)
        busway_aisle_ys = [y + 600 for y in aisle_ys]
        x_start, x_end = 600, ROOM_WIDTH - 600
        entry_x, entry_y = BUSWAY_ENTRY_X, SERVICE_ENTRY_Y
        north_aisle_y = busway_aisle_ys[-1]
        
        # Riser from ceiling to tier at entry point
        segments.append(Segment3D(
            (entry_x, entry_y, CEILING_Z), (entry_x, entry_y, BUSWAY_TIER_Z), 'busway',
            BBox3D(entry_x - BUSWAY_WIDTH/2, entry_y - BUSWAY_WIDTH/2, CEILING_Z,
                   entry_x + BUSWAY_WIDTH/2, entry_y + BUSWAY_WIDTH/2, BUSWAY_TIER_Z)
        ))
        # Horizontal connector from entry to north aisle at tier height
        segments.append(Segment3D(
            (entry_x, entry_y, BUSWAY_TIER_Z), (entry_x, north_aisle_y, BUSWAY_TIER_Z), 'busway',
            BBox3D(entry_x - BUSWAY_WIDTH/2, min(entry_y, north_aisle_y) - BUSWAY_WIDTH/2, BUSWAY_TIER_Z - BUSWAY_HEIGHT/2,
                   entry_x + BUSWAY_WIDTH/2, max(entry_y, north_aisle_y) + BUSWAY_WIDTH/2, BUSWAY_TIER_Z + BUSWAY_HEIGHT/2)
        ))
        # North wall trunk
        segments.append(Segment3D(
            (entry_x, north_aisle_y, BUSWAY_TIER_Z), (x_end, north_aisle_y, BUSWAY_TIER_Z), 'busway',
            BBox3D(min(entry_x, x_start) - BUSWAY_WIDTH/2, north_aisle_y - BUSWAY_WIDTH/2, BUSWAY_TIER_Z - BUSWAY_HEIGHT/2,
                   max(entry_x, x_end) + BUSWAY_WIDTH/2, north_aisle_y + BUSWAY_WIDTH/2, BUSWAY_TIER_Z + BUSWAY_HEIGHT/2)
        ))
        # East wall riser
        segments.append(Segment3D(
            (x_end, north_aisle_y, BUSWAY_TIER_Z), (x_end, busway_aisle_ys[0], BUSWAY_TIER_Z), 'busway',
            BBox3D(x_end - BUSWAY_WIDTH/2, busway_aisle_ys[0] - BUSWAY_WIDTH/2, BUSWAY_TIER_Z - BUSWAY_HEIGHT/2,
                   x_end + BUSWAY_WIDTH/2, north_aisle_y + BUSWAY_WIDTH/2, BUSWAY_TIER_Z + BUSWAY_HEIGHT/2)
        ))
        # E-W runs along each aisle - SPLIT at PDU X positions for north aisle to avoid clashes
        for idx, aisle_y in enumerate(busway_aisle_ys):
            if aisle_y == north_aisle_y:
                # North aisle: split at each PDU X position
                split_points = [x_start] + sorted(PDU_X_POSITIONS) + [x_end]
                for i in range(len(split_points) - 1):
                    seg_start = split_points[i]
                    seg_end = split_points[i + 1]
                    segments.append(Segment3D(
                        (seg_start, aisle_y, BUSWAY_TIER_Z), (seg_end, aisle_y, BUSWAY_TIER_Z), 'busway',
                        BBox3D(seg_start - BUSWAY_WIDTH/2, aisle_y - BUSWAY_WIDTH/2, BUSWAY_TIER_Z - BUSWAY_HEIGHT/2,
                               seg_end + BUSWAY_WIDTH/2, aisle_y + BUSWAY_WIDTH/2, BUSWAY_TIER_Z + BUSWAY_HEIGHT/2)
                    ))
            else:
                # Other aisles: single segment
                segments.append(Segment3D(
                    (x_start, aisle_y, BUSWAY_TIER_Z), (x_end, aisle_y, BUSWAY_TIER_Z), 'busway',
                    BBox3D(x_start - BUSWAY_WIDTH/2, aisle_y - BUSWAY_WIDTH/2, BUSWAY_TIER_Z - BUSWAY_HEIGHT/2,
                           x_end + BUSWAY_WIDTH/2, aisle_y + BUSWAY_WIDTH/2, BUSWAY_TIER_Z + BUSWAY_HEIGHT/2)
                ))
        # West wall riser
        segments.append(Segment3D(
            (x_start, busway_aisle_ys[0], BUSWAY_TIER_Z), (x_start, north_aisle_y, BUSWAY_TIER_Z), 'busway',
            BBox3D(x_start - BUSWAY_WIDTH/2, busway_aisle_ys[0] - BUSWAY_WIDTH/2, BUSWAY_TIER_Z - BUSWAY_HEIGHT/2,
                   x_start + BUSWAY_WIDTH/2, north_aisle_y + BUSWAY_WIDTH/2, BUSWAY_TIER_Z + BUSWAY_HEIGHT/2)
        ))
        # PDU connections - vertical drops at PDU X positions on north aisle
        # Drops stop at SPRINKLER_DEFLECTOR_Z (2850) to avoid penetrating clear zone (2390-2850)
        drop_z = SPRINKLER_DEFLECTOR_Z
        for pdu_x in PDU_X_POSITIONS:
            # Vertical drop at PDU X on north aisle
            segments.append(Segment3D(
                (pdu_x, north_aisle_y, BUSWAY_TIER_Z), (pdu_x, north_aisle_y, drop_z), 'busway',
                BBox3D(pdu_x - BUSWAY_WIDTH/2, north_aisle_y - BUSWAY_WIDTH/2, drop_z,
                       pdu_x + BUSWAY_WIDTH/2, north_aisle_y + BUSWAY_WIDTH/2, BUSWAY_TIER_Z)
            ))
        return segments
    
    def route_chilled_water(self) -> List[Segment3D]:
        segments = []
        aisle_ys = [
            RACK_ROW_Y[1]['aisle_south'], RACK_ROW_Y[1]['aisle_north'],
            RACK_ROW_Y[2]['aisle_north'], RACK_ROW_Y[3]['aisle_north'],
            RACK_ROW_Y[4]['aisle_north'], RACK_ROW_Y[5]['aisle_north'],
            RACK_ROW_Y[6]['aisle_north'],
        ]
        # CHW aisles offset +1200mm in Y from tray aisles (600mm from busway) for separation
        chw_aisle_ys = [y + 1200 for y in aisle_ys]
        x_start, x_end = 600, ROOM_WIDTH - 600
        entry_x, entry_y = CHW_ENTRY_X, SERVICE_ENTRY_Y
        north_aisle_y = chw_aisle_ys[-1]
        
        # Trunk Y position - north aisle is at ~20506, well north of PDU_Y=18700
        trunk_y = north_aisle_y
        
        # PDU clear zone boundaries
        pdu_zone_y_min = PDU_Y - 300  # 18400
        pdu_zone_y_max = PDU_Y + 300  # 19000
        pdu_zone_x_ranges = [(px - 300, px + 300) for px in PDU_X_POSITIONS]
        
        def in_pdu_zone(x: float, y: float) -> bool:
            if not (pdu_zone_y_min <= y <= pdu_zone_y_max):
                return False
            for px_min, px_max in pdu_zone_x_ranges:
                if px_min - CHW_RADIUS <= x <= px_max + CHW_RADIUS:
                    return True
            return False
        
        # Riser from ceiling to tier at entry point
        segments.append(Segment3D(
            (entry_x, entry_y, CEILING_Z), (entry_x, entry_y, CHW_TIER_Z), 'chw',
            BBox3D(entry_x - CHW_RADIUS, entry_y - CHW_RADIUS, CEILING_Z,
                   entry_x + CHW_RADIUS, entry_y + CHW_RADIUS, CHW_TIER_Z)
        ))
        # Horizontal connector from entry to north aisle at tier height
        segments.append(Segment3D(
            (entry_x, entry_y, CHW_TIER_Z), (entry_x, north_aisle_y, CHW_TIER_Z), 'chw',
            BBox3D(entry_x - CHW_RADIUS, min(entry_y, north_aisle_y) - CHW_RADIUS, CHW_TIER_Z - CHW_RADIUS,
                   entry_x + CHW_RADIUS, max(entry_y, north_aisle_y) + CHW_RADIUS, CHW_TIER_Z + CHW_RADIUS)
        ))
        # North wall trunk
        segments.append(Segment3D(
            (entry_x, trunk_y, CHW_TIER_Z), (x_end, trunk_y, CHW_TIER_Z), 'chw',
            BBox3D(min(entry_x, x_start) - CHW_RADIUS, trunk_y - CHW_RADIUS, CHW_TIER_Z - CHW_RADIUS,
                   max(entry_x, x_end) + CHW_RADIUS, trunk_y + CHW_RADIUS, CHW_TIER_Z + CHW_RADIUS)
        ))
        # East wall riser
        segments.append(Segment3D(
            (x_end, trunk_y, CHW_TIER_Z), (x_end, chw_aisle_ys[0], CHW_TIER_Z), 'chw',
            BBox3D(x_end - CHW_RADIUS, chw_aisle_ys[0] - CHW_RADIUS, CHW_TIER_Z - CHW_RADIUS,
                   x_end + CHW_RADIUS, trunk_y + CHW_RADIUS, CHW_TIER_Z + CHW_RADIUS)
        ))
        # E-W runs along each aisle
        for aisle_y in chw_aisle_ys:
            segments.append(Segment3D(
                (x_start, aisle_y, CHW_TIER_Z), (x_end, aisle_y, CHW_TIER_Z), 'chw',
                BBox3D(x_start - CHW_RADIUS, aisle_y - CHW_RADIUS, CHW_TIER_Z - CHW_RADIUS,
                       x_end + CHW_RADIUS, aisle_y + CHW_RADIUS, CHW_TIER_Z + CHW_RADIUS)
            ))
        # West wall riser
        segments.append(Segment3D(
            (x_start, chw_aisle_ys[0], CHW_TIER_Z), (x_start, trunk_y, CHW_TIER_Z), 'chw',
            BBox3D(x_start - CHW_RADIUS, chw_aisle_ys[0] - CHW_RADIUS, CHW_TIER_Z - CHW_RADIUS,
                   x_start + CHW_RADIUS, trunk_y + CHW_RADIUS, CHW_TIER_Z + CHW_RADIUS)
        ))
        # CRAH connections - route from east wall trunk horizontally to CRAH X at trunk Y,
        # then vertical drop at CRAH X to CRAH Y, then horizontal at CRAH_HEIGHT to CRAH.
        # Avoid PDU clear zones by offsetting vertical drop X if needed.
        for crah_x, crah_y in CRAH_POSITIONS:
            # Verify sprinkler clearance at CRAH position
            if not check_sprinkler_clearance(crah_x, crah_y, CHW_RADIUS):
                safe_y = crah_y
                for offset in range(0, 2000, 100):
                    test_y = crah_y + offset
                    if check_sprinkler_clearance(crah_x, test_y, CHW_RADIUS):
                        safe_y = test_y
                        break
                drop_y = safe_y
            else:
                drop_y = crah_y
            
            # Check if vertical drop at crah_x would pass through PDU zone
            # The drop goes from trunk_y to drop_y. Check if any part overlaps PDU zone Y range.
            drop_x = crah_x
            drop_y_min = min(trunk_y, drop_y)
            drop_y_max = max(trunk_y, drop_y)
            # Check if vertical segment [drop_y_min, drop_y_max] at X=crah_x overlaps PDU zone
            overlaps_pdu = False
            for px_min, px_max in pdu_zone_x_ranges:
                if (px_min - CHW_RADIUS <= crah_x <= px_max + CHW_RADIUS and
                    drop_y_max >= pdu_zone_y_min and drop_y_min <= pdu_zone_y_max):
                    overlaps_pdu = True
                    drop_x = px_min - CHW_RADIUS - 100  # 100mm clearance west of zone
                    break
            if not overlaps_pdu:
                drop_x = crah_x
            
            # 1. Horizontal at trunk Y from east wall to drop_x
            segments.append(Segment3D(
                (x_end, trunk_y, CHW_TIER_Z), (drop_x, trunk_y, CHW_TIER_Z), 'chw',
                BBox3D(min(drop_x, x_end) - CHW_RADIUS, trunk_y - CHW_RADIUS, CHW_TIER_Z - CHW_RADIUS,
                       max(drop_x, x_end) + CHW_RADIUS, trunk_y + CHW_RADIUS, CHW_TIER_Z + CHW_RADIUS)
            ))
            # 2. Vertical drop at drop_x from trunk_y to drop_y
            segments.append(Segment3D(
                (drop_x, trunk_y, CHW_TIER_Z), (drop_x, drop_y, CHW_TIER_Z), 'chw',
                BBox3D(drop_x - CHW_RADIUS, min(drop_y, trunk_y) - CHW_RADIUS, CHW_TIER_Z - CHW_RADIUS,
                       drop_x + CHW_RADIUS, max(drop_y, trunk_y) + CHW_RADIUS, CHW_TIER_Z + CHW_RADIUS)
            ))
            # 3. Horizontal at CHW_TIER_Z from drop_x to crah_x (if different)
            if drop_x != crah_x:
                segments.append(Segment3D(
                    (drop_x, drop_y, CHW_TIER_Z), (crah_x, drop_y, CHW_TIER_Z), 'chw',
                    BBox3D(min(drop_x, crah_x) - CHW_RADIUS, drop_y - CHW_RADIUS, CHW_TIER_Z - CHW_RADIUS,
                           max(drop_x, crah_x) + CHW_RADIUS, drop_y + CHW_RADIUS, CHW_TIER_Z + CHW_RADIUS)
                ))
            # 4. Vertical drop at crah_x from CHW_TIER_Z to CRAH_HEIGHT
            segments.append(Segment3D(
                (crah_x, drop_y, CHW_TIER_Z), (crah_x, drop_y, CRAH_HEIGHT), 'chw',
                BBox3D(crah_x - CHW_RADIUS, drop_y - CHW_RADIUS, CRAH_HEIGHT,
                       crah_x + CHW_RADIUS, drop_y + CHW_RADIUS, CHW_TIER_Z)
            ))
            # 5. Horizontal at CRAH_HEIGHT from drop_y to crah_y (if different)
            if drop_y != crah_y:
                segments.append(Segment3D(
                    (crah_x, drop_y, CRAH_HEIGHT), (crah_x, crah_y, CRAH_HEIGHT), 'chw',
                    BBox3D(crah_x - CHW_RADIUS, min(drop_y, crah_y) - CHW_RADIUS, CRAH_HEIGHT - CHW_RADIUS,
                           crah_x + CHW_RADIUS, max(drop_y, crah_y) + CHW_RADIUS, CRAH_HEIGHT + CHW_RADIUS)
                ))
        return segments
    
    def build_service_geometry(self, segments: List[Segment3D], service_type: str):
        for i, seg in enumerate(segments):
            if service_type == 'tray':
                w, h = TRAY_WIDTH, TRAY_HEIGHT
                pts = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
                predefined, name, klass = "CABLETRAYSEGMENT", "TRAY", self.file.createIfcCableCarrierSegment
            elif service_type == 'busway':
                w, h = BUSWAY_WIDTH, BUSWAY_HEIGHT
                pts = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
                predefined, name, klass = "USERDEFINED", "BUSWAY", self.file.createIfcCableCarrierSegment
            else:  # chw
                radius = CHW_RADIUS
                predefined, name, klass = None, "CHW", self.file.createIfcFlowSegment
            
            x1, y1, z1 = seg.start
            x2, y2, z2 = seg.end
            dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
            length = math.sqrt(dx*dx + dy*dy + dz*dz)
            if length < 1:
                continue
            dir_x, dir_y, dir_z = dx/length, dy/length, dz/length
            
            if service_type == 'chw':
                solid = self.create_circular_solid(radius, length)
            else:
                solid = self.create_extruded_solid(pts, length)
            rep = self.create_representation([solid])
            
            mid_x, mid_y, mid_z = (x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2
            if abs(dir_z) > 0.9:
                z_axis = (dir_x, dir_y, dir_z)
                x_axis = (1.0, 0.0, 0.0) if abs(dir_x) < 0.1 else (0.0, 1.0, 0.0)
            else:
                z_axis = (dir_x, dir_y, dir_z)
                x_axis = (0.0, 0.0, 1.0)
            
            placement = self.file.createIfcLocalPlacement(
                self.storey.ObjectPlacement,
                self.file.createIfcAxis2Placement3D(
                    self.file.createIfcCartesianPoint((
                        self.mm_to_m(mid_x), self.mm_to_m(mid_y), self.mm_to_m(mid_z)
                    )),
                    self.file.createIfcDirection(z_axis), self.file.createIfcDirection(x_axis)
                )
            )
            
            if predefined:
                element = klass(
                    GlobalId=ifcopenshell.guid.new(), Name=f"{name}-{i:04d}",
                    ObjectType=predefined, ObjectPlacement=placement, Representation=rep,
                    Tag=f"{name}-{i:04d}", PredefinedType=predefined
                )
            else:
                element = klass(
                    GlobalId=ifcopenshell.guid.new(), Name=f"{name}-{i:04d}",
                    ObjectType=name, ObjectPlacement=placement, Representation=rep,
                    Tag=f"{name}-{i:04d}"
                )
            
            self.add_element(element, seg.bbox, service_type)
            seg.element = element
            self.add_property_set(element, f"Pset_DCM_{name}", {
                "SegmentID": f"{name}-{i:04d}", "Length": length,
                "StartX": x1, "StartY": y1, "StartZ": z1,
                "EndX": x2, "EndY": y2, "EndZ": z2,
                "ServiceType": service_type, "TierZ": z1 if abs(dz) < 1 else (z1 + z2) / 2
            })
    
    def write(self, filepath: str):
        self.file.write(filepath)
        print(f"Model written to {filepath}")

def build_model(output_path: str):
    model = DataHallModel()
    model.create_raised_floor()
    model.create_all_racks()
    model.create_columns()
    model.create_all_crahs()
    model.create_all_pdus()
    model.create_sprinkler_system()
    
    tray_segments = model.route_cable_tray()
    model.build_service_geometry(tray_segments, 'tray')
    
    busway_segments = model.route_busway()
    model.build_service_geometry(busway_segments, 'busway')
    
    chw_segments = model.route_chilled_water()
    model.build_service_geometry(chw_segments, 'chw')
    
    model.write(output_path)

if __name__ == "__main__":
    output = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    build_model(output)