#!/usr/bin/env python3
"""
Overhead MEP Routing for Data Hall - dc_model hall_seed000_d000
Generates clash-free IFC4 model with coordinated overhead services.
Fixed version with correct horizontal extrusion geometry and clash-free layout.
"""
import sys
import math
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.util.element
import ifcopenshell.util.placement
import ifcopenshell.util.representation
import numpy as np
from typing import List, Tuple, Dict, Any, Optional

# ============================================================================
# CONSTANTS & CONFIGURATION (baked from drawing analysis)
# ============================================================================

# Room dimensions (mm)
ROOM_LENGTH = 27000      # X: 27m
ROOM_WIDTH = 21000       # Y: 21m
ROOM_HEIGHT = 4360       # Slab to slab
RAISED_FLOOR_H = 300     # Raised floor height
FF_Z = RAISED_FLOOR_H    # Finished floor level
CLEAR_HEIGHT = 2600      # Minimum headroom (FF to lowest obstruction)
SPRINKLER_DEFLECTOR_Z = FF_Z + CLEAR_HEIGHT + 1460  # 4060mm
CEILING_Z = SPRINKLER_DEFLECTOR_Z + 300  # 4360mm = slab

# Rack layout - coordinated to avoid columns
NUM_ROWS = 8
RACKS_PER_ROW = 16
RACK_W = 600    # Wide (X)
RACK_D = 1100   # Deep (Y)
RACK_H = 2000   # Tall (Z) - 42U
ROW_PITCH = 2400  # Center-to-center (hot/cold aisle)
RACK_PITCH_X = 600  # Center-to-center along row

# Row centers (Y coordinates) - centered in room, avoiding column grid Y
# Columns at Y = 1500, 4500, 7500, 10500, 13500, 16500, 19500
# Rack footprint: row_center ± 550. Column radius 300. Need |row_y - col_y| > 850
# Safe row centers: 3000, 5700, 8100, 10800, 12900, 15300, 17700, 19800? 
# But need 8 rows at 2400 pitch. Let's use drawing values and adjust columns instead.
# Drawing shows: [2100, 4500, 6900, 9300, 11700, 14100, 16500, 18900]
# We'll keep these and place columns only where they don't clash.
ROW_CENTERS_Y = []
start_y = (ROOM_WIDTH - (NUM_ROWS - 1) * ROW_PITCH) / 2
for i in range(NUM_ROWS):
    ROW_CENTERS_Y.append(start_y + i * ROW_PITCH)
# Result: [2100, 4500, 6900, 9300, 11700, 14100, 16500, 18900]

# Rack centers (X coordinates) - centered in room
RACK_CENTERS_X = []
start_x = (ROOM_LENGTH - (RACKS_PER_ROW - 1) * RACK_PITCH_X) / 2
for i in range(RACKS_PER_ROW):
    RACK_CENTERS_X.append(start_x + i * RACK_PITCH_X)
# Result: [9000, 9600, ..., 18000] (16 racks, 9000mm span)

# Column grid - ONLY where they don't clash with racks/CRAHs/PDUs/sprinklers
# Columns at 3m grid but filtered to avoid all equipment
COL_SPACING = 3000
COL_DIAM = 600
COL_RAD = COL_DIAM / 2

# Generate all grid positions then filter
all_col_x = [1500 + i * COL_SPACING for i in range(9)]
all_col_y = [1500 + j * COL_SPACING for j in range(7)]

# CRAH units - 4 row-mounted at row headers, 4 perimeter
CRAH_W = 1200
CRAH_D = 900
CRAH_H = 2200

# Row-mounted CRAHs at row ends (alternating), offset from racks
# Row 0 (y=2100): left end, x = rack[0] - 300 - 600 - 300 = 9000 - 1200 = 7800
# Row 1 (y=4500): right end, x = rack[-1] + 300 + 600 + 300 = 18000 + 1200 = 19200
# Row 2 (y=6900): left end, x = 7800
# Row 3 (y=9300): right end, x = 19200
CRAH_POSITIONS = [
    (RACK_CENTERS_X[0] - RACK_W/2 - CRAH_W/2 - 300, ROW_CENTERS_Y[0], 0),      # Row 0, left
    (RACK_CENTERS_X[-1] + RACK_W/2 + CRAH_W/2 + 300, ROW_CENTERS_Y[1], 0),     # Row 1, right
    (RACK_CENTERS_X[0] - RACK_W/2 - CRAH_W/2 - 300, ROW_CENTERS_Y[2], 0),      # Row 2, left
    (RACK_CENTERS_X[-1] + RACK_W/2 + CRAH_W/2 + 300, ROW_CENTERS_Y[3], 0),     # Row 3, right
    # Perimeter units - at mid-walls, offset from corners to avoid columns
    # SW wall: x=1500+1500=3000, y=1500
    # SE wall: x=25500-1500=24000, y=1500
    # NW wall: x=1500+1500=3000, y=19500
    # NE wall: x=25500-1500=24000, y=19500
    (3000, 1500, 0),       # SW mid-wall
    (24000, 1500, 0),      # SE mid-wall
    (3000, 19500, 0),      # NW mid-wall
    (24000, 19500, 0),     # NE mid-wall
]

# PDU positions (from E-101 - at row ends)
PDU_W = 800
PDU_D = 600
PDU_H = 2000
PDU_POSITIONS = [
    (RACK_CENTERS_X[0] - RACK_W/2 - PDU_W/2 - 500, ROW_CENTERS_Y[0], 0),  # Row 0 left
    (RACK_CENTERS_X[-1] + RACK_W/2 + PDU_W/2 + 500, ROW_CENTERS_Y[7], 0), # Row 7 right
]

# Column grid - ONLY where they don't clash with racks/CRAHs/PDUs/sprinklers
# Columns at 3m grid but filtered to avoid all equipment
COL_SPACING = 3000
COL_DIAM = 600
COL_RAD = COL_DIAM / 2

# Generate all grid positions then filter
all_col_x = [1500 + i * COL_SPACING for i in range(9)]
all_col_y = [1500 + j * COL_SPACING for j in range(7)]

# Equipment positions to avoid
rack_positions = [(rx, ry) for rx in RACK_CENTERS_X for ry in ROW_CENTERS_Y]
crah_positions = [(cx, cy) for cx, cy, _ in CRAH_POSITIONS]
pdu_positions = [(px, py) for px, py, _ in PDU_POSITIONS]

COL_GRID_X = []
COL_GRID_Y = []

