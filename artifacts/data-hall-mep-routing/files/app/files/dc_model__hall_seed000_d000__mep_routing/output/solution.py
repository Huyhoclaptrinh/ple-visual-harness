#!/usr/bin/env python3
"""
Data Hall MEP Coordination Model — hall_seed000_d000
Builds a clash-free IFC4 model of a ~27×21 m data hall (128 cabinets) with
three overhead services (cable tray, busway, chilled-water pipe) routed
through the plenum, plus under-floor CHW branches to perimeter CRAHs.

All data read off the seven-sheet drawing set is baked in as literals.
Runs headless, deterministic, no network, no PNG reads.
ifcopenshell==0.8.4 + numpy only.
"""
import sys, math
import numpy as np
import ifcopenshell

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"

# Deterministic GUID generator (no random, no hashlib)
_guid_counter = [0]
def _dguid():
    _guid_counter[0] += 1
    c = _guid_counter[0]
    # First 2 bytes encode counter directly → unique for up to 65536 GUIDs
    # Remaining 14 bytes use different prime multipliers for entropy
    vals = [
        c & 0xFF, (c >> 8) & 0xFF,
        (c * 37 + 17) & 0xFF, (c * 53 + 23) & 0xFF,
        (c * 71 + 29) & 0xFF, (c * 97 + 31) & 0xFF,
        (c * 113 + 37) & 0xFF, (c * 131 + 41) & 0xFF,
        (c * 157 + 43) & 0xFF, (c * 191 + 47) & 0xFF,
        (c * 211 + 53) & 0xFF, (c * 241 + 59) & 0xFF,
        (c * 7 + 61) & 0xFF, (c * 13 + 67) & 0xFF,
        (c * 17 + 71) & 0xFF, (c * 23 + 73) & 0xFF,
    ]
    arr = np.array(vals, dtype=np.uint8)
    h = bytes(arr).hex()
    return ifcopenshell.guid.compress(
        f'{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}')

# =========================================================================
# CONSTANTS — baked from drawing set
# =========================================================================
# Room (A-101 plan, scale ≈ 21.92 mm/px, frame 1232×954 px ≈ 27000×21000 mm)
ROOM_X = 27000.0   # mm, east-west length
ROOM_Y = 21000.0   # mm, north-south width

# Elevations relative to Finished Floor (FF = access-floor top) = 0 (A-301)
Z_FF          = 0.0
Z_SLAB_TOP    = -1600.0
Z_SLAB_BOT    = -2186.0
Z_CEILING     = 6000.0
Z_RACK_TOP    = 2100.0
Z_CONT_ROOF   = 2700.0
Z_SPR_CONT    = 2600.0
Z_SPR_OH      = 5500.0
Z_TRAY        = 3100.0
Z_BUSWAY      = 3400.0
Z_CHW_OH      = 4200.0
Z_CHW_UF      = -800.0

# Rack (A-601 cabinet schedule)
RACK_W = 600.0
RACK_D = 1070.0
RACK_H = 2100.0
N_ROWS = 8
N_PER_ROW = 16
N_RACKS = N_ROWS * N_PER_ROW   # 128

# Row layout — 8 rows, pitch 1732 mm (F-101 sprinkler grid spacing)
ROW_PITCH = 1732.0
ROW_YS = [2466.0 + i * ROW_PITCH for i in range(N_ROWS)]
ROW_X0 = 3551.0
ROW_X1 = ROW_X0 + N_PER_ROW * RACK_W   # 13151

# Columns (structural, full clear height) — 9 m × 7 m grid
COL_W = 600.0
COL_H = 600.0
COLUMN_XYS = [
    (9000.0,  3332.0), (9000.0,  8528.0), (9000.0, 13700.0),
    (18000.0, 3332.0), (18000.0, 8528.0), (18000.0, 13700.0),
]

# CRAH units — 4 perimeter units (900×1200×2100)
CRAH_W, CRAH_D, CRAH_H = 900.0, 1200.0, 2100.0
CRAHS = [
    (21000.0,  5000.0, 'W'),
    (21000.0, 12000.0, 'W'),
    ( 8000.0, 20100.0, 'S'),
    (16000.0, 20100.0, 'S'),
]

# PDU units — 4 perimeter units (800×1000×2100)
PDU_W, PDU_D, PDU_H = 800.0, 1000.0, 2100.0
PDUS = [
    (21000.0,  3000.0, 'W'),
    (21000.0, 15000.0, 'W'),
    ( 5000.0, 20100.0, 'S'),
    (14000.0, 20100.0, 'S'),
]

# Sprinkler grid (F-101: 9 cols × 7 rows at 1732 mm)
SPR_COLS = [3551 + i*1732 for i in range(9)]
SPR_ROWS = [3332 + i*1732 for i in range(7)]

# Service entries (M-101 / E-101) — left wall
ENTRY_TRAY_Y   = 2466.0
ENTRY_BUSWAY_Y = 2674.0
ENTRY_CHW_Y    = 2455.0

# Service cross-sections
TRAY_W, TRAY_H = 300.0, 100.0
BUS_W,  BUS_H  = 150.0, 100.0
PIPE_OD = 114.3
PIPE_INS = 25.4
PIPE_TOT = PIPE_OD + 2*PIPE_INS   # 165.1

# Service header X positions (300 mm tray–busway separation on X)
HDR_TRAY_X   = 3000.0
HDR_BUSWAY_X = 3500.0
HDR_CHW_X    = 4000.0
RUN_X1 = 13600.0

# Containment
CONT_WALL_THK = 50.0
CONT_ROOF_THK = 20.0

# =========================================================================
# IFC FILE SETUP
# =========================================================================
f = ifcopenshell.file(schema='IFC4')

