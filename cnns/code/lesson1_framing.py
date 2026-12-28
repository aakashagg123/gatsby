"""Lesson 1: what computer vision does.

Checks the invented shelf example: the labelling bill for three framings, the
intersection over union (IoU) of two pairs of boxes, and the accuracy trap.
Run: python3 cnns/code/lesson1_framing.py
"""


def labelling(images, seconds_each, rate_per_hour):
    """Hours and dollars to label `images` pictures."""
    hours = images * seconds_each / 3600
    return hours, hours * rate_per_hour


def iou(a, b):
    """Boxes are [x1, y1, x2, y2]. Overlap divided by the area the two cover together."""
    w = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = w * h
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union


def main():
    # Assumed: seconds per image, 5,000 images, $30 an hour.
    framings = {"classification": 3, "detection": 10 * 7, "segmentation": 10 * 30}
    bills = {name: labelling(5000, s, 30) for name, s in framings.items()}
    for name, (hours, dollars) in bills.items():
        print(f"{name:14s} {hours:6.1f} hours  ${dollars:,.0f}")
    assert framings["detection"] == 70 and framings["segmentation"] == 300
    assert [round(h, 1) for h, _ in bills.values()] == [4.2, 97.2, 416.7]
    assert [round(d) for _, d in bills.values()] == [125, 2917, 12500]
    assert round(bills["segmentation"][1] / bills["classification"][1]) == 100

    # Two 10 x 10 boxes that share a 5 x 5 corner.
    corner = iou([0, 0, 10, 10], [5, 5, 15, 15])
    print("corner overlap IoU:", round(corner, 3))
    assert round(corner, 3) == 0.143 and corner < 0.5

    # A box twice as tall as the object still reaches 0.5.
    loose = iou([0, 0, 10, 10], [0, 0, 10, 20])
    assert loose == 0.5

    # 95 of 100 shelves are full. "Always say full" is right 95 times and finds no empty shelf.
    truth = ["full"] * 95 + ["empty"] * 5
    guess = ["full"] * 100
    accuracy = sum(t == g for t, g in zip(truth, guess)) / len(truth)
    found = sum(t == g == "empty" for t, g in zip(truth, guess))
    assert accuracy == 0.95 and found == 0
    print("all lesson 1 checks pass")


if __name__ == "__main__":
    main()
