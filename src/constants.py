"""InstaBuilt Simulation — Game Constants & Career Definitions"""
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional

# ── Window ──
SCREEN_W, SCREEN_H = 1280, 720
FPS = 60
TITLE = "InstaBuilt: Modular Construction Simulator"

# ── Colors ──
class C:
    # Base — earthy green-brown slate
    BG        = (28, 32, 26)       # dark forest floor
    SURFACE   = (40, 44, 36)       # mossy card
    SURFACE2  = (50, 55, 45)       # raised earth
    BORDER    = (62, 68, 56)       # twig edge
    
    # Primary brand
    ACCENT    = (180, 140, 60)     # warm bronze/copper
    ACCENT2   = (80, 140, 60)      # forest green
    
    # Semantic
    GREEN     = (76, 175, 80)      # leaf green
    RED       = (200, 70, 50)      # clay red
    YELLOW    = (220, 190, 40)     # golden straw
    PURPLE    = (130, 90, 160)     # twilight
    
    # Text
    WHITE     = (240, 242, 235)    # cream
    TEXT      = (210, 215, 200)    # parchment
    DIM       = (130, 140, 120)    # sage
    MUTED     = (90, 98, 85)       # bark
    
    # Accents
    ORANGE    = (200, 120, 40)     # clay orange
    GOLD      = (210, 170, 60)     # harvest gold
    
    # Panels & chrome
    HEADER    = (24, 28, 20)       # dark canopy
    FOOTER    = (24, 28, 20)       # dark canopy
    HEADER_ACCENT = (44, 50, 38)   # canopy highlight
    
    # Materials
    STEEL     = (140, 150, 130)    # weathered metal
    CONCRETE  = (165, 160, 145)    # stone
    WOOD      = (140, 100, 55)     # oak
    GLASS     = (130, 180, 150)    # tinted green

# ── Game Phases ──
class Phase(Enum):
    MAIN_MENU     = "main_menu"
    JOB_APPLY     = "job_apply"
    WORLD_MAP     = "world_map"
    FACTORY       = "factory"
    WAREHOUSE     = "warehouse"
    OFFICE        = "office"
    CONSTRUCTION  = "construction"
    CAREER_PLAY   = "career_play"
    COMPANY_MGMT  = "company_mgmt"
    LEADERBOARD   = "leaderboard"

# ── Locations ──
LOCATIONS = {
    "factory":       {"name": "InstaBuilt Factory",       "icon": "🏭", "pos": (220, 380), "color": C.ORANGE},
    "warehouse":     {"name": "Distribution Warehouse",    "icon": "🏪", "pos": (420, 280), "color": C.STEEL},
    "office":        {"name": "Corporate Headquarters",   "icon": "🏢", "pos": (640, 200), "color": C.ACCENT},
    "site_a":        {"name": "Riverside Apartments",      "icon": "🏗️", "pos": (340, 500), "color": C.GREEN},
    "site_b":        {"name": "Downtown Office Tower",     "icon": "🏗️", "pos": (550, 450), "color": C.ACCENT2},
    "site_c":        {"name": "Maple Grove School",        "icon": "🏗️", "pos": (780, 380), "color": C.PURPLE},
    "site_d":        {"name": "Greenfield Hospital",       "icon": "🏗️", "pos": (900, 320), "color": C.RED},
    "site_e":        {"name": "Lakeside Mall",             "icon": "🏗️", "pos": (500, 550), "color": C.YELLOW},
}

# ── Career Definitions ──
@dataclass
class Career:
    id: str
    title: str
    department: str
    location: str
    salary_base: int       # annual
    salary_max: int
    education: str         # required education
    skills: List[str]
    uniform: str
    equipment: List[str]
    vehicle: Optional[str]
    description: str
    gameplay_type: str     # minigame type
    promotion_path: List[Tuple[str, int, int]]  # (title, years_exp, salary)
    unlock_cost: int = 0      # salary cost to unlock (0 = free/starter)
    unlock_promotions: int = 0  # promotions needed to unlock
    unlock_level: int = 1       # player level needed

