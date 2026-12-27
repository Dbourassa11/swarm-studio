import unittest

from swarm_studio import Commission, Placement, Registry, Skill
from swarm_studio import demo_registry, run_commission


class SwarmStudioTest(unittest.TestCase):
    def test_routing_best_cover_first(self):
        registry = demo_registry()
        routed = registry.route(Commission("x", ("build", "evaluation")))
        self.assertEqual(routed[0].name, "builder")

    def test_unregistered_skill_rejected(self):
        registry = Registry()
        registry.register_skill(Skill("research", "r"))
        with self.assertRaises(ValueError):
            registry.register_placement(
                Placement("p", "role", ("research", "telepathy")))

    def test_commission_delivers_with_dual_signoff(self):
        registry = demo_registry()
        products = run_commission(
            registry,
            Commission("LLM evaluation report",
                       ("research", "build", "evaluation")),
            human_signer="david-charles-bourassa")
        self.assertTrue(products)
        for product in products:
            self.assertTrue(product.delivered)
            self.assertNotEqual(product.ai_signer, product.placement)
            self.assertEqual(len(product.fingerprint), 64)

    def test_producer_cannot_human_sign_own_commission(self):
        registry = demo_registry()
        with self.assertRaises(ValueError):
            run_commission(registry, Commission("x", ("research",)),
                           human_signer="commissioning-human")


if __name__ == "__main__":
    unittest.main()