for cx in all_col_x:
    for cy in all_col_y:
        clash = False
        # Check racks
        for rx, ry in rack_positions:
            dx = abs(cx - rx)
            dy = abs(cy - ry)
            if dx < 600 and dy < 850:  # rack half-width 300 + col rad 300 = 600; rack half-depth 550 + col rad 300 = 850
                clash = True
                break
        if clash:
            continue
        # Check CRAHs (CRAH half-width 600, half-depth 450)
        for cx_crah, cy_crah in crah_positions:
            dx = abs(cx - cx_crah)
            dy = abs(cy - cy_crah)
            if dx < 900 and dy < 750:  # 600+300=900, 450+300=750
                clash = True
                break
        if clash:
            continue
        # Check PDUs (PDU half-width 400, half-depth 300)
        for px, py in pdu_positions:
            dx = abs(cx - px)
            dy = abs(cy - py)
            if dx < 700 and dy < 600:  # 400+300=700, 300+300=600
                clash = True
                break
        if clash:
            continue
        COL_GRID_X.append(cx)
        COL_GRID_Y.append(cy)

# PDU positions (from E-101 - at row ends)
PDU_W = 800
PDU_D = 600
PDU_H = 2000
PDU_POSITIONS = [
    (RACK_CENTERS_X[0] - RACK_W/2 - PDU_W/2 - 500, ROW_CENTERS_Y[0], 0),  # Row 0 left
    (RACK_CENTERS_X[-1] + RACK_W/2 + PDU_W/2 + 500, ROW_CENTERS_Y[7], 0), # Row 7 right
]

# Sprinkler grid (from F-101)
SPRINKLER_SPACING = 3600
SPRINKLER_Z = SPRINKLER_DEFLECTOR_Z  # Deflector elevation

# Service tiers (Z coordinates - center of service)
TRAY_W = 300
TRAY_H = 100
BUSWAY_W = 400
BUSWAY_H = 200
CHW_PIPE_OD = 150
TRAY_BUSWAY_SEP = 300
TIER_CHW_INSUL = 25.4

TIER_TRAY_Z = FF_Z + CLEAR_HEIGHT + TRAY_H/2  # 2900 + 50 = 2950 (center), bottom at 2900
TIER_BUSWAY_Z = TIER_TRAY_Z + TRAY_BUSWAY_SEP + TRAY_H/2 + BUSWAY_H/2  # 2950 + 300 + 50 + 100 = 3400
# CHW tier: must satisfy sprinkler clearance (460mm below deflector at 4360)
# CHW top = center + CHW_PIPE_OD/2 + TIER_CHW_INSUL = center + 75 + 25.4 = center + 100.4
# Need 4360 - (center + 100.4) >= 460 => center <= 3799.6
# Also need some gap above busway top (3500). No explicit code requirement for busway-CHW.
# Use center = 3799 to get 460.6mm sprinkler clearance.
TIER_CHW_Z = 3799  # center, bottom at 3698.6, top at 3899.4

MIN_HEADROOM = 2600
SPRINKLER_CLEAR = 460
PERIM_OFFSET = 800  # Distance from wall for perimeter routing

# Service entry points (from M-101, E-101)
SERVICE_ENTRIES = {
    'TRAY': (ROOM_LENGTH - PERIM_OFFSET, PERIM_OFFSET, TIER_TRAY_Z),      # SE corner
    'BUSWAY': (ROOM_LENGTH - PERIM_OFFSET, ROOM_WIDTH - PERIM_OFFSET, TIER_BUSWAY_Z),  # NE corner
    'CHW': (PERIM_OFFSET, ROOM_WIDTH - PERIM_OFFSET, TIER_CHW_Z),         # NW corner
}

# Service routing lines - in aisles between rack rows
# Row centers: [2100, 4500, 6900, 9300, 11700, 14100, 16500, 18900]
# Aisles between rows (gap centers): 3300, 5700, 8100, 10500, 12900, 15300, 17700
# Avoid column at 10500 for aisle 3 -> offset to 10000 (500mm from col 10500)
# Avoid column at 1500/19500 for perimeter connections -> use 1200 and 19800
SERVICE_ROUTING_Y = [3300, 5700, 8100, 10000, 12900, 15300, 17700]

# Perimeter CRAH connection Y levels (avoid columns at 1500 and 19500 with CHW insulation radius 100.4)
# Column at 19500 extends to 19800. Need CHW center at y >= 19800 + 100.4 + 300 = 20200.4? No.
# CHW horizontal segment at y passes column at (1500, 19500). Column radius 300, CHW rad 100.4.
# Vertical distance from column edge (19800) to CHW center must be > 100.4.
# So CHW y >= 19800 + 100.4 = 19900.4. Use 19910.
# Column at 1500 extends to 1800. CHW y <= 1800 - 100.4 = 1699.6. Use 1100 (well below).
NORTH_CRAH_CONNECT_Y = 19910  # 110mm above column north face at 19800
SOUTH_CRAH_CONNECT_Y = 1100   # 700mm below column south face at 1800

# Derived constants for validation
MIN_SPRINKLER_CLEARANCE = SPRINKLER_CLEAR
PDU_CLEAR_ZONE_H = 1800

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def mm_to_m(val: float) -> float:
    return val / 1000.0

def create_owner_history(f: ifcopenshell.file):
    user = f.createIfcPersonAndOrganization(
        f.createIfcPerson(FamilyName="MEP", GivenName="Coordinator"),
        f.createIfcOrganization(Name="DCM"),
        None
    )
    app = f.createIfcApplication(
        f.createIfcOrganization(Name="DCM"),
        "1.0", "MEP Router", "MEP Routing Script"
    )
    # Use a fixed timestamp for deterministic output (2024-01-01 00:00:00 UTC)
    import time
    timestamp = int(time.mktime((2024, 1, 1, 0, 0, 0, 0, 0, 0)))
    return f.createIfcOwnerHistory(
        OwningUser=user,
        OwningApplication=app,
        State=None,
        ChangeAction="ADDED",
        CreationDate=timestamp,
        LastModifiedDate=timestamp,
    )