_owner_hist = f.create_entity('IfcOwnerHistory',
    OwningUser=f.create_entity('IfcPersonAndOrganization',
        ThePerson=f.create_entity('IfcPerson',
            Identification='coord', FamilyName='MEP', GivenName='Coordinator'),
        TheOrganization=f.create_entity('IfcOrganization', Name='MEPCoordination')),
    OwningApplication=f.create_entity('IfcApplication',
        ApplicationDeveloper=f.create_entity('IfcOrganization', Name='MEPCoordination'),
        Version='1.0', ApplicationFullName='solution', ApplicationIdentifier='sol'),
    ChangeAction='NOCHANGE', State='READWRITE',
    CreationDate=1700000000, LastModifiedDate=1700000000)

# Units — millimetre project length unit
_u_len = f.create_entity('IfcSIUnit', UnitType='LENGTHUNIT', Prefix='MILLI', Name='METRE')
_u_ang = f.create_entity('IfcSIUnit', UnitType='PLANEANGLEUNIT', Name='RADIAN')
_unit_assignment = f.create_entity('IfcUnitAssignment', Units=(_u_len, _u_ang))

# Geometric representation context
_ctx = f.create_entity('IfcGeometricRepresentationContext',
    ContextType='Model', CoordinateSpaceDimension=3, Precision=0.01,
    WorldCoordinateSystem=f.create_entity('IfcAxis2Placement3D',
        Location=f.create_entity('IfcCartesianPoint', Coordinates=(0.0, 0.0, 0.0))),
    TrueNorth=f.create_entity('IfcDirection', DirectionRatios=(0.0, 1.0)))

# Project
_proj = f.create_entity('IfcProject', GlobalId=_dguid(),
    OwnerHistory=_owner_hist,
    Name='Data Hall MEP Coordination',
    LongName='hall_seed000_d000',
    Phase='Coordination',
    RepresentationContexts=(_ctx,),
    UnitsInContext=_unit_assignment)

# Spatial structure
_origin = f.create_entity('IfcAxis2Placement3D',
    Location=f.create_entity('IfcCartesianPoint', Coordinates=(0.0, 0.0, 0.0)))
_site_place = f.create_entity('IfcLocalPlacement', RelativePlacement=_origin)
_site = f.create_entity('IfcSite', GlobalId=_dguid(),
    OwnerHistory=_owner_hist, Name='Data Hall Site',
    CompositionType='ELEMENT',
    ObjectPlacement=_site_place)
_bldg_origin = f.create_entity('IfcAxis2Placement3D',
    Location=f.create_entity('IfcCartesianPoint', Coordinates=(0.0, 0.0, 0.0)))
_bldg_place = f.create_entity('IfcLocalPlacement',
    PlacementRelTo=_site_place, RelativePlacement=_bldg_origin)
_bldg = f.create_entity('IfcBuilding', GlobalId=_dguid(),
    OwnerHistory=_owner_hist, Name='Data Hall Building',
    CompositionType='ELEMENT',
    ObjectPlacement=_bldg_place)
_storey_origin = f.create_entity('IfcAxis2Placement3D',
    Location=f.create_entity('IfcCartesianPoint', Coordinates=(0.0, 0.0, 0.0)))
_storey_place = f.create_entity('IfcLocalPlacement',
    PlacementRelTo=_bldg_place, RelativePlacement=_storey_origin)
_storey = f.create_entity('IfcBuildingStorey', GlobalId=_dguid(),
    OwnerHistory=_owner_hist, Name='Data Hall Level 1',
    CompositionType='ELEMENT', Elevation=0.0,
    ObjectPlacement=_storey_place)

f.create_entity('IfcRelAggregates', GlobalId=_dguid(),
    OwnerHistory=_owner_hist, RelatingObject=_proj, RelatedObjects=(_site,))
f.create_entity('IfcRelAggregates', GlobalId=_dguid(),
    OwnerHistory=_owner_hist, RelatingObject=_site, RelatedObjects=(_bldg,))
f.create_entity('IfcRelAggregates', GlobalId=_dguid(),
    OwnerHistory=_owner_hist, RelatingObject=_bldg, RelatedObjects=(_storey,))

# =========================================================================
# GEOMETRY HELPERS  (placements in METRES, dims in mm)
# =========================================================================
def _pt2(x, y):
    return f.create_entity('IfcCartesianPoint', Coordinates=(x, y))
def _pt3(x, y, z):
    return f.create_entity('IfcCartesianPoint', Coordinates=(x, y, z))
def _dir(d):
    return f.create_entity('IfcDirection', DirectionRatios=d)
def _axis2(loc, axis=None, ref=None):
    kw = {'Location': loc}
    # EXPRESS rule AxisAndRefDirProvision: both must exist or neither
    if ref is not None:
        kw['Axis'] = _dir(axis if axis else (0.0, 0.0, 1.0))
        kw['RefDirection'] = _dir(ref)
    elif axis is not None:
        kw['Axis'] = _dir(axis)
        kw['RefDirection'] = _dir((1.0, 0.0, 0.0))
    return f.create_entity('IfcAxis2Placement3D', **kw)

def _placement(cx, cy, cz, axis_dir=None, ref_dir=None):
    loc = _pt3(cx/1000.0, cy/1000.0, cz/1000.0)
    a2 = _axis2(loc, axis_dir, ref_dir)
    return f.create_entity('IfcLocalPlacement', RelativePlacement=a2)

def _rect_profile(dx, dy):
    pos2d = f.create_entity('IfcAxis2Placement2D',
        Location=_pt2(0.0, 0.0), RefDirection=_dir((1.0, 0.0)))
    return f.create_entity('IfcRectangleProfileDef',
        ProfileType='AREA', Position=pos2d, XDim=dx, YDim=dy)

