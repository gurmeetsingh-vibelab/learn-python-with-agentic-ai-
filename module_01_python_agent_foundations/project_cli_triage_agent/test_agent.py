"""Unit tests for Module 01 CLI Support Ticket Triage Agent."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent


class TestTriageAgent(unittest.TestCase):
    def test_enterprise_outage_escalates_p1(self) -> None:
        result = agent.triage_ticket("CTO@globex.com ", "Checkout API 503 outage!")
        self.assertEqual(result["intent"], "outage")
        self.assertEqual(result["severity"], "P1")
        self.assertEqual(result["decision"], "escalate_oncall")
        self.assertEqual(result["steps_taken"], 2)

    def test_duplicate_charge_routes_billing_approval(self) -> None:
        result = agent.triage_ticket("dev@indie.io", "Double charge on invoice")
        self.assertEqual(result["intent"], "billing")
        self.assertEqual(result["severity"], "P2")
        self.assertEqual(result["decision"], "escalate_billing_approval")

    def test_general_ticket_auto_resolves(self) -> None:
        result = agent.triage_ticket("someone@free.org", "Where are API keys?")
        self.assertEqual(result["intent"], "general")
        self.assertEqual(result["severity"], "P3")
        self.assertEqual(result["decision"], "auto_resolve")

    def test_max_steps_bound_respected(self) -> None:
        result = agent.triage_ticket("cto@globex.com", "Checkout outage", max_steps=1)
        self.assertEqual(result["steps_taken"], 1)


if __name__ == "__main__":
    unittest.main()