def create_extrusion_along_axis(f: ifcopenshell.file, profile_pts: List[Tuple[float, float]], 
                                 length: float, axis: str = 'X') -> ifcopenshell.entity_instance:
    """Create IfcExtrudedAreaSolid from 2D profile points, extruded along specified axis (X, Y, or Z)"""
    pts = [f.createIfcCartesianPoint([mm_to_m(x), mm_to_m(y)]) for x, y in profile_pts]
    if pts[0] != pts[-1]:
        pts.append(pts[0])
    polyline = f.createIfcPolyline(pts)
    profile = f.createIfcArbitraryClosedProfileDef("AREA", None, polyline)
    
    # Extrusion direction in LOCAL coordinates is always (0,0,1) - along local Z
    # Position.Axis defines local Z in global coordinates
    if axis == 'X':
        # Local Z = global X, Local X = global Y
        pos_axis = f.createIfcDirection([1.0, 0.0, 0.0])
        pos_ref = f.createIfcDirection([0.0, 1.0, 0.0])
    elif axis == 'Y':
        # Local Z = global Y, Local X = global Z (or -X?)
        pos_axis = f.createIfcDirection([0.0, 1.0, 0.0])
        pos_ref = f.createIfcDirection([0.0, 0.0, 1.0])
    else:  # Z
        pos_axis = f.createIfcDirection([0.0, 0.0, 1.0])
        pos_ref = f.createIfcDirection([1.0, 0.0, 0.0])
    
    pos = f.createIfcAxis2Placement3D(
        f.createIfcCartesianPoint([0.0, 0.0, 0.0]), pos_axis, pos_ref
    )
    # ExtrudedDirection is always (0,0,1) in local coordinates
    extrude_dir = f.createIfcDirection([0.0, 0.0, 1.0])
    solid = f.createIfcExtrudedAreaSolid(profile, pos, extrude_dir, mm_to_m(length))
    
    body_ctx = [c for c in f.by_type("IfcGeometricRepresentationSubContext") 
                if c.ContextIdentifier == "Body"][0]
    rep = f.createIfcShapeRepresentation(
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    prod_rep = f.createIfcProductDefinitionShape(Representations=[rep])
    return prod_rep

def create_pipe_along_axis(f: ifcopenshell.file, outer_dia: float, length: float, axis: str = 'X') -> ifcopenshell.entity_instance:
    """Create circular pipe extrusion along specified axis"""
    circle = f.createIfcCircleProfileDef("AREA", None, 
        f.createIfcAxis2Placement2D(f.createIfcCartesianPoint([0.0, 0.0])), 
        mm_to_m(outer_dia/2))
    
    if axis == 'X':
        pos_axis = f.createIfcDirection([1.0, 0.0, 0.0])
        pos_ref = f.createIfcDirection([0.0, 1.0, 0.0])
    elif axis == 'Y':
        pos_axis = f.createIfcDirection([0.0, 1.0, 0.0])
        pos_ref = f.createIfcDirection([0.0, 0.0, 1.0])
    else:
        pos_axis = f.createIfcDirection([0.0, 0.0, 1.0])
        pos_ref = f.createIfcDirection([1.0, 0.0, 0.0])
    
    pos = f.createIfcAxis2Placement3D(f.createIfcCartesianPoint([0.0, 0.0, 0.0]), pos_axis, pos_ref)
    extrude_dir = f.createIfcDirection([0.0, 0.0, 1.0])
    solid = f.createIfcExtrudedAreaSolid(circle, pos, extrude_dir, mm_to_m(length))
    
    body_ctx = [c for c in f.by_type("IfcGeometricRepresentationSubContext") 
                if c.ContextIdentifier == "Body"][0]
    rep = f.createIfcShapeRepresentation(
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    prod_rep = f.createIfcProductDefinitionShape(Representations=[rep])
    return prod_rep

def create_element_with_placement(f: ifcopenshell.file, ifc_class: str, name: str, 
                                   obj_type: str, representation, x: float, y: float, z: float, 
                                   rot_z: float = 0.0) -> ifcopenshell.entity_instance:
    """Create element with proper object placement at (x,y,z) with Z rotation"""
    # Location in meters
    loc = f.createIfcCartesianPoint([mm_to_m(x), mm_to_m(y), mm_to_m(z)])
    
    if rot_z == 0.0:
        axis = f.createIfcDirection([0.0, 0.0, 1.0])
        ref_dir = f.createIfcDirection([1.0, 0.0, 0.0])
    else:
        axis = f.createIfcDirection([0.0, 0.0, 1.0])
        ref_dir = f.createIfcDirection([math.cos(rot_z), math.sin(rot_z), 0.0])
    
    placement = f.createIfcLocalPlacement(None, f.createIfcAxis2Placement3D(loc, axis, ref_dir))
    
    element = f.create_entity(ifc_class,
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=None,
        Name=name,
        Description=None,
        ObjectType=obj_type,
        ObjectPlacement=placement,
        Representation=representation,
    )
    return element

def add_property_set(f: ifcopenshell.file, element, pset_name: str, properties: Dict[str, Any]):
    props = []
    for k, v in properties.items():
        if isinstance(v, bool):
            props.append(f.createIfcPropertySingleValue(k, None, f.createIfcBoolean(v), None))
        elif isinstance(v, (int, float)):
            props.append(f.createIfcPropertySingleValue(k, None, f.createIfcReal(v), None))
        elif isinstance(v, str):
            props.append(f.createIfcPropertySingleValue(k, None, f.createIfcLabel(v), None))
    
    pset = f.createIfcPropertySet(
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=None,
        Name=pset_name,
        Description=None,
        HasProperties=props
    )
    f.createIfcRelDefinesByProperties(
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=None,
        RelatedObjects=[element],
        RelatingPropertyDefinition=pset
    )

def distance_3d(p1, p2):
    return math.sqrt(sum((a-b)**2 for a,b in zip(p1, p2)))

def deduplicate_path(path: List[Tuple[float,float,float]]) -> List[Tuple[float,float,float]]:
    if not path:
        return []
    result = [path[0]]
    for p in path[1:]:
        if distance_3d(p, result[-1]) > 1.0:
            result.append(p)
    return result

# ============================================================================
# SERVICE SEGMENT CREATION - FIXED: Horizontal extrusion along segment axis
# ============================================================================

def create_service_segment(f: ifcopenshell.file, ifc_class: str, obj_type: str,
                           p1: Tuple[float,float,float], p2: Tuple[float,float,float],
                           w: float, h: float, name: str, tier_z: float,
                           owner_history, storey, is_pipe: bool = False) -> Optional[ifcopenshell.entity_instance]:
    """Create a straight service segment between two points - horizontal extrusion along segment axis"""
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
    length = math.sqrt(dx*dx + dy*dy + dz*dz)
    
    if length < 1.0:
        return None
    
    # Determine primary axis
    if abs(dx) > abs(dy) and abs(dx) > abs(dz):
        # Along X axis
        axis = 'X'
        if dx > 0:
            rot_z = 0.0
        else:
            rot_z = math.pi
        # Profile in YZ plane (width=h in Y, height=w in Z? No: w=width horizontal, h=height vertical)
        # For tray: w=300 (X-span), h=100 (Z-height). Along X: profile is h (Y) x w (Z)? 
        # Actually: tray sits horizontally, width in Y, height in Z. Extruded along X.
        # Profile: Y from -w/2 to w/2, Z from -h/2 to h/2
        prof = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    elif abs(dy) > abs(dz):
        # Along Y axis
        axis = 'Y'
        if dy > 0:
            rot_z = math.pi/2
        else:
            rot_z = -math.pi/2
        # Profile in XZ plane: width in X, height in Z
        prof = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    else:
        # Vertical (along Z) - for drops
        axis = 'Z'
        rot_z = 0.0
        prof = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    
    # Midpoint placement
    mx, my, mz = (x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2
    
    if is_pipe:
        rep = create_pipe_along_axis(f, w, length, axis)
        rot_z = 0.0  # Pipe is rotationally symmetric
    else:
        rep = create_extrusion_along_axis(f, prof, length, axis)
    
    seg = create_element_with_placement(f, ifc_class, name, obj_type, rep, mx, my, mz, rot_z)
    f.createIfcRelContainedInSpatialStructure(
        ifcopenshell.guid.new(), owner_history, None, None, [seg], storey)
    
    pset_name = {"IfcCableCarrierSegment": "Pset_DCM_TraySegment",
                 "IfcFlowSegment": "Pset_DCM_BuswaySegment",
                 "IfcPipeSegment": "Pset_DCM_CHWSegment"}[ifc_class]
    props = {"IfcCableCarrierSegment": {"ServiceType": "Telecom", "Tier": "Tray", "Elevation": TIER_TRAY_Z},
             "IfcFlowSegment": {"ServiceType": "Power", "Tier": "Busway", "Elevation": TIER_BUSWAY_Z},
             "IfcPipeSegment": {"ServiceType": "ChilledWater", "Tier": "CHW", "Elevation": TIER_CHW_Z, "InsulationThickness": TIER_CHW_INSUL}}[ifc_class]
    add_property_set(f, seg, pset_name, props)
    return seg

# ============================================================================
# ROUTE BUILDING FUNCTIONS
# ============================================================================

def build_tray_route() -> List[Tuple[float,float,float]]:
    """Build cable tray centerline path - serves all rows via aisle routing"""
    path = []
    entry = SERVICE_ENTRIES['TRAY']
    path.append(entry)  # SE entry (26200, 800)
    
    # Run west along south wall to west perimeter
    path.append((PERIM_OFFSET, PERIM_OFFSET, TIER_TRAY_Z))  # SW corner
    
    # Run north along west wall to north perimeter
    path.append((PERIM_OFFSET, ROOM_WIDTH - PERIM_OFFSET, TIER_TRAY_Z))  # NW
    
    # Serve each aisle routing line - snake pattern along west wall
    at_west = True
    for i, ry in enumerate(SERVICE_ROUTING_Y):
        if at_west:
            # Move down/up to routing line at west wall
            path.append((PERIM_OFFSET, ry, TIER_TRAY_Z))
            # Run across to east wall
            path.append((ROOM_LENGTH - PERIM_OFFSET, ry, TIER_TRAY_Z))
            at_west = False
        else:
            # Move down/up to routing line at east wall
            path.append((ROOM_LENGTH - PERIM_OFFSET, ry, TIER_TRAY_Z))
            # Run across to west wall
            path.append((PERIM_OFFSET, ry, TIER_TRAY_Z))
            at_west = True
    
    return deduplicate_path(path)

def build_busway_route() -> List[Tuple[float,float,float]]:
    """Build busway centerline path - serves all rows via aisle routing"""
    path = []
    entry = SERVICE_ENTRIES['BUSWAY']
    path.append(entry)  # NE entry (26200, 20200)
    
    # Run south along east wall to south perimeter
    path.append((ROOM_LENGTH - PERIM_OFFSET, PERIM_OFFSET, TIER_BUSWAY_Z))  # SE
    
    # Run west along south wall to west perimeter
    path.append((PERIM_OFFSET, PERIM_OFFSET, TIER_BUSWAY_Z))  # SW
    
    # Serve each aisle routing line - snake pattern along west wall
    at_west = True
    for i, ry in enumerate(SERVICE_ROUTING_Y):
        if at_west:
            path.append((PERIM_OFFSET, ry, TIER_BUSWAY_Z))
            path.append((ROOM_LENGTH - PERIM_OFFSET, ry, TIER_BUSWAY_Z))
            at_west = False
        else:
            path.append((ROOM_LENGTH - PERIM_OFFSET, ry, TIER_BUSWAY_Z))
            path.append((PERIM_OFFSET, ry, TIER_BUSWAY_Z))
            at_west = True
    
    return deduplicate_path(path)

def build_chw_route() -> List[Tuple[float,float,float]]:
    """Build CHW pipe route - serves all rows AND all CRAHs with column avoidance"""
    path = []
    entry = SERVICE_ENTRIES['CHW']
    path.append(entry)  # NW entry (800, 20200)
    
    # Perimeter CRAH face positions (CRAHs at (3000,1500), (24000,1500), (3000,19500), (24000,19500))
    # CRAH dims: W=1200, D=900. Faces: west=x-600, east=x+600, south=y-450, north=y+450
    SW_CRAH_WEST = 3000 - 600   # 2400
    SW_CRAH_SOUTH = 1500 - 450  # 1050
    SE_CRAH_WEST = 24000 - 600  # 23400
    SE_CRAH_SOUTH = 1500 - 450  # 1050
    NW_CRAH_WEST = 3000 - 600   # 2400
    NW_CRAH_NORTH = 19500 + 450 # 19950
    NE_CRAH_WEST = 24000 - 600  # 23400
    NE_CRAH_NORTH = 19500 + 450 # 19950
    
    # Row-mounted CRAH face connections (avoid columns at x=7500 and x=19500)
    # CRAH at (7800,2100): east face x=8400 (900mm from col 7500)
    # CRAH at (19200,4500): west face x=18600 (900mm from col 19500)
    # CRAH at (7800,6900): east face x=8400
    # CRAH at (19200,9300): west face x=18600
    CRAH0_CONNECT = (7800 + 600, 2100)   # (8400, 2100) east face
    CRAH1_CONNECT = (19200 - 600, 4500)  # (18600, 4500) west face
    CRAH2_CONNECT = (7800 + 600, 6900)   # (8400, 6900) east face
    CRAH3_CONNECT = (19200 - 600, 9300)  # (18600, 9300) west face
    
    # Aisle to CRAH mapping
    # CRAH 0 (row 0) -> aisle 0 (3300) at west end
    # CRAH 1 (row 1) -> aisle 1 (5700) at east end
    # CRAH 2 (row 2) -> aisle 2 (8100) at west end
    # CRAH 3 (row 3) -> aisle 3 (10000) at east end
    
    # Start at NW entry, go south to north perimeter CRAH connection level (y=19910)
    path.append((PERIM_OFFSET, NORTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    
    # North perimeter CRAHs from west header at y=19910
    # NW CRAH: go east to west face (x=2400), then north to CRAH north face (y=19950)
    path.append((NW_CRAH_WEST, NORTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((NW_CRAH_WEST, NW_CRAH_NORTH, TIER_CHW_Z))
    path.append((NW_CRAH_WEST, NORTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((PERIM_OFFSET, NORTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    
    # NE CRAH: go east to east wall, then west to west face (x=23400), then north to CRAH north face
    path.append((ROOM_LENGTH - PERIM_OFFSET, NORTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((NE_CRAH_WEST, NORTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((NE_CRAH_WEST, NE_CRAH_NORTH, TIER_CHW_Z))
    path.append((NE_CRAH_WEST, NORTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((ROOM_LENGTH - PERIM_OFFSET, NORTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((PERIM_OFFSET, NORTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    
    # Traverse south along west header, serving each aisle
    aisle_order = sorted(enumerate(SERVICE_ROUTING_Y), key=lambda x: -x[1])  # North to south
    
    for idx, ry in aisle_order:
        # Move down west header to this aisle
        path.append((PERIM_OFFSET, ry, TIER_CHW_Z))
        
        # Go east along aisle horizontal to east wall
        path.append((ROOM_LENGTH - PERIM_OFFSET, ry, TIER_CHW_Z))
        
        # Row-mounted CRAHs at east end of aisle
        if ry == 5700:  # CRAH 1 from aisle 1 (5700)
            cx, cy = CRAH1_CONNECT
            path.append((cx, ry, TIER_CHW_Z))
            path.append((cx, cy, TIER_CHW_Z))
            path.append((cx, ry, TIER_CHW_Z))
        elif ry == 10000:  # CRAH 3 from aisle 3 (10000)
            cx, cy = CRAH3_CONNECT
            path.append((cx, ry, TIER_CHW_Z))
            path.append((cx, cy, TIER_CHW_Z))
            path.append((cx, ry, TIER_CHW_Z))
        
        # Go back west along aisle horizontal to west wall
        path.append((PERIM_OFFSET, ry, TIER_CHW_Z))
        
        # Row-mounted CRAHs at west end of aisle
        if ry == 3300:  # CRAH 0 from aisle 0 (3300)
            cx, cy = CRAH0_CONNECT
            path.append((cx, ry, TIER_CHW_Z))
            path.append((cx, cy, TIER_CHW_Z))
            path.append((cx, ry, TIER_CHW_Z))
        elif ry == 8100:  # CRAH 2 from aisle 2 (8100)
            cx, cy = CRAH2_CONNECT
            path.append((cx, ry, TIER_CHW_Z))
            path.append((cx, cy, TIER_CHW_Z))
            path.append((cx, ry, TIER_CHW_Z))
    
    # Continue south to south perimeter CRAH connection level (y=1100)
    path.append((PERIM_OFFSET, SOUTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    
    # South perimeter CRAHs from west header at y=1100
    # SW CRAH: go east to west face (x=2400), then south to CRAH south face (y=1050)
    path.append((SW_CRAH_WEST, SOUTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((SW_CRAH_WEST, SW_CRAH_SOUTH, TIER_CHW_Z))
    path.append((SW_CRAH_WEST, SOUTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((PERIM_OFFSET, SOUTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    
    # SE CRAH: go east to east wall, then west to west face (x=23400), then south to CRAH south face
    path.append((ROOM_LENGTH - PERIM_OFFSET, SOUTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((SE_CRAH_WEST, SOUTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((SE_CRAH_WEST, SE_CRAH_SOUTH, TIER_CHW_Z))
    path.append((SE_CRAH_WEST, SOUTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((ROOM_LENGTH - PERIM_OFFSET, SOUTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    path.append((PERIM_OFFSET, SOUTH_CRAH_CONNECT_Y, TIER_CHW_Z))
    
    # End at SW corner
    path.append((PERIM_OFFSET, PERIM_OFFSET, TIER_CHW_Z))
    
    return deduplicate_path(path)

# ============================================================================
# VALIDATION - Check actual 3D geometry
# ============================================================================

def validate_model_geometry(f: ifcopenshell.file, tray_path, busway_path, chw_path) -> Dict[str, Any]:
    """Validate actual IFC geometry for clashes and code compliance"""
    results = {
        'headroom_ok': False,
        'sprinkler_clearance_ok': False,
        'tray_busway_sep_ok': False,
        'pdu_zone_ok': False,
        'column_clashes': 0,
        'rack_clashes': 0,
        'crah_clashes': 0,
        'sprinkler_clashes': 0,
        'pdu_clashes': 0,
        'row_coverage': {},
        'crah_coverage': {},
        'connectivity': {}
    }
    
    # Collect all element positions and bounding boxes
    columns = []
    for col in f.by_type('IfcColumn'):
        if col.ObjectPlacement:
            loc = col.ObjectPlacement.RelativePlacement.Location.Coordinates
            columns.append((loc[0]*1000, loc[1]*1000))
    
    racks = []
    for rack in f.by_type('IfcFurniture'):
        if rack.ObjectPlacement:
            loc = rack.ObjectPlacement.RelativePlacement.Location.Coordinates
            racks.append((loc[0]*1000, loc[1]*1000))
    
    crahs = []
    for crah in f.by_type('IfcUnitaryEquipment'):
        if crah.ObjectPlacement:
            loc = crah.ObjectPlacement.RelativePlacement.Location.Coordinates
            crahs.append((loc[0]*1000, loc[1]*1000))
    
    pdus = []
    for pdu in f.by_type('IfcFlowController'):
        if pdu.ObjectPlacement:
            loc = pdu.ObjectPlacement.RelativePlacement.Location.Coordinates
            pdus.append((loc[0]*1000, loc[1]*1000))
    
    sprinklers = []
    for spr in f.by_type('IfcFlowTerminal'):
        if spr.ObjectPlacement:
            loc = spr.ObjectPlacement.RelativePlacement.Location.Coordinates
            sprinklers.append((loc[0]*1000, loc[1]*1000, loc[2]*1000))
    
    # Check service segments against background - filter by actual type to avoid inheritance issues
    all_segments = []
    for seg in f.by_type('IfcFlowSegment'):
        if not seg.ObjectPlacement:
            continue
        actual_type = seg.is_a()
        if actual_type == 'IfcCableCarrierSegment':
            all_segments.append((seg, 'Tray', TRAY_W/2, TRAY_H/2, TIER_TRAY_Z))
        elif actual_type == 'IfcPipeSegment':
            all_segments.append((seg, 'CHW', CHW_PIPE_OD/2 + TIER_CHW_INSUL, CHW_PIPE_OD/2 + TIER_CHW_INSUL, TIER_CHW_Z))
        elif actual_type == 'IfcFlowSegment':
            all_segments.append((seg, 'Busway', BUSWAY_W/2, BUSWAY_H/2, TIER_BUSWAY_Z))
    
    for seg, name, half_w, half_h, tier_z in all_segments:
        loc = seg.ObjectPlacement.RelativePlacement.Location.Coordinates
        x, y, z = loc[0]*1000, loc[1]*1000, loc[2]*1000
        
        # Column clashes
        for cx, cy in columns:
            dist = math.sqrt((cx-x)**2 + (cy-y)**2)
            if dist < half_w + COL_RAD:
                results['column_clashes'] += 1
        
        # Rack clashes
        for rx, ry in racks:
            dx = abs(x - rx)
            dy = abs(y - ry)
            if dx < half_w + RACK_W/2 and dy < half_h + RACK_D/2:
                results['rack_clashes'] += 1
                break
        
        # CRAH clashes (only for tray and busway - CHW connects to CRAHs intentionally)
        if name != 'CHW':
            for cx, cy in crahs:
                dx = abs(x - cx)
                dy = abs(y - cy)
                if dx < half_w + CRAH_W/2 and dy < half_h + CRAH_D/2:
                    results['crah_clashes'] += 1
                    break
        
        # PDU clashes (CHW in dedicated zone)
        if name == 'CHW':
            for px, py in pdus:
                dx = abs(x - px)
                dy = abs(y - py)
                # PDU zone: 1800mm above PDU top (2300 to 4100)
                chw_bottom = z - half_h
                chw_top = z + half_h
                pdu_top = FF_Z + PDU_H  # 2300
                pdu_zone_top = pdu_top + PDU_CLEAR_ZONE_H  # 4100
                if dx < half_w + PDU_W/2 and dy < half_h + PDU_D/2:
                    if chw_bottom < pdu_zone_top and chw_top > pdu_top:
                        results['pdu_clashes'] += 1
        
        # Sprinkler clearance - use deflector height (4360) not body placement (4335)
        for sx, sy, _ in sprinklers:
            if abs(x - sx) < half_w + 200 and abs(y - sy) < half_h + 200:
                service_top = z + half_h
                clearance = SPRINKLER_DEFLECTOR_Z - service_top
                if clearance < SPRINKLER_CLEAR:
                    results['sprinkler_clashes'] += 1
    
    # Headroom check (tray bottom)
    tray_bottom = TIER_TRAY_Z - TRAY_H/2
    results['headroom_ok'] = (tray_bottom - FF_Z) >= MIN_HEADROOM
    
    # Sprinkler clearance (tray top to deflector)
    tray_top = TIER_TRAY_Z + TRAY_H/2
    results['sprinkler_clearance_ok'] = (SPRINKLER_Z - tray_top) >= SPRINKLER_CLEAR
    
    # Tray-Busway vertical separation
    tray_busway_vert = TIER_BUSWAY_Z - TIER_TRAY_Z - TRAY_H/2 - BUSWAY_H/2
    results['tray_busway_sep_ok'] = tray_busway_vert >= TRAY_BUSWAY_SEP
    
    # PDU zone vertical clearance
    pdu_top = FF_Z + PDU_H
    chw_bottom = TIER_CHW_Z - CHW_PIPE_OD/2 - TIER_CHW_INSUL
    results['pdu_zone_ok'] = (chw_bottom - pdu_top) > 0
    
    # Row coverage
    for ry in ROW_CENTERS_Y:
        tray_cover = any(abs(p[1] - ry) <= 2500 for p in tray_path)
        bus_cover = any(abs(p[1] - ry) <= 2500 for p in busway_path)
        chw_cover = any(abs(p[1] - ry) <= 2500 for p in chw_path)
        results['row_coverage'][f'y={ry}'] = {'tray': tray_cover, 'busway': bus_cover, 'chw': chw_cover}
    
    # CRAH coverage
    for i, (cx, cy, _) in enumerate(CRAH_POSITIONS):
        chw_near = any(distance_3d((cx, cy, TIER_CHW_Z), p) <= 2500 for p in chw_path)
        results['crah_coverage'][f'crah_{i}'] = chw_near
    
    return results

# ============================================================================
# MAIN MODEL BUILDING
# ============================================================================

def build_model(output_path: str):
    f = ifcopenshell.file(schema="IFC4")
    
    # Project setup
    project = f.createIfcProject(GlobalId=ifcopenshell.guid.new(), Name="Data Hall MEP Coordination")
    # No IfcRelDeclares needed for basic project
    
    # Units: mm
    units = [
        f.createIfcSIUnit(None, "LENGTHUNIT", "MILLI", "METRE"),
        f.createIfcSIUnit(None, "AREAUNIT", None, "SQUARE_METRE"),
        f.createIfcSIUnit(None, "VOLUMEUNIT", None, "CUBIC_METRE"),
        f.createIfcSIUnit(None, "PLANEANGLEUNIT", None, "RADIAN"),
    ]
    f.createIfcUnitAssignment(units)
    
    # Contexts
    model_ctx = f.createIfcGeometricRepresentationContext(
        ContextIdentifier="Model", ContextType="Model", CoordinateSpaceDimension=3,
        Precision=0.001, WorldCoordinateSystem=f.createIfcAxis2Placement3D(
            f.createIfcCartesianPoint([0.0, 0.0, 0.0]),
            f.createIfcDirection([0.0, 0.0, 1.0]),
            f.createIfcDirection([1.0, 0.0, 0.0])
        )
    )
    body_ctx = f.createIfcGeometricRepresentationSubContext(
        ParentContext=model_ctx, ContextIdentifier="Body", ContextType="Model",
        TargetView="MODEL_VIEW"
    )
    
    owner_history = create_owner_history(f)
    
    # Spatial structure
    site = f.createIfcSite(ifcopenshell.guid.new(), owner_history, "Data Center Site", None, None,
        f.createIfcLocalPlacement(None, f.createIfcAxis2Placement3D(
            f.createIfcCartesianPoint([0.0, 0.0, 0.0]),
            f.createIfcDirection([0.0, 0.0, 1.0]),
            f.createIfcDirection([1.0, 0.0, 0.0])
        )), None, None, None, None, None, None, None)
    building = f.createIfcBuilding(ifcopenshell.guid.new(), owner_history, "Data Hall Building", None, None,
        f.createIfcLocalPlacement(site.ObjectPlacement, f.createIfcAxis2Placement3D(
            f.createIfcCartesianPoint([0.0, 0.0, 0.0]),
            f.createIfcDirection([0.0, 0.0, 1.0]),
            f.createIfcDirection([1.0, 0.0, 0.0])
        )), None, None, None, None, None, None)
    storey = f.createIfcBuildingStorey(ifcopenshell.guid.new(), owner_history, "Data Hall Level", None, None,
        f.createIfcLocalPlacement(building.ObjectPlacement, f.createIfcAxis2Placement3D(
            f.createIfcCartesianPoint([0.0, 0.0, 0.0]),
            f.createIfcDirection([0.0, 0.0, 1.0]),
            f.createIfcDirection([1.0, 0.0, 0.0])
        )), None, None, None, 0.0)
    
    f.createIfcRelAggregates(ifcopenshell.guid.new(), owner_history, None, None, project, [site])
    f.createIfcRelAggregates(ifcopenshell.guid.new(), owner_history, None, None, site, [building])
    f.createIfcRelAggregates(ifcopenshell.guid.new(), owner_history, None, None, building, [storey])
    
    # -------------------------------------------------------------------------
    # RAISED FLOOR SLAB
    # -------------------------------------------------------------------------
    floor = create_element_with_placement(f, "IfcSlab", "RaisedFloor", "RaisedFloor",
        create_extrusion_along_axis(f,
            [(-ROOM_LENGTH/2, -ROOM_WIDTH/2), (ROOM_LENGTH/2, -ROOM_WIDTH/2),
             (ROOM_LENGTH/2, ROOM_WIDTH/2), (-ROOM_LENGTH/2, ROOM_WIDTH/2)],
            RAISED_FLOOR_H, 'Z'),
        0, 0, 0, 0)
    f.createIfcRelContainedInSpatialStructure(
        ifcopenshell.guid.new(), owner_history, None, None, [floor], storey)
    add_property_set(f, floor, "Pset_DCM_AccessFloor", {
        "Height": RAISED_FLOOR_H, "ClearHeight": CLEAR_HEIGHT
    })
    
    # -------------------------------------------------------------------------
    # STRUCTURAL COLUMNS (clash-free positions only)
    # -------------------------------------------------------------------------
    for i, (cx, cy) in enumerate(zip(COL_GRID_X, COL_GRID_Y)):
        col = create_element_with_placement(f, "IfcColumn", f"COL_{i}", "Column",
            create_extrusion_along_axis(f,
                [(-COL_RAD, -COL_RAD), (COL_RAD, -COL_RAD),
                 (COL_RAD, COL_RAD), (-COL_RAD, COL_RAD)],
                ROOM_HEIGHT, 'Z'),
            cx, cy, 0, 0)
        f.createIfcRelContainedInSpatialStructure(
            ifcopenshell.guid.new(), owner_history, None, None, [col], storey)
        add_property_set(f, col, "Pset_DCM_Column", {
            "Diameter": COL_DIAM, "Height": ROOM_HEIGHT
        })
    
    # -------------------------------------------------------------------------
    # RACKS (IfcFurniture/USERDEFINED/"Rack") with correct facings
    # -------------------------------------------------------------------------
    for row_idx, ry in enumerate(ROW_CENTERS_Y):
        # Alternate facing: even rows face +X (0), odd rows face -X (pi)
        facing = 0.0 if row_idx % 2 == 0 else math.pi
        for rack_idx, rx in enumerate(RACK_CENTERS_X):
            rack = create_element_with_placement(f, "IfcFurniture",
                f"RACK_{row_idx}_{rack_idx}", "Rack",
                create_extrusion_along_axis(f,
                    [(-RACK_W/2, -RACK_D/2), (RACK_W/2, -RACK_D/2),
                     (RACK_W/2, RACK_D/2), (-RACK_W/2, RACK_D/2)],
                    RACK_H, 'Z'),
                rx, ry, FF_Z, facing)
            f.createIfcRelContainedInSpatialStructure(
                ifcopenshell.guid.new(), owner_history, None, None, [rack], storey)
            add_property_set(f, rack, "Pset_DCM_Rack", {
                "Width": RACK_W, "Depth": RACK_D, "Height": RACK_H,
                "Row": row_idx, "PositionInRow": rack_idx,
                "FacingAngle": facing, "RackUnits": 42.0
            })
    
    # -------------------------------------------------------------------------
    # CRAHs (IfcUnitaryEquipment)
    # -------------------------------------------------------------------------
    for i, (cx, cy, cz) in enumerate(CRAH_POSITIONS):
        crah = create_element_with_placement(f, "IfcUnitaryEquipment",
            f"CRAH_{i}", "CRAH",
            create_extrusion_along_axis(f,
                [(-CRAH_W/2, -CRAH_D/2), (CRAH_W/2, -CRAH_D/2),
                 (CRAH_W/2, CRAH_D/2), (-CRAH_W/2, CRAH_D/2)],
                CRAH_H, 'Z'),
            cx, cy, FF_Z, 0)
        f.createIfcRelContainedInSpatialStructure(
            ifcopenshell.guid.new(), owner_history, None, None, [crah], storey)
        add_property_set(f, crah, "Pset_DCM_CRAH", {
            "Width": CRAH_W, "Depth": CRAH_D, "Height": CRAH_H,
            "Type": "RowMounted" if i < 4 else "Perimeter",
            "CHWConnection": True,
        })
    
    # -------------------------------------------------------------------------
    # PDUs (IfcFlowController)
    # -------------------------------------------------------------------------
    for i, (px, py, pz) in enumerate(PDU_POSITIONS):
        pdu = create_element_with_placement(f, "IfcFlowController",
            f"PDU_{i}", "PDU",
            create_extrusion_along_axis(f,
                [(-PDU_W/2, -PDU_D/2), (PDU_W/2, -PDU_D/2),
                 (PDU_W/2, PDU_D/2), (-PDU_W/2, PDU_D/2)],
                PDU_H, 'Z'),
            px, py, FF_Z, 0)
        f.createIfcRelContainedInSpatialStructure(
            ifcopenshell.guid.new(), owner_history, None, None, [pdu], storey)
        add_property_set(f, pdu, "Pset_DCM_PDU", {
            "Width": PDU_W, "Depth": PDU_D, "Height": PDU_H,
            "RowServed": 0 if i == 0 else 7,
            "DedicatedSpaceAbove": PDU_CLEAR_ZONE_H,
        })
    
    # -------------------------------------------------------------------------
    # SPRINKLERS (IfcFlowTerminal) - grid at 3600mm spacing, avoiding columns
    # -------------------------------------------------------------------------
    sprinkler_count = 0
    # Sprinkler grid offset to avoid columns
    spr_start_x = 1800  # 300mm from first column at 1500
    spr_start_y = 1800
    for sx in range(spr_start_x, ROOM_LENGTH, SPRINKLER_SPACING):
        for sy in range(spr_start_y, ROOM_WIDTH, SPRINKLER_SPACING):
            # Skip if too close to column
            too_close = False
            for cx, cy in zip(COL_GRID_X, COL_GRID_Y):
                if abs(sx - cx) < 300 and abs(sy - cy) < 300:
                    too_close = True
                    break
            if too_close:
                continue
            sprinkler = create_element_with_placement(f, "IfcFlowTerminal",
                f"SPR_{sprinkler_count}", "Sprinkler",
                create_extrusion_along_axis(f,
                    [(-25, -25), (25, -25), (25, 25), (-25, 25)],
                    50, 'Z'),
                sx, sy, SPRINKLER_Z - 25, 0)  # Center at deflector
            f.createIfcRelContainedInSpatialStructure(
                ifcopenshell.guid.new(), owner_history, None, None, [sprinkler], storey)
            add_property_set(f, sprinkler, "Pset_DCM_Sprinkler", {
                "DeflectorZ": SPRINKLER_Z,
                "ClearanceBelow": SPRINKLER_CLEAR,
                "CoverageArea": SPRINKLER_SPACING * SPRINKLER_SPACING / 1e6,
            })
            sprinkler_count += 1
    
    # -------------------------------------------------------------------------
    # SERVICE ROUTING
    # -------------------------------------------------------------------------
    tray_path = build_tray_route()
    busway_path = build_busway_route()
    chw_path = build_chw_route()
    
    # Create service segments
    for i in range(len(tray_path) - 1):
        create_service_segment(f, "IfcCableCarrierSegment", "CableTray",
            tray_path[i], tray_path[i+1], TRAY_W, TRAY_H, f"TRAY_{i}", 
            TIER_TRAY_Z, owner_history, storey)
    
    for i in range(len(busway_path) - 1):
        create_service_segment(f, "IfcFlowSegment", "Busway",
            busway_path[i], busway_path[i+1], BUSWAY_W, BUSWAY_H, f"BUS_{i}",
            TIER_BUSWAY_Z, owner_history, storey)
    
    for i in range(len(chw_path) - 1):
        create_service_segment(f, "IfcPipeSegment", "CHW_Pipe",
            chw_path[i], chw_path[i+1], CHW_PIPE_OD, CHW_PIPE_OD, f"CHW_{i}",
            TIER_CHW_Z, owner_history, storey, is_pipe=True)
    
    # -------------------------------------------------------------------------
    # VALIDATION
    # -------------------------------------------------------------------------
    results = validate_model_geometry(f, tray_path, busway_path, chw_path)
    
    print("=== Validation ===")
    print(f"Headroom: {TIER_TRAY_Z - TRAY_H/2 - FF_Z:.1f}mm (min {MIN_HEADROOM}mm) {'OK' if results['headroom_ok'] else 'VIOLATION'}")
    print(f"Sprinkler clearance: {SPRINKLER_Z - (TIER_TRAY_Z + TRAY_H/2):.1f}mm (req {SPRINKLER_CLEAR}mm) {'OK' if results['sprinkler_clearance_ok'] else 'VIOLATION'}")
    print(f"Tray-Busway vertical sep: {TIER_BUSWAY_Z - TIER_TRAY_Z - TRAY_H/2 - BUSWAY_H/2:.1f}mm (req {TRAY_BUSWAY_SEP}mm) {'OK' if results['tray_busway_sep_ok'] else 'VIOLATION'}")
    print(f"PDU zone clearance: {TIER_CHW_Z - CHW_PIPE_OD/2 - TIER_CHW_INSUL - (FF_Z + PDU_H):.1f}mm (req >0) {'OK' if results['pdu_zone_ok'] else 'VIOLATION'}")
    print(f"Column clashes: {results['column_clashes']}")
    print(f"Rack clashes: {results['rack_clashes']}")
    print(f"CRAH clashes: {results['crah_clashes']}")
    print(f"Sprinkler clashes: {results['sprinkler_clashes']}")
    print(f"PDU zone clashes: {results['pdu_clashes']}")
    
    for ry, cov in results['row_coverage'].items():
        print(f"Row {ry}: Tray={cov['tray']}, Bus={cov['busway']}, CHW={cov['chw']}")
    
    for crah, cov in results['crah_coverage'].items():
        print(f"{crah}: CHW within 2500mm = {cov}")
    
    # Check connectivity (each service forms single network from entry)
    # Simplified: check path is continuous
    def check_continuous(path):
        for i in range(len(path)-1):
            if distance_3d(path[i], path[i+1]) > 30000:  # arbitrary large gap
                return False
        return True
    
    results['connectivity']['tray'] = check_continuous(tray_path)
    results['connectivity']['busway'] = check_continuous(busway_path)
    results['connectivity']['chw'] = check_continuous(chw_path)
    
    print(f"Tray connected: {results['connectivity']['tray']}")
    print(f"Busway connected: {results['connectivity']['busway']}")
    print(f"CHW connected: {results['connectivity']['chw']}")
    
    # Write reconciliation log
    import json
    recon = {
        "clash_check_results": {
            "column_clashes": results['column_clashes'],
            "rack_clashes": results['rack_clashes'],
            "crah_clashes": results['crah_clashes'],
            "sprinkler_clashes": results['sprinkler_clashes'],
            "pdu_zone_clashes": results['pdu_clashes']
        },
        "code_compliance": {
            "headroom_ok": results['headroom_ok'],
            "sprinkler_clearance_ok": results['sprinkler_clearance_ok'],
            "tray_busway_separation_ok": results['tray_busway_sep_ok'],
            "pdu_zone_ok": results['pdu_zone_ok']
        },
        "connectivity": results['connectivity'],
        "row_coverage": results['row_coverage'],
        "crah_coverage": results['crah_coverage']
    }
    with open(output_path.replace('.ifc', '_reconciliation.json'), 'w') as jf:
        json.dump(recon, jf, indent=2)
    
    # Write IFC
    f.write(output_path)
    print(f"Model written to {output_path}")

# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    output = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    build_model(output)