def _circle_profile(r):
    pos2d = f.create_entity('IfcAxis2Placement2D',
        Location=_pt2(0.0, 0.0), RefDirection=_dir((1.0, 0.0)))
    return f.create_entity('IfcCircleProfileDef',
        ProfileType='AREA', Position=pos2d, Radius=r)

def _body(solid):
    rep = f.create_entity('IfcShapeRepresentation',
        ContextOfItems=_ctx, RepresentationIdentifier='Body',
        RepresentationType='SweptSolid', Items=(solid,))
    return f.create_entity('IfcProductDefinitionShape', Representations=(rep,))

def box_geom(cx, cy, cz, dx, dy, dz, axis_dir=None, ref_dir=None):
    """Axis-aligned box centred at (cx,cy,cz) mm, dims dx,dy,dz mm.
    Optional axis_dir/ref_dir for rotation about footprint centre."""
    prof = _rect_profile(dx, dy)
    place = _placement(cx, cy, cz - dz/2.0, axis_dir, ref_dir)
    solid = f.create_entity('IfcExtrudedAreaSolid',
        SweptArea=prof, Position=None,
        ExtrudedDirection=_dir((0.0, 0.0, 1.0)), Depth=dz)
    return place, _body(solid)

def seg_x(x1, x2, y, z, dy, dz):
    """Segment along world X from x1 to x2 at (y,z), cross-section dy×dz mm."""
    L = abs(x2 - x1)
    lo = min(x1, x2)
    prof = _rect_profile(dy, dz)
    place = _placement(lo, y, z, axis_dir=(1.0,0.0,0.0), ref_dir=(0.0,1.0,0.0))
    solid = f.create_entity('IfcExtrudedAreaSolid',
        SweptArea=prof, Position=None,
        ExtrudedDirection=_dir((0.0, 0.0, 1.0)), Depth=L)
    return place, _body(solid)

def seg_y(x, y1, y2, z, dx, dz):
    """Segment along world Y from y1 to y2 at (x,z), cross-section dx×dz mm."""
    L = abs(y2 - y1)
    lo = min(y1, y2)
    prof = _rect_profile(dx, dz)
    place = _placement(x, lo, z, axis_dir=(0.0,1.0,0.0), ref_dir=(1.0,0.0,0.0))
    solid = f.create_entity('IfcExtrudedAreaSolid',
        SweptArea=prof, Position=None,
        ExtrudedDirection=_dir((0.0, 0.0, 1.0)), Depth=L)
    return place, _body(solid)

def seg_z(x, y, z1, z2, dx, dy):
    """Vertical segment along world Z from z1 to z2 at (x,y), cross-section dx×dy mm."""
    L = abs(z2 - z1)
    lo = min(z1, z2)
    prof = _rect_profile(dx, dy)
    place = _placement(x, y, lo)
    solid = f.create_entity('IfcExtrudedAreaSolid',
        SweptArea=prof, Position=None,
        ExtrudedDirection=_dir((0.0, 0.0, 1.0)), Depth=L)
    return place, _body(solid)

def pipe_seg_x(x1, x2, y, z, r):
    return seg_x(x1, x2, y, z, 2*r, 2*r)
def pipe_seg_y(x, y1, y2, z, r):
    return seg_y(x, y1, y2, z, 2*r, 2*r)
def pipe_seg_z(x, y, z1, z2, r):
    return seg_z(x, y, z1, z2, 2*r, 2*r)

# =========================================================================
# PROPERTY SET HELPER
# =========================================================================
def _wrap_val(pv):
    if isinstance(pv, bool):
        return f.create_entity('IfcBoolean', wrappedValue=pv)
    if isinstance(pv, int):
        return f.create_entity('IfcInteger', wrappedValue=pv)
    if isinstance(pv, float):
        return f.create_entity('IfcReal', wrappedValue=pv)
    return f.create_entity('IfcLabel', wrappedValue=str(pv))

def _pset(name, props, elem):
    ps = f.create_entity('IfcPropertySet', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=name)
    pdef = []
    for pn, pv in props.items():
        pdef.append(f.create_entity('IfcPropertySingleValue',
            Name=pn, NominalValue=_wrap_val(pv)))
    ps.HasProperties = tuple(pdef)
    f.create_entity('IfcRelDefinesByProperties', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, RelatingPropertyDefinition=ps,
        RelatedObjects=(elem,))
    return ps

_all_elements = []
def _assign_storey(elem):
    _all_elements.append(elem)

# =========================================================================
# ROOM GEOMETRY — slabs, walls, access floor
# =========================================================================
# Structural floor slab
_slab_thk = abs(Z_SLAB_BOT - Z_SLAB_TOP)
_slab_cz = (Z_SLAB_TOP + Z_SLAB_BOT) / 2.0
_sp, _ss = box_geom(ROOM_X/2, ROOM_Y/2, _slab_cz, ROOM_X, ROOM_Y, _slab_thk)
_slab = f.create_entity('IfcSlab', GlobalId=_dguid(),
    OwnerHistory=_owner_hist, Name='Structural Floor Slab',
    PredefinedType='FLOOR', ObjectPlacement=_sp, Representation=_ss)
_assign_storey(_slab)
_pset('Pset_DCM_Slab',
    {'BottomElevationFF': Z_SLAB_BOT, 'TopElevationFF': Z_SLAB_TOP}, _slab)

# Ceiling slab
_cel_thk = 500.0
_cp2, _cs2 = box_geom(ROOM_X/2, ROOM_Y/2, Z_CEILING + _cel_thk/2, ROOM_X, ROOM_Y, _cel_thk)
_ceiling = f.create_entity('IfcSlab', GlobalId=_dguid(),
    OwnerHistory=_owner_hist, Name='Ceiling Slab',
    PredefinedType='ROOF', ObjectPlacement=_cp2, Representation=_cs2)
