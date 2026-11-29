"""SHARED: checks that the mock follows the contract. Should always pass."""
import unittest

from src import contract
from src.mock import mock_evaluate


class ContractTests(unittest.TestCase):
    def test_example_has_all_inputs(self):
        self.assertEqual(set(contract.EXAMPLE_INPUT), set(contract.INPUT_FIELDS))

    def test_mock_output(self):
        out = mock_evaluate(contract.EXAMPLE_INPUT)
        self.assertEqual(set(out), set(contract.OUTPUT_FIELDS))
        self.assertEqual(set(out["green_parts"]), set(contract.GREEN_PARTS))
        self.assertIn(out["decision"], contract.DECISIONS)