CAREERS: Dict[str, Career] = {
    # ── Factory Careers ──
    "factory_worker": Career(
        id="factory_worker",
        title="Factory Worker",
        department="Manufacturing",
        location="factory",
        salary_base=32000,
        salary_max=52000,
        education="High School Diploma",
        skills=["Assembly", "Quality Inspection", "Machine Operation", "Safety Protocols"],
        uniform="Safety Vest, Hard Hat, Steel-Toe Boots",
        equipment=["Power Tools", "Measuring Tape", "Safety Goggles", "Gloves"],
        vehicle=None,
        description="Operate assembly lines to produce modular building components. "
                    "Inspect quality, package materials, and maintain production quotas.",
        gameplay_type="assembly_line",
        promotion_path=[
            ("Senior Factory Worker", 2, 38000),
            ("Line Supervisor", 4, 45000),
            ("Production Manager", 7, 62000),
        ],
        unlock_cost=0, unlock_promotions=0, unlock_level=1,  # STARTER
    ),
    "forklift_operator": Career(
        id="forklift_operator",
        title="Forklift Operator",
        department="Logistics",
        location="warehouse",
        salary_base=35000,
        salary_max=55000,
        education="High School + Forklift Certification",
        skills=["Forklift Operation", "Inventory Management", "Spatial Awareness", "OSHA Compliance"],
        uniform="Hi-Vis Vest, Hard Hat, Work Boots",
        equipment=["Forklift", "RF Scanner", "Pallet Jack", "Clipboard"],
        vehicle="Toyota 8-Series Forklift",
        description="Load and unload trucks, organize warehouse inventory, and manage "
                    "pallet movements with precision forklift operation.",
        gameplay_type="forklift_puzzle",
        promotion_path=[
            ("Lead Forklift Operator", 2, 42000),
            ("Warehouse Supervisor", 5, 52000),
            ("Logistics Coordinator", 8, 65000),
        ],
        unlock_cost=0, unlock_promotions=0, unlock_level=1,  # STARTER
    ),
    "truck_driver": Career(
        id="truck_driver",
        title="Truck Driver",
        department="Logistics",
        location="warehouse",
        salary_base=45000,
        salary_max=75000,
        education="CDL Class A License",
        skills=["Commercial Driving", "Route Planning", "Load Securement", "DOT Regulations"],
        uniform="Company Polo, Work Pants, Steel-Toe Boots",
        equipment=["Semi-Truck", "GPS Navigator", "Log Book", "Straps & Chains"],
        vehicle="Freightliner Cascadia Semi-Truck",
        description="Transport modular building components between factory, warehouse, "
                    "and construction sites. Plan efficient routes and meet delivery deadlines.",
        gameplay_type="delivery_route",
        promotion_path=[
            ("Senior Driver", 3, 55000),
            ("Fleet Supervisor", 6, 68000),
            ("Logistics Manager", 10, 85000),
        ],
        unlock_cost=8000, unlock_promotions=0, unlock_level=3,
    ),
    "crane_operator": Career(
        id="crane_operator",
        title="Crane Operator",
        department="Construction",
        location="site_a",
        salary_base=55000,
        salary_max=95000,
        education="NCCCO Certification",
        skills=["Crane Operation", "Load Calculation", "Signal Communication", "Rigging"],
        uniform="Safety Vest, Hard Hat, Work Boots, Gloves",
        equipment=["Tower Crane", "Radio Set", "Load Charts", "Rigging Gear"],
        vehicle="Liebherr Tower Crane",
        description="Operate tower cranes to lift and position heavy modular building "
                    "sections. Coordinate with ground crew via radio signals.",
        gameplay_type="crane_precision",
        promotion_path=[
            ("Senior Crane Operator", 3, 70000),
            ("Lift Director", 6, 90000),
            ("Site Superintendent", 10, 120000),
        ],
        unlock_cost=15000, unlock_promotions=1, unlock_level=5,
    ),
    # ── Trades Careers ──
    "welder": Career(
        id="welder",
        title="Welder",
        department="Manufacturing",
        location="factory",
        salary_base=42000,
        salary_max=78000,
        education="Welding Certification (AWS)",
        skills=["MIG Welding", "TIG Welding", "Blueprint Reading", "Metallurgy"],
        uniform="Welding Jacket, Auto-Darkening Helmet, Steel-Toe Boots",
        equipment=["Welding Machine", "Angle Grinder", "Clamps", "Chipping Hammer"],
        vehicle=None,
        description="Weld steel frames and structural components for modular buildings. "
                    "Follow blueprints and maintain weld quality standards.",
        gameplay_type="welding_skill",
        promotion_path=[
            ("Certified Welder", 2, 52000),
            ("Welding Inspector", 5, 65000),
            ("Fabrication Manager", 8, 88000),
        ],
        unlock_cost=5000, unlock_promotions=0, unlock_level=2,
    ),
    "carpenter": Career(
        id="carpenter",
        title="Carpenter",
        department="Construction",
        location="site_a",
        salary_base=40000,
        salary_max=70000,
        education="Apprenticeship / Trade School",
        skills=["Framing", "Finish Carpentry", "Blueprint Reading", "Material Estimation"],
        uniform="Tool Belt, Work Pants, Hard Hat, Safety Glasses",
        equipment=["Circular Saw", "Nail Gun", "Level", "Framing Square"],
        vehicle="Ford F-250 Work Truck",
        description="Build wooden frameworks, install cabinetry, and finish interior "
                    "spaces in modular construction projects.",
        gameplay_type="carpentry_blueprint",
        promotion_path=[
            ("Journeyman Carpenter", 3, 52000),
            ("Lead Carpenter", 6, 65000),
            ("Construction Foreman", 9, 85000),
        ],
        unlock_cost=5000, unlock_promotions=0, unlock_level=2,
    ),
    "electrician": Career(
        id="electrician",
        title="Electrician",
        department="Construction",
        location="site_b",
        salary_base=48000,
        salary_max=85000,
        education="Electrical License (Journeyman)",
        skills=["Wiring", "Circuit Design", "NEC Code", "Troubleshooting"],
        uniform="FR Coveralls, Hard Hat, Safety Glasses, Insulated Gloves",
        equipment=["Multimeter", "Wire Strippers", "Fish Tape", "Circuit Tester"],
        vehicle="Chevy Express Work Van",
        description="Install and maintain electrical systems in modular buildings. "
                    "Wire panels, outlets, lighting, and ensure code compliance.",
        gameplay_type="circuit_puzzle",
        promotion_path=[
            ("Master Electrician", 4, 65000),
            ("Electrical Supervisor", 7, 82000),
            ("MEP Coordinator", 10, 105000),
        ],
        unlock_cost=4000, unlock_promotions=0, unlock_level=3,
    ),
    # ── Office Careers ──
    "sales_rep": Career(
        id="sales_rep",
        title="Sales Representative",
        department="Sales",
        location="office",
        salary_base=45000,
        salary_max=120000,  # with commission
        education="Bachelor's in Business/Marketing",
        skills=["Negotiation", "CRM Software", "Product Knowledge", "Cold Calling"],
        uniform="Business Professional (Suit & Tie)",
        equipment=["Laptop", "Phone", "Product Catalog", "Business Cards"],
        vehicle="Tesla Model 3 (Company Car)",
        description="Sell InstaBuilt modular solutions to developers, architects, "
                    "and contractors. Build client relationships and close deals.",
        gameplay_type="sales_negotiation",
        promotion_path=[
            ("Senior Sales Rep", 2, 70000),
            ("Regional Sales Manager", 5, 100000),
            ("VP of Sales", 10, 180000),
        ],
        unlock_cost=8000, unlock_promotions=0, unlock_level=3,
    ),
    "marketing_specialist": Career(
        id="marketing_specialist",
        title="Marketing Specialist",
        department="Marketing",
        location="office",
        salary_base=42000,
        salary_max=90000,
        education="Bachelor's in Marketing/Communications",
        skills=["Digital Marketing", "Content Creation", "Analytics", "SEO/SEM"],
        uniform="Business Casual",
        equipment=["MacBook Pro", "Camera", "Design Software", "Analytics Dashboard"],
        vehicle=None,
        description="Create marketing campaigns for InstaBuilt products. Manage social "
                    "media, create content, and analyze market trends.",
        gameplay_type="campaign_manager",
        promotion_path=[
            ("Marketing Manager", 3, 62000),
            ("Brand Director", 6, 85000),
            ("CMO", 12, 160000),
        ],
        unlock_cost=8000, unlock_promotions=0, unlock_level=3,
    ),
    "hr_manager": Career(
        id="hr_manager",
        title="HR Manager",
        department="Human Resources",
        location="office",
        salary_base=55000,
        salary_max=95000,
        education="Bachelor's in HR/Business",
        skills=["Recruitment", "Labor Law", "Conflict Resolution", "Benefits Admin"],
        uniform="Business Professional",
        equipment=["Laptop", "HRIS Software", "Policy Manuals", "Interview Guides"],
        vehicle=None,
        description="Manage InstaBuilt workforce: recruit, train, handle employee "
                    "relations, administer benefits, and ensure compliance.",
        gameplay_type="people_management",
        promotion_path=[
            ("Senior HR Manager", 3, 72000),
            ("HR Director", 7, 95000),
            ("Chief People Officer", 12, 150000),
        ],
        unlock_cost=5000, unlock_promotions=0, unlock_level=4,
    ),
    # ── Professional Careers ──
    "engineer": Career(
        id="engineer",
        title="Engineer",
        department="Engineering",
        location="office",
        salary_base=65000,
        salary_max=130000,
        education="Bachelor's in Civil/Structural Engineering",
        skills=["CAD", "Structural Analysis", "Physics", "Project Planning"],
        uniform="Business Casual + Safety Gear on Site",
        equipment=["ThinkPad Workstation", "AutoCAD/SolidWorks", "Calipers", "Tablet"],
        vehicle="Volvo XC60",
        description="Design modular building systems, calculate structural loads, "
                    "and ensure engineering standards are met.",
        gameplay_type="engineering_design",
        promotion_path=[
            ("Senior Engineer", 3, 85000),
            ("Lead Engineer", 6, 105000),
            ("Engineering Director", 10, 150000),
        ],
        unlock_cost=20000, unlock_promotions=2, unlock_level=7,
    ),
    "architect": Career(
        id="architect",
        title="Architect",
        department="Design",
        location="office",
        salary_base=60000,
        salary_max=120000,
        education="Master's in Architecture + License",
        skills=["Architectural Design", "Revit/AutoCAD", "Building Codes", "Client Communication"],
        uniform="Creative Professional (Designer Attire)",
        equipment=["MacBook Pro", "Drawing Tablet", "Model Supplies", "Laser Measurer"],
        vehicle="Audi A5",
        description="Design innovative modular buildings. Create blueprints, 3D models, "
                    "and work with clients to realize their vision.",
        gameplay_type="design_studio",
        promotion_path=[
            ("Senior Architect", 4, 85000),
            ("Design Director", 8, 110000),
            ("Chief Architect", 12, 160000),
        ],
        unlock_cost=20000, unlock_promotions=2, unlock_level=7,
    ),
    "project_manager": Career(
        id="project_manager",
        title="Project Manager",
        department="Operations",
        location="office",
        salary_base=70000,
        salary_max=140000,
        education="Bachelor's + PMP Certification",
        skills=["Agile/Scrum", "Budgeting", "Risk Management", "Stakeholder Communication"],
        uniform="Business Casual",
        equipment=["Laptop", "MS Project", "Budget Tracker", "Site iPad"],
        vehicle="BMW 5 Series",
        description="Oversee construction projects from bid to completion. Manage "
                    "budgets, timelines, subcontractors, and client expectations.",
        gameplay_type="project_management",
        promotion_path=[
            ("Senior PM", 4, 95000),
            ("Program Manager", 8, 125000),
            ("VP of Operations", 12, 175000),
        ],
        unlock_cost=25000, unlock_promotions=3, unlock_level=8,
    ),
}