_assign_storey(_ceiling)
_pset('Pset_DCM_Slab',
    {'BottomElevationFF': Z_CEILING, 'TopElevationFF': Z_CEILING + _cel_thk}, _ceiling)

# Access floor (raised floor covering) — split with gaps for CHW drop and columns
DROP_X = 4000.0  # CHW drop X position (defined early for access floor gap)
COL_XS = sorted(set(cx for cx, cy in COLUMN_XYS))  # [9000, 18000]

def _af_panels():
    """Generate access floor panels avoiding columns and the CHW drop."""
    # X ranges that are covered (between gaps)
    gaps = [(DROP_X - 150.0, DROP_X + 150.0)]  # CHW drop gap
    for cx in COL_XS:
        gaps.append((cx - COL_W/2, cx + COL_W/2))  # column gaps
    gaps.sort()
    # Build panel ranges: from 0 to ROOM_X, skipping gaps
    ranges = []
    x_start = 0.0
    for g_lo, g_hi in gaps:
        if g_lo > x_start:
            ranges.append((x_start, g_lo))
        x_start = max(x_start, g_hi)
    if x_start < ROOM_X:
        ranges.append((x_start, ROOM_X))
    return ranges

_af_panels = _af_panels()
_af_idx = 0
for _af_lo, _af_hi in _af_panels:
    _af_idx += 1
    _af_w = _af_hi - _af_lo
    _af_cx = (_af_lo + _af_hi) / 2.0
    _afp, _afs = box_geom(_af_cx, ROOM_Y/2, Z_FF - 25.0, _af_w, ROOM_Y, 50.0)
    _accfloor = f.create_entity('IfcCovering', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'Access Floor {_af_idx}',
        PredefinedType='FLOORING', ObjectPlacement=_afp, Representation=_afs)
    _assign_storey(_accfloor)
    _pset('Pset_DCM_AccessFloor',
        {'TopElevationFF': Z_FF, 'PlenumDepth': Z_FF - Z_SLAB_TOP,
         'PanelXLo': _af_lo, 'PanelXHi': _af_hi}, _accfloor)

# Walls (4 perimeter walls)
_wall_thk = 200.0
_wall_h = Z_CEILING + _cel_thk - Z_SLAB_BOT
for _wx, _wy, _wdx, _wdy, _wname in [
    (ROOM_X/2, -_wall_thk/2, ROOM_X, _wall_thk, 'South Wall'),
    (ROOM_X/2, ROOM_Y + _wall_thk/2, ROOM_X, _wall_thk, 'North Wall'),
    (-_wall_thk/2, ROOM_Y/2, _wall_thk, ROOM_Y, 'West Wall'),
    (ROOM_X + _wall_thk/2, ROOM_Y/2, _wall_thk, ROOM_Y, 'East Wall'),
]:
    _wz = (Z_CEILING + _cel_thk + Z_SLAB_BOT) / 2.0
    _wp, _ws = box_geom(_wx, _wy, _wz, _wdx, _wdy, _wall_h)
    _w = f.create_entity('IfcWall', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=_wname,
        ObjectPlacement=_wp, Representation=_ws)
    _assign_storey(_w)
    _pset('Pset_DCM_Wall', {'Thickness': _wall_thk, 'Height': _wall_h}, _w)

# =========================================================================
# COLUMNS (structural, full clear height)
# =========================================================================
for i, (cx, cy) in enumerate(COLUMN_XYS):
    _cz = (Z_CEILING + Z_SLAB_TOP) / 2.0
    _ch = Z_CEILING - Z_SLAB_TOP
    _cp, _cs = box_geom(cx, cy, _cz, COL_W, COL_H, _ch)
    _col = f.create_entity('IfcColumn', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'Column-{i+1}',
        ObjectPlacement=_cp, Representation=_cs)
    _assign_storey(_col)
    _pset('Pset_DCM_Column',
        {'ColumnId': f'C{i+1}', 'GridX': cx, 'GridY': cy,
         'BottomElevationFF': Z_SLAB_TOP, 'TopElevationFF': Z_CEILING}, _col)

# =========================================================================
# RACKS (128 IfcFurniture / USERDEFINED / "Rack")
# =========================================================================
rack_elems = []
for ri, ry in enumerate(ROW_YS):
    facing = 'N' if ri % 2 == 0 else 'S'
    # Facing rotation about footprint centre: S-facing racks rotated 180° about Z
    _rack_ref = (-1.0, 0.0, 0.0) if facing == 'S' else None
    for ci in range(N_PER_ROW):
        rx = ROW_X0 + ci * RACK_W + RACK_W / 2.0
        _rp, _rs = box_geom(rx, ry, Z_FF + RACK_H/2.0, RACK_W, RACK_D, RACK_H,
                            ref_dir=_rack_ref)
        rack = f.create_entity('IfcFurniture', GlobalId=_dguid(),
            OwnerHistory=_owner_hist, Name=f'Rack-R{ri+1}C{ci+1}',
            PredefinedType='USERDEFINED', ObjectType='Rack',
            ObjectPlacement=_rp, Representation=_rs)
        _assign_storey(rack)
        rack_elems.append(rack)
        _pset('Pset_DCM_Rack', {
            'RowId': ri+1, 'CabinetNumber': ri*N_PER_ROW + ci + 1,
            'FacingDirection': facing,
            'WidthX': RACK_W, 'DepthY': RACK_D, 'HeightZ': RACK_H,
            'CenterX': rx, 'CenterY': ry, 'TopElevationFF': Z_RACK_TOP,
        }, rack)

