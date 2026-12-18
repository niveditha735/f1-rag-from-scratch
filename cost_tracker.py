import json
import time

# Price per 1 million tokens, in dollars.
# Replace example numbers with real prices from your provider.
PRICES = {
    "example-small": {"input": 0.10, "output": 0.40},
    "example-large": {"input": 2.00, "output": 8.00},
}


class CostTracker:
    def __init__(self, budget=None):
        self.records = []
        self.budget = budget

    def record(self, model, input_tokens, output_tokens, step="unnamed"):
        price = PRICES[model]
        cost = (input_tokens * price["input"] + output_tokens * price["output"]) / 1_000_000
        self.records.append({
            "time": time.time(),
            "model": model,
            "step": step,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost": cost,
        })
        self.check_budget()
        return cost

    def check_budget(self):
        if self.budget is not None and self.total_cost() >= self.budget:
            raise RuntimeError(
                "Budget exceeded: $%.6f of $%.6f" % (self.total_cost(), self.budget)
            )

    def total_cost(self):
        return sum(r["cost"] for r in self.records)

    def cost_by(self, key):
        totals = {}
        for r in self.records:
            totals[r[key]] = totals.get(r[key], 0) + r["cost"]
        return totals

    def report(self):
        print("\n=== Agent cost report ===")
        print("Calls:", len(self.records))
        print("Total cost: $%.6f" % self.total_cost())
        for key in ("model", "step"):
            print("\nBy " + key + ":")
            for name, cost in sorted(self.cost_by(key).items(), key=lambda x: -x[1]):
                print("  %-15s $%.6f" % (name, cost))

    def save(self, filename="cost_log.json"):
        with open(filename, "w") as f:
            json.dump(self.records, f, indent=2)