# ── CEO (special career, unlockable) ──
CEO_CAREER = Career(
    id="ceo",
    title="Chief Executive Officer",
    department="Executive",
    location="office",
    salary_base=200000,
    salary_max=500000,
    education="MBA + 15+ Years Experience",
    skills=["Leadership", "Strategy", "Finance", "Board Relations"],
    uniform="Executive Suit",
    equipment=["Executive Laptop", "Board Reports", "Company Dashboard"],
    vehicle="Mercedes S-Class",
    description="Lead InstaBuilt to industry dominance. Make strategic decisions, "
                "manage the executive team, and drive company growth.",
    gameplay_type="company_strategy",
    promotion_path=[],  # Top of the ladder
    unlock_cost=100000, unlock_promotions=5, unlock_level=15,
)

# Add CEO to the main dict so career shop + all loops see it
CAREERS["ceo"] = CEO_CAREER

ALL_CAREERS = list(CAREERS.values())

# ── Starting career options (accessible via job application) ──
STARTING_CAREERS = [k for k in CAREERS.keys()]

# ── Department colors ──
DEPT_COLORS = {
    "Manufacturing":  C.ORANGE,
    "Logistics":      C.STEEL,
    "Construction":   C.GREEN,
    "Sales":          C.ACCENT,
    "Marketing":      C.PURPLE,
    "Human Resources": C.YELLOW,
    "Engineering":    C.RED,
    "Design":         C.ACCENT2,
    "Operations":     C.GREEN,
    "Executive":      (255, 215, 0),
}

# ── Company stats ──
COMPANY_START = {
    "reputation": 50,
    "bank_balance": 5_000_000,
    "employees": 120,
    "active_contracts": 8,
    "factory_output": 500,        # units/month
    "market_share": 12.5,        # percent
}

# ── Font paths ──
import os
FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
FONT_DEFAULT = None  # pygame default
FONT_MONO = None