# =========================================================================
# CONTAINMENT (cold-aisle walls + roof panels between facing row pairs)
# =========================================================================
cont_elems = []
# Containment wall height: end below roof (roof at Z_CONT_ROOF, 20mm thick)
_CONT_WALL_H = Z_CONT_ROOF - CONT_ROOF_THK  # 2680

# Check which aisle Y positions have a column at X=9000
def _col_at_x9000(aisle_y):
    """Check if a structural column at X=9000 falls within the containment roof Y span."""
    for cx, cy in COLUMN_XYS:
        if abs(cx - 9000.0) < 1:  # column at X=9000
            # Column Y range
            col_y_lo = cy - COL_H/2
            col_y_hi = cy + COL_H/2
            # Aisle Y is centered, roof spans aisle_w + 2*RACK_D
            # We need to check if col_y range overlaps with the aisle roof Y range
            # The aisle roof Y range is computed per pair
            return True  # simplified: check per pair below
    return False

for pair in range(0, N_ROWS, 2):
    if pair+1 >= N_ROWS:
        break
    ry1 = ROW_YS[pair]
    ry2 = ROW_YS[pair+1]
    aisle_y = (ry1 + ry2) / 2.0
    aisle_w = ry2 - ry1 - RACK_D
    roof_y_span = aisle_w + 2*RACK_D  # full containment width in Y
    roof_y_lo = aisle_y - roof_y_span/2
    roof_y_hi = aisle_y + roof_y_span/2

    # Check if any column at X=9000 falls within the roof Y span
    col_in_roof = False
    for cx, cy in COLUMN_XYS:
        if abs(cx - 9000.0) < 1:
            col_y_lo = cy - COL_H/2
            col_y_hi = cy + COL_H/2
            if col_y_lo < roof_y_hi and col_y_hi > roof_y_lo:
                col_in_roof = True
                break

    # End walls — moved outside rack area to avoid rack clash
    for ex in [ROW_X0 - CONT_WALL_THK/2, ROW_X1 + CONT_WALL_THK/2]:
        _cp, _cs = box_geom(ex, aisle_y, _CONT_WALL_H/2.0,
                            CONT_WALL_THK, roof_y_span, _CONT_WALL_H)
        c = f.create_entity('IfcBuildingElementProxy', GlobalId=_dguid(),
            OwnerHistory=_owner_hist, Name=f'ContainmentWall-P{pair//2+1}',
            PredefinedType='USERDEFINED', ObjectType='Containment',
            ObjectPlacement=_cp, Representation=_cs)
        _assign_storey(c)
        cont_elems.append(c)
        _pset('Pset_DCM_Containment',
            {'ContainmentType': 'ColdAisle', 'RoofElevationFF': Z_CONT_ROOF,
             'AisleY': aisle_y}, c)

    # Roof panel — split if a column passes through
    roof_x_lo = ROW_X0 - CONT_WALL_THK/2
    roof_x_hi = ROW_X1 + CONT_WALL_THK/2
    if col_in_roof:
        # Split at X=9000 (column), gap = COL_W
        col_x_lo = 9000.0 - COL_W/2
        col_x_hi = 9000.0 + COL_W/2
        # Left roof panel
        r1_lo = roof_x_lo
        r1_hi = col_x_lo
        r1_w = r1_hi - r1_lo
        _cp, _cs = box_geom((r1_lo+r1_hi)/2, aisle_y, Z_CONT_ROOF,
                            r1_w, roof_y_span, CONT_ROOF_THK)
        c = f.create_entity('IfcBuildingElementProxy', GlobalId=_dguid(),
            OwnerHistory=_owner_hist, Name=f'ContainmentRoof-P{pair//2+1}L',
            PredefinedType='USERDEFINED', ObjectType='Containment',
            ObjectPlacement=_cp, Representation=_cs)
        _assign_storey(c)
        cont_elems.append(c)
        _pset('Pset_DCM_Containment',
            {'ContainmentType': 'ColdAisleRoof', 'RoofElevationFF': Z_CONT_ROOF,
             'AisleY': aisle_y}, c)
        # Right roof panel
        r2_lo = col_x_hi
        r2_hi = roof_x_hi
        r2_w = r2_hi - r2_lo
        _cp, _cs = box_geom((r2_lo+r2_hi)/2, aisle_y, Z_CONT_ROOF,
                            r2_w, roof_y_span, CONT_ROOF_THK)
        c = f.create_entity('IfcBuildingElementProxy', GlobalId=_dguid(),
            OwnerHistory=_owner_hist, Name=f'ContainmentRoof-P{pair//2+1}R',
            PredefinedType='USERDEFINED', ObjectType='Containment',
            ObjectPlacement=_cp, Representation=_cs)
        _assign_storey(c)
        cont_elems.append(c)
        _pset('Pset_DCM_Containment',
            {'ContainmentType': 'ColdAisleRoof', 'RoofElevationFF': Z_CONT_ROOF,
             'AisleY': aisle_y}, c)
    else:
        # Single roof panel
        roof_w = roof_x_hi - roof_x_lo
        _cp, _cs = box_geom((roof_x_lo+roof_x_hi)/2, aisle_y, Z_CONT_ROOF,
                            roof_w, roof_y_span, CONT_ROOF_THK)
        c = f.create_entity('IfcBuildingElementProxy', GlobalId=_dguid(),
            OwnerHistory=_owner_hist, Name=f'ContainmentRoof-P{pair//2+1}',
            PredefinedType='USERDEFINED', ObjectType='Containment',
            ObjectPlacement=_cp, Representation=_cs)
        _assign_storey(c)
        cont_elems.append(c)
        _pset('Pset_DCM_Containment',
            {'ContainmentType': 'ColdAisleRoof', 'RoofElevationFF': Z_CONT_ROOF,
             'AisleY': aisle_y}, c)

