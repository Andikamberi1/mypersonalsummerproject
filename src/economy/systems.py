"""Economy systems — contracts, manufacturing, logistics, quality control, expansion."""
import random
import math
from dataclasses import dataclass, field
from typing import List, Dict
from ..state import state

@dataclass
class Contract:
    id: int
    client_name: str
    project_type: str
    value: float
    duration_days: int
    progress: float = 0.0
    quality: float = 100.0
    status: str = "pending"  # pending, active, completed, failed
    location_id: str = "site_a"
    modules_required: int = 0
    modules_delivered: int = 0
    workers_assigned: int = 0
    revenue_per_day: float = 0.0

    def __post_init__(self):
        self.revenue_per_day = self.value / max(self.duration_days, 1)

CLIENT_NAMES = [
    "Riverside Development Corp", "CityLine Builders LLC", "Greenfield Housing Authority",
    "Summit Properties Inc", "Atlas Construction Group", "Pinnacle Development",
    "Metro Commercial Realty", "Suncoast Residential", "Oakwood Communities",
    "Harbor View Developers", "Sterling Infrastructure", "Crestview Builders",
]

PROJECT_TYPES = [
    ("Apartment Complex", 250000, 90, 40),
    ("Office Tower", 800000, 180, 60),
    ("School Building", 350000, 120, 50),
    ("Hospital Wing", 1200000, 240, 80),
    ("Shopping Mall", 600000, 150, 55),
    ("Parking Garage", 180000, 60, 30),
    ("Warehouse Facility", 200000, 75, 35),
    ("Single-Family Home", 120000, 45, 15),
    ("Retail Plaza", 400000, 100, 45),
    ("Community Center", 300000, 90, 40),
]

class ContractSystem:
    """Manages InstaBuilt contracts."""
    
    def __init__(self):
        self.contracts: List[Contract] = []
        self.next_id = 1
        self.completed_total = 0
        self.total_revenue = 0.0

    def generate_contract(self) -> Contract:
        """Generate a new contract based on company reputation."""
        ptype, base_val, base_dur, base_modules = random.choice(PROJECT_TYPES)
        rep_mult = 0.8 + state.player.company_stats["reputation"] / 100 * 0.5
        value = int(base_val * rep_mult * random.uniform(0.85, 1.15))
        duration = int(base_dur * random.uniform(0.9, 1.1))
        modules = int(base_modules * random.uniform(0.8, 1.2))
        
        contract = Contract(
            id=self.next_id,
            client_name=random.choice(CLIENT_NAMES),
            project_type=ptype,
            value=value,
            duration_days=duration,
            location_id=random.choice(["site_a", "site_b", "site_c", "site_d", "site_e"]),
            modules_required=modules,
        )
        self.next_id += 1
        return contract

    def accept_contract(self, contract: Contract):
        contract.status = "active"
        self.contracts.append(contract)
        state.player.company_stats["active_contracts"] += 1
        state.add_notification(f"📋 New contract: {contract.project_type} — ${contract.value:,}")

    def progress_contracts(self, days: int = 1):
        """Advance all active contracts."""
        for contract in self.contracts:
            if contract.status != "active":
                continue
            contract.progress += (1.0 / contract.duration_days) * days * 100
            # Random quality events
            if random.random() < 0.05:
                change = random.uniform(-3, 3)
                contract.quality = max(60, min(100, contract.quality + change))
                if change < -1:
                    state.add_notification(f"⚠ Quality issue on {contract.project_type}!")
            
            if contract.progress >= 100:
                self._complete_contract(contract)

    def _complete_contract(self, contract: Contract):
        quality_mult = contract.quality / 100
        final_value = contract.value * quality_mult
        contract.status = "completed"
        self.completed_total += 1
        self.total_revenue += final_value
        state.player.company_stats["active_contracts"] -= 1
        state.player.company_stats["reputation"] += random.uniform(1, 5) * quality_mult
        state.player.completed_contracts += 1
        # Player bonus
        bonus = final_value * 0.01  # 1% commission
        state.player.balance += bonus
        state.add_notification(f"✅ Contract complete: {contract.project_type}! Bonus: ${bonus:,.0f}")

    def get_active_contract(self) -> Contract:
        """Get the next pending/active contract for display."""
        for c in self.contracts:
            if c.status == "active":
                return c
        return None


class ManufacturingSystem:
    """Factory production management."""
    
    def __init__(self):
        self.production_rate = 20  # modules/day
        self.inventory = 50
        self.max_inventory = 200
        self.quality_rating = 85.0  # percentage
        self.workers = 15
        self.efficiency = 1.0
        self.downtime = 0

    def produce(self, days: int = 1):
        """Run production for N days."""
        effective_rate = self.production_rate * self.efficiency * (self.quality_rating / 100)
        produced = int(effective_rate * days)
        # Random events
        if random.random() < 0.03:
            produced = int(produced * 0.5)
            state.add_notification("⚠ Factory slowdown — maintenance needed")
        elif random.random() < 0.02:
            produced = int(produced * 1.3)
            state.add_notification("👍 Factory running at peak efficiency!")
        
        self.inventory = min(self.max_inventory, self.inventory + produced)
        return produced

    def ship_to_site(self, modules: int) -> int:
        """Ship modules from inventory to construction site."""
        shipped = min(modules, self.inventory)
        self.inventory -= shipped
        return shipped

    def upgrade(self):
        """Expand factory capacity."""
        self.max_inventory += 100
        self.production_rate += 10
        self.workers += 5
        state.player.company_stats["expansion_level"] += 1
        state.player.company_stats["factory_output"] = self.production_rate
        state.add_notification("🏭 Factory expanded! Higher production capacity.")


class LogisticsSystem:
    """Manage transportation and deliveries."""
    
    def __init__(self):
        self.trucks = 3
        self.routes = []
        self.delivery_efficiency = 0.9
        self.pending_deliveries: List[Dict] = []

    def schedule_delivery(self, location_id: str, modules: int):
        """Schedule a delivery from warehouse to site."""
        self.pending_deliveries.append({
            "location": location_id,
            "modules": modules,
            "estimated_days": max(1, modules // 15),
            "status": "scheduled",
        })

    def process_deliveries(self):
        """Process pending deliveries."""
        completed = []
        for delivery in self.pending_deliveries[:]:
            delivery["estimated_days"] -= 1
            if delivery["estimated_days"] <= 0:
                delivery["status"] = "delivered"
                completed.append(delivery)
                self.pending_deliveries.remove(delivery)
                # Update contract module delivery
                # (in full game, this would link to contract system)
        return completed

    def add_truck(self):
        self.trucks += 1
        state.add_notification("🚛 New truck added to fleet!")


# Global economy instance
economy = {
    "contracts": ContractSystem(),
    "manufacturing": ManufacturingSystem(),
    "logistics": LogisticsSystem(),
}
