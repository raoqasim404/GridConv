import unittest
from ai_optimizer import CONFIGS, exhaustive_search, genetic_search, hill_climb, neighbors

class SearchTests(unittest.TestCase):
    def test_state_space_and_neighbors(self):
        self.assertEqual(len(CONFIGS), 16)
        self.assertTrue(neighbors((32, 2)))
        self.assertTrue(all(x in CONFIGS for x in neighbors((32, 2))))
    def test_algorithms_return_valid_candidate(self):
        for result in (hill_climb(), genetic_search(), exhaustive_search()):
            self.assertIn(result.config, CONFIGS)
            self.assertGreater(result.evaluations, 0)
    def test_exhaustive_is_optimal_for_defined_proxy(self):
        self.assertLessEqual(exhaustive_search().score, hill_climb().score)
        self.assertLessEqual(exhaustive_search().score, genetic_search().score)
    def test_ga_reproducible(self):
        self.assertEqual(genetic_search(), genetic_search())
    def test_local_and_global_search_agree_with_exhaustive(self):
        optimum = exhaustive_search()
        self.assertEqual(optimum.config, (64, 4))
        for result in (hill_climb(), genetic_search()):
            self.assertEqual(result.config, optimum.config)
            self.assertAlmostEqual(result.score, optimum.score, places=9)

if __name__ == '__main__':
    unittest.main()