# =========================================================================
# CRAH UNITS (IfcUnitaryEquipment / USERDEFINED / "CRAH")
# =========================================================================
crah_elems = []
for i, (cx, cy, facing) in enumerate(CRAHS):
    # Facing rotation about footprint centre:
    # W-facing: 90° CCW (ref_dir=(0,1,0)) — swaps width/depth in world XY
    # S-facing: 180° (ref_dir=(-1,0,0))
    if facing == 'W':
        _crah_ref = (0.0, 1.0, 0.0)
        _crah_w, _crah_d = CRAH_D, CRAH_W  # swapped for world XY
    elif facing == 'S':
        _crah_ref = (-1.0, 0.0, 0.0)
        _crah_w, _crah_d = CRAH_W, CRAH_D
    else:
        _crah_ref = None
        _crah_w, _crah_d = CRAH_W, CRAH_D
    _cp, _cs = box_geom(cx, cy, Z_FF + CRAH_H/2.0, _crah_w, _crah_d, CRAH_H,
                        ref_dir=_crah_ref)
    c = f.create_entity('IfcUnitaryEquipment', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'CRAH-{i+1}',
        PredefinedType='USERDEFINED', ObjectType='CRAH',
        ObjectPlacement=_cp, Representation=_cs)
    _assign_storey(c)
    crah_elems.append(c)
    _pset('Pset_DCM_CRAH',
        {'CRAHId': f'CR{i+1}', 'CenterX': cx, 'CenterY': cy,
         'TopElevationFF': Z_FF + CRAH_H, 'Facing': facing}, c)

# =========================================================================
# PDU UNITS (IfcElectricDistributionBoard / USERDEFINED / "PDU")
# =========================================================================
pdu_elems = []
for i, (px, py, facing) in enumerate(PDUS):
    # Facing rotation about footprint centre
    if facing == 'W':
        _pdu_ref = (0.0, 1.0, 0.0)
        _pdu_w, _pdu_d = PDU_D, PDU_W  # swapped for world XY
    elif facing == 'S':
        _pdu_ref = (-1.0, 0.0, 0.0)
        _pdu_w, _pdu_d = PDU_W, PDU_D
    else:
        _pdu_ref = None
        _pdu_w, _pdu_d = PDU_W, PDU_D
    _cp, _cs = box_geom(px, py, Z_FF + PDU_H/2.0, _pdu_w, _pdu_d, PDU_H,
                        ref_dir=_pdu_ref)
    p = f.create_entity('IfcElectricDistributionBoard', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'PDU-{i+1}',
        PredefinedType='USERDEFINED', ObjectType='PDU',
        ObjectPlacement=_cp, Representation=_cs)
    _assign_storey(p)
    pdu_elems.append(p)
    _pset('Pset_DCM_PDU',
        {'PDUID': f'P{i+1}', 'CenterX': px, 'CenterY': py,
         'TopElevationFF': Z_FF + PDU_H, 'DedicatedSpaceAbove': 1800.0}, p)

# =========================================================================
# SPRINKLERS (F-101 grid + under-containment heads)
# =========================================================================
spr_elems = []

def _spr_clashes_col(sx, sy):
    """Check if sprinkler at (sx,sy) clashes with any structural column."""
    for cx, cy in COLUMN_XYS:
        if abs(sx - cx) < COL_W/2 + 50 and abs(sy - cy) < COL_H/2 + 50:
            return True
    return False

# Overhead grid (main) at Z_SPR_OH — move heads that clash with columns
for sx in SPR_COLS:
    for sy in SPR_ROWS:
        ax = sx
        if _spr_clashes_col(sx, sy):
            ax = sx - 400.0  # shift left to avoid column
        _cp, _cs = box_geom(ax, sy, Z_SPR_OH, 80.0, 80.0, 40.0)
        s = f.create_entity('IfcFireSuppressionTerminal', GlobalId=_dguid(),
            OwnerHistory=_owner_hist, Name=f'Spr-OH-{ax:.0f}-{sy:.0f}',
            PredefinedType='USERDEFINED', ObjectType='Sprinkler',
            ObjectPlacement=_cp, Representation=_cs)
        _assign_storey(s)
        spr_elems.append(s)
        _pset('Pset_DCM_Sprinkler',
            {'DeflectorElevationFF': Z_SPR_OH, 'IsOverheadGrid': True,
             'IsUnderContainment': False, 'ClearBelowRequired': 460.0}, s)

# Under-containment heads (3 per cold aisle)
for pair in range(0, N_ROWS, 2):
    if pair+1 >= N_ROWS:
        break
    aisle_y = (ROW_YS[pair] + ROW_YS[pair+1]) / 2.0
    for sx_frac in [0.25, 0.5, 0.75]:
        sx = ROW_X0 + (ROW_X1 - ROW_X0) * sx_frac
        _cp, _cs = box_geom(sx, aisle_y, Z_SPR_CONT, 80.0, 80.0, 40.0)
        s = f.create_entity('IfcFireSuppressionTerminal', GlobalId=_dguid(),
            OwnerHistory=_owner_hist, Name=f'Spr-Aisle-P{pair//2+1}-{sx_frac}',
            PredefinedType='USERDEFINED', ObjectType='Sprinkler',
            ObjectPlacement=_cp, Representation=_cs)
        _assign_storey(s)
        spr_elems.append(s)
        _pset('Pset_DCM_Sprinkler',
            {'DeflectorElevationFF': Z_SPR_CONT, 'IsOverheadGrid': False,
             'IsUnderContainment': True, 'ClearBelowRequired': 460.0,
             'IsBelowContainmentRoof': True}, s)

