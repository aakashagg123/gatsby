"""Lesson 3: training is a loop. Measure the error, nudge every knob to reduce it, repeat.

Run: python3 lesson3_gradient_descent.py
"""
import math

from data import make_customers, split, standardize
from lesson1_rules_vs_learning import balanced_accuracy


def one_knob(start=0.0, target=3.0, lr=0.1, steps=5):
    """The smallest possible training run: one knob w, loss = (w - target)^2.

    The slope of the loss is 2 * (w - target). Each step moves w a little downhill.
    """
    w, path = start, [start]
    for _ in range(steps):
        slope = 2 * (w - target)
        w = w - lr * slope
        path.append(round(w, 4))
    return path


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def log_loss(weights, bias, rows, labels):
    """Average 'surprise' of the model. Lower is better. 0.693 is a coin flip."""
    total = 0.0
    for x, y in zip(rows, labels):
        p = min(max(sigmoid(sum(w * v for w, v in zip(weights, x)) + bias), 1e-9), 1 - 1e-9)
        total += -(y * math.log(p) + (1 - y) * math.log(1 - p))
    return total / len(rows)


def train_logistic(rows, labels, lr=0.5, epochs=150):
    """Logistic regression by full-batch gradient descent. Returns (weights, bias, loss_curve)."""
    n, d = len(rows), len(rows[0])
    weights, bias, curve = [0.0] * d, 0.0, []
    for _ in range(epochs):
        grad_w, grad_b = [0.0] * d, 0.0
        for x, y in zip(rows, labels):
            err = sigmoid(sum(w * v for w, v in zip(weights, x)) + bias) - y   # prediction minus truth
            for j in range(d):
                grad_w[j] += err * x[j]
            grad_b += err
        weights = [w - lr * g / n for w, g in zip(weights, grad_w)]           # step downhill
        bias -= lr * grad_b / n
        curve.append(log_loss(weights, bias, rows, labels))
    return weights, bias, curve


def predict(weights, bias, rows):
    return [sigmoid(sum(w * v for w, v in zip(weights, x)) + bias) for x in rows]


def main():
    rows, labels = make_customers(4000)
    tr_x, tr_y, te_x, te_y = split(rows, labels)
    tr_x, te_x = standardize(tr_x, [te_x])
    base_rate = sum(tr_y) / len(tr_y)
    baseline_loss = log_loss([0.0] * 4, math.log(base_rate / (1 - base_rate)), te_x, te_y)
    w, b, curve = train_logistic(tr_x, tr_y)
    test_loss = log_loss(w, b, te_x, te_y)
    cut = base_rate
    bal = balanced_accuracy([1 if p >= cut else 0 for p in predict(w, b, te_x)], te_y)
    _, _, slow = train_logistic(tr_x, tr_y, lr=0.01, epochs=150)
    _, _, wild = train_logistic(tr_x, tr_y, lr=60.0, epochs=20)
    # Loss on the held-back rows after 1, 10 and 150 passes. Watched only: no choice is made from it.
    held = {e: log_loss(*train_logistic(tr_x, tr_y, epochs=e)[:2], te_x, te_y) for e in (1, 10, 150)}
    return dict(held=held, path=one_knob(), curve=curve, baseline_loss=baseline_loss, test_loss=test_loss,
                balanced=bal, weights=w, slow=slow, wild=wild)


if __name__ == "__main__":
    r = main()
    print("one knob:", r["path"])
    print(f"loss at epoch 1 {r['curve'][0]:.3f}, epoch 10 {r['curve'][9]:.3f}, epoch 150 {r['curve'][-1]:.3f}")
    print(f"test loss {r['test_loss']:.3f} against {r['baseline_loss']:.3f} for 'always predict the average'")
    print(f"balanced accuracy at the base-rate cutoff {r['balanced']:.3f}")
    print(f"slow learning rate: loss after 150 epochs {r['slow'][-1]:.3f}")
    print(f"wild learning rate: first losses {[round(x, 2) for x in r['wild'][:6]]}, "
          f"range over {len(r['wild'])} epochs {min(r['wild']):.2f} to {max(r['wild']):.2f}")
    assert all(a >= b - 1e-12 for a, b in zip(r["curve"], r["curve"][1:]))   # loss only falls
    # Every number quoted in lesson 3 (and 67.4 in lesson 1, the weights in the glossary).
    assert r["path"] == [0.0, 0.6, 1.08, 1.464, 1.7712, 2.017]
    assert [round(r["curve"][i], 3) for i in (0, 9, 99, 149)] == [0.636, 0.453, 0.403, 0.403]
    assert {e: round(v, 3) for e, v in r["held"].items()} == {1: 0.638, 10: 0.466, 150: 0.424}
    assert round(r["baseline_loss"], 3) == 0.482 and round(r["test_loss"], 3) == 0.424
    assert [round(w, 2) for w in r["weights"]] == [-0.70, 0.69, -0.41, 0.13]
    assert round(100 * r["balanced"], 1) == 67.4
    assert len(r["slow"]) == 150 and round(r["slow"][-1], 3) == 0.563
    assert len(r["wild"]) == 20 and round(min(r["wild"]), 2) == 0.92 and round(max(r["wild"]), 2) == 3.69
    last = r["wild"][-5:]                                                     # still swinging at the end
    assert (round(min(last), 2), round(max(last), 2)) == (0.94, 2.23)
    assert round(math.log(2), 3) == 0.693 and round(-math.log(0.02), 2) == 3.91   # log-loss examples
    rows, labels = make_customers(4000)
    assert sum(split(rows, labels)[1]) == 540                                 # cutoff = 540 / 3,000 = 18%
    print("lesson 3 ok")
