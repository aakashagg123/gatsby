"""Lesson 4: transfer learning and labels.

Checks the invented defect example: how many parameters a new 4-class head trains
on top of a ResNet-50, and how coarse a small test set is. The starting count,
25,557,032, is the figure torchvision lists for ResNet-50.
Run: python3 cnns/code/lesson4_transfer.py
"""


def linear_params(inputs, outputs):
    """Weights plus one bias per output."""
    return inputs * outputs + outputs


def main():
    resnet50 = 25_557_032
    old_head = linear_params(2048, 1000)
    backbone = resnet50 - old_head
    new_head = linear_params(2048, 4)
    total = backbone + new_head
    print(f"backbone {backbone:,}  new head {new_head:,}  total {total:,}")
    assert (old_head, backbone, new_head) == (2_049_000, 23_508_032, 8_196)
    assert total == 23_516_228
    assert round(100 * new_head / total, 3) == 0.035

    # Assumed: 1,200 photos, 4 classes of 300, 20% of each class held out for the test.
    photos, classes = 1200, 4
    per_class = photos // classes
    test_per_class = per_class * 20 // 100
    step = 100 / test_per_class
    print(f"{test_per_class} test photos per class; one mistake moves recall {step:.1f} points")
    assert (per_class, test_per_class) == (300, 60)
    assert round(step, 1) == 1.7
    print("all lesson 4 checks pass")


if __name__ == "__main__":
    main()