# =========================================================================
# SERVICE ROUTING — three overhead services + under-floor CHW
# =========================================================================
# ---- CABLE TRAY (IfcCableCarrierSegment) ----
tray_segs = []
def add_tray_x(x1, x2, y, z, ot='Run'):
    if abs(x2-x1) < 1: return
    p, s = seg_x(x1, x2, y, z, TRAY_W, TRAY_H)
    e = f.create_entity('IfcCableCarrierSegment', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'Tray-{ot}-{x1:.0f}-{y:.0f}',
        PredefinedType='USERDEFINED', ObjectType=f'CableTray_{ot}',
        ObjectPlacement=p, Representation=s)
    _assign_storey(e); tray_segs.append(e)
    _pset('Pset_DCM_ServiceSegment',
        {'ServiceType':'CableTray','ElevationFF':z,'Tier':1,
         'IsOverhead': z>0,'IsUnderfloor': z<0,'ObjectType':ot,
         'StartX':min(x1,x2),'EndX':max(x1,x2),'StartY':y,
         'Width':TRAY_W,'Height':TRAY_H}, e)

def add_tray_y(x, y1, y2, z, ot='Header'):
    if abs(y2-y1) < 1: return
    p, s = seg_y(x, y1, y2, z, TRAY_W, TRAY_H)
    e = f.create_entity('IfcCableCarrierSegment', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'Tray-{ot}-{x:.0f}',
        PredefinedType='USERDEFINED', ObjectType=f'CableTray_{ot}',
        ObjectPlacement=p, Representation=s)
    _assign_storey(e); tray_segs.append(e)
    _pset('Pset_DCM_ServiceSegment',
        {'ServiceType':'CableTray','ElevationFF':z,'Tier':1,
         'IsOverhead': z>0,'IsUnderfloor': z<0,'ObjectType':ot,
         'StartY':min(y1,y2),'EndY':max(y1,y2),'StartX':x,
         'Width':TRAY_W,'Height':TRAY_H}, e)

# Tray: entry → header → row runs
# Entry ends at header left edge; runs start at header right edge (no overlap)
_tray_half = TRAY_W / 2.0
add_tray_x(0.0, HDR_TRAY_X - _tray_half, ENTRY_TRAY_Y, Z_TRAY, ot='Entry')
add_tray_y(HDR_TRAY_X, ROW_YS[0]-RACK_D/2, ROW_YS[-1]+RACK_D/2, Z_TRAY, ot='Header')
for ry in ROW_YS:
    add_tray_x(HDR_TRAY_X + _tray_half, RUN_X1, ry, Z_TRAY, ot='Run')

# ---- BUSWAY (IfcElectricDistributionBoard / "Busway") ----
bus_segs = []
def add_bus_x(x1, x2, y, z, ot='Run'):
    if abs(x2-x1) < 1: return
    p, s = seg_x(x1, x2, y, z, BUS_W, BUS_H)
    e = f.create_entity('IfcElectricDistributionBoard', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'Busway-{ot}-{x1:.0f}-{y:.0f}',
        PredefinedType='USERDEFINED', ObjectType=f'Busway_{ot}',
        ObjectPlacement=p, Representation=s)
    _assign_storey(e); bus_segs.append(e)
    _pset('Pset_DCM_ServiceSegment',
        {'ServiceType':'Busway','ElevationFF':z,'Tier':2,
         'IsOverhead': z>0,'IsUnderfloor': z<0,'ObjectType':ot,
         'StartX':min(x1,x2),'EndX':max(x1,x2),'StartY':y,
         'Width':BUS_W,'Height':BUS_H}, e)

def add_bus_y(x, y1, y2, z, ot='Header'):
    if abs(y2-y1) < 1: return
    p, s = seg_y(x, y1, y2, z, BUS_W, BUS_H)
    e = f.create_entity('IfcElectricDistributionBoard', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'Busway-{ot}-{x:.0f}',
        PredefinedType='USERDEFINED', ObjectType=f'Busway_{ot}',
        ObjectPlacement=p, Representation=s)
    _assign_storey(e); bus_segs.append(e)
    _pset('Pset_DCM_ServiceSegment',
        {'ServiceType':'Busway','ElevationFF':z,'Tier':2,
         'IsOverhead': z>0,'IsUnderfloor': z<0,'ObjectType':ot,
         'StartY':min(y1,y2),'EndY':max(y1,y2),'StartX':x,
         'Width':BUS_W,'Height':BUS_H}, e)

_bus_half = BUS_W / 2.0
add_bus_x(0.0, HDR_BUSWAY_X - _bus_half, ENTRY_BUSWAY_Y, Z_BUSWAY, ot='Entry')
add_bus_y(HDR_BUSWAY_X, ROW_YS[0]-RACK_D/2, ROW_YS[-1]+RACK_D/2, Z_BUSWAY, ot='Header')
for ry in ROW_YS:
    add_bus_x(HDR_BUSWAY_X + _bus_half, RUN_X1, ry, Z_BUSWAY, ot='Run')

# ---- CHILLED-WATER PIPE (IfcPipeSegment) ----
chw_segs = []
_r = PIPE_TOT / 2.0
def add_chw_x(x1, x2, y, z, ot='Run'):
    if abs(x2-x1) < 1: return
    p, s = pipe_seg_x(x1, x2, y, z, _r)
    e = f.create_entity('IfcPipeSegment', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'CHW-{ot}-X-{y:.0f}',
        PredefinedType='USERDEFINED', ObjectType=f'ChilledWater_{ot}',
        ObjectPlacement=p, Representation=s)
    _assign_storey(e); chw_segs.append(e)
    _pset('Pset_DCM_ServiceSegment',
        {'ServiceType':'ChilledWater','ElevationFF':z,
         'Tier': 3 if z>0 else 0,'IsOverhead': z>0,'IsUnderfloor': z<0,
         'ObjectType':ot,'StartX':min(x1,x2),'EndX':max(x1,x2),'StartY':y,
         'PipeOD':PIPE_OD,'InsulationThickness':PIPE_INS,'TotalOD':PIPE_TOT}, e)

