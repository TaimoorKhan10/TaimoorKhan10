from itertools import combinations
import random
import unittest

from toolweigh import catalog, plan, unique


class Planner(unittest.TestCase):
    def test_greedy_is_suboptimal(self):
        r = plan(dict(a=10, b=20, c=30), dict(a=60, b=100, c=120), 50)
        self.assertEqual(r["covered_calls"], 220)

    def test_matches_exhaustive_oracle(self):
        rng = random.Random(61)
        for _ in range(180):
            names = list("abcdefg")
            costs = {n:rng.randint(1, 20) for n in names}
            counts = {n:rng.randint(0, 30) for n in names}
            budget = rng.randint(1, 60)
            optimum = max((sum(counts[n] for n in s), -sum(costs[n] for n in s))
                          for k in range(8) for s in combinations(names,k)
                          if sum(costs[n] for n in s) <= budget)
            r = plan(costs, counts, budget)
            self.assertEqual((r["covered_calls"],-r["selected_bytes"]), optimum)

    def test_pin_and_unknown(self):
        r = plan(dict(a=10,b=4),dict(a=3,b=2,c=5),10,["b"])
        self.assertEqual((r["coverage"],r["unknown_calls"]),(.2,5))
        with self.assertRaises(ValueError):
            plan(dict(a=10),dict(a=3),5,["a"])

    def test_unknown_pin_and_empty_budget(self):
        for limit, pins in [(5,["other"]), (0,[])]:
            with self.assertRaises(ValueError):
                plan(dict(a=10),dict(a=1),limit,pins)

    def test_ties_cost_and_name(self):
        r = plan(dict(z=6,b=5,a=5),dict(a=1,b=1,z=1),6)
        self.assertEqual([t["name"] for t in r["tools"] if t["status"]=="keep"],["a"])

    def test_counts(self):
        for bad in [[], {}, {"a":True}, {"a":-1}, {"a":0}, {"a":1.5}]:
            with self.assertRaises(ValueError):
                plan(dict(a=10),bad,15)

    def test_utf8_and_wrapper(self):
        t = {"name":"雪","inputSchema":{}}
        self.assertEqual(catalog({"result":{"tools":[t]}})["雪"],
                         len('{"name":"雪","inputSchema":{}}'.encode()))

    def test_ambiguous_input(self):
        t = {"name":"a","inputSchema":{}}
        for data in [{}, {"tools":[t,t]}, {"tools":[t],"nextCursor":"more"}]:
            with self.assertRaises(ValueError):
                catalog(data)
        with self.assertRaises(ValueError):
            unique([("x",1),("x",2)])