def add_chw_y(x, y1, y2, z, ot='Header'):
    if abs(y2-y1) < 1: return
    p, s = pipe_seg_y(x, y1, y2, z, _r)
    e = f.create_entity('IfcPipeSegment', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'CHW-{ot}-Y-{x:.0f}',
        PredefinedType='USERDEFINED', ObjectType=f'ChilledWater_{ot}',
        ObjectPlacement=p, Representation=s)
    _assign_storey(e); chw_segs.append(e)
    _pset('Pset_DCM_ServiceSegment',
        {'ServiceType':'ChilledWater','ElevationFF':z,
         'Tier': 3 if z>0 else 0,'IsOverhead': z>0,'IsUnderfloor': z<0,
         'ObjectType':ot,'StartY':min(y1,y2),'EndY':max(y1,y2),'StartX':x,
         'PipeOD':PIPE_OD,'InsulationThickness':PIPE_INS,'TotalOD':PIPE_TOT}, e)

def add_chw_z(x, y, z1, z2, ot='Drop'):
    if abs(z2-z1) < 1: return
    p, s = pipe_seg_z(x, y, z1, z2, _r)
    e = f.create_entity('IfcPipeSegment', GlobalId=_dguid(),
        OwnerHistory=_owner_hist, Name=f'CHW-{ot}-Z-{x:.0f}-{y:.0f}',
        PredefinedType='USERDEFINED', ObjectType=f'ChilledWater_{ot}',
        ObjectPlacement=p, Representation=s)
    _assign_storey(e); chw_segs.append(e)
    _pset('Pset_DCM_ServiceSegment',
        {'ServiceType':'ChilledWater','ElevationFF':(z1+z2)/2,
         'Tier': 0,'IsOverhead': False,'IsUnderfloor': True,
         'ObjectType':ot,'StartX':x,'StartY':y,'StartZ':min(z1,z2),'EndZ':max(z1,z2),
         'PipeOD':PIPE_OD,'InsulationThickness':PIPE_INS,'TotalOD':PIPE_TOT}, e)

# CHW overhead: entry → header → row runs
_chw_half = PIPE_TOT / 2.0
add_chw_x(0.0, HDR_CHW_X - _chw_half, ENTRY_CHW_Y, Z_CHW_OH, ot='Entry')
add_chw_y(HDR_CHW_X, ROW_YS[0]-RACK_D/2, ROW_YS[-1]+RACK_D/2, Z_CHW_OH, ot='Header')
for ry in ROW_YS:
    add_chw_x(HDR_CHW_X + _chw_half, RUN_X1, ry, Z_CHW_OH, ot='Run')

# CHW under-floor: drop from overhead to under-floor at (4000, 5000)
# Drop spans between top of UF pipe and bottom of OH pipe (no overlap with either)
# then under-floor header + branches to all CRAHs
DROP_Y_OH = 5000.0    # a point on the overhead header (1931..15125)
add_chw_z(DROP_X, DROP_Y_OH, Z_CHW_OH - _chw_half, Z_CHW_UF + _chw_half, ot='Drop')

# Under-floor header along Y from DROP_Y_OH to 19500 (covers CRAH Y positions)
add_chw_y(DROP_X, DROP_Y_OH, 19500.0, Z_CHW_UF, ot='UFHeader')

# CRAH branches start at right edge of under-floor header (no overlap)
_uf_start = DROP_X + _chw_half
# CRAH 1 (21000, 5000): branch along X at Y=5000
add_chw_x(_uf_start, 20500.0, 5000.0, Z_CHW_UF, ot='UFCRAH')

# CRAH 2 (21000, 12000): branch along X at Y=12000
add_chw_x(_uf_start, 20500.0, 12000.0, Z_CHW_UF, ot='UFCRAH')

# CRAH 3 & 4 (8000, 20100) & (16000, 20100): X-run at Y=19500
add_chw_x(_uf_start, 16000.0, 19500.0, Z_CHW_UF, ot='UFCRAH')

# =========================================================================
# SPATIAL CONTAINMENT
# =========================================================================
f.create_entity('IfcRelContainedInSpatialStructure', GlobalId=_dguid(),
    OwnerHistory=_owner_hist, RelatingStructure=_storey,
    RelatedElements=tuple(_all_elements))

# =========================================================================
# WRITE IFC FILE
# =========================================================================
f.write(OUT_PATH)
# Fix header timestamp for byte-level determinism
with open(OUT_PATH, 'r') as _fh:
    _lines = _fh.readlines()
for _i, _line in enumerate(_lines):
    if _line.startswith('FILE_NAME('):
        _parts = _line.split(',')
        _lines[_i] = _parts[0] + ",'2024-01-01T00:00:00'," + ','.join(_parts[2:])
        break
with open(OUT_PATH, 'w') as _fh:
    _fh.writelines(_lines)
print(f"IFC4 model written to {OUT_PATH}")
print(f"  Racks: {len(rack_elems)}")
print(f"  Columns: {len(COLUMN_XYS)}")
print(f"  CRAHs: {len(crah_elems)}")
print(f"  PDUs: {len(pdu_elems)}")
print(f"  Sprinklers: {len(spr_elems)}")
print(f"  Tray segments: {len(tray_segs)}")
print(f"  Busway segments: {len(bus_segs)}")
print(f"  CHW segments: {len(chw_segs)}")
print(f"  Total elements: {len(_all_elements)}")
