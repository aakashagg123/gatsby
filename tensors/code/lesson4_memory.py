"""Lesson 4: batching, memory and precision. Will it fit, and what do the number formats trade?

Part A is a training-memory calculator. Part B shows what float16 and bfloat16 do to numbers.

Run: python3 lesson4_memory.py
"""
import math
import struct

GiB = 2 ** 30   # binary gigabytes. Papers often quote decimal GiB (10^9 bytes).

# Bytes of "model state" per parameter, for each training setup. Each part is listed.
SCHEMES = {
    "fp32 + SGD":            {"weights": 4, "gradients": 4},
    "fp32 + SGD momentum":   {"weights": 4, "gradients": 4, "momentum": 4},
    "fp32 + Adam":           {"weights": 4, "gradients": 4, "adam_m": 4, "adam_v": 4},
    # Mixed precision keeps fp16 copies for the forward and backward pass, and fp32 "master" copies for the update.
    "mixed precision + Adam": {"weights fp16": 2, "gradients fp16": 2, "master weights fp32": 4, "adam_m": 4, "adam_v": 4},
}


def state_bytes(params, scheme):
    return params * sum(SCHEMES[scheme].values())


def inference_bytes(params, bytes_per_weight):
    return params * bytes_per_weight


def activation_bytes(batch, layers, tokens, width, bytes_per_number):
    """A simplified, invented model: each layer keeps one (tokens, width) output per sample for the backward pass.
    Real networks keep several tensors per layer, so this is a lower bound."""
    return batch * layers * tokens * width * bytes_per_number


def largest_batch(budget, states, per_sample_activation):
    spare = budget - states
    return max(0, int(spare // per_sample_activation))


# ---- number formats --------------------------------------------------------------------
def round_fp32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def round_fp16(x):
    try:
        return struct.unpack("<e", struct.pack("<e", x))[0]
    except OverflowError:
        return math.copysign(math.inf, x)


def round_bf16(x):
    """bfloat16 is the top 16 bits of a float32: the same 8 exponent bits, only 7 fraction bits."""
    bits = struct.unpack("<I", struct.pack("<f", x))[0]
    bits += 0x7FFF + ((bits >> 16) & 1)            # round to nearest, ties to even
    return struct.unpack("<f", struct.pack("<I", bits & 0xFFFF0000))[0]


def accumulate(start, step, times, rounder):
    total = start
    for _ in range(times):
        total = rounder(total + step)
    return total


def main():
    # Part A: memory.
    params = 1.5e9
    states = {name: state_bytes(params, name) for name in SCHEMES}
    weights_fp16 = inference_bytes(params, 2)
    p7 = 7e9
    infer7 = inference_bytes(p7, 2)
    train7 = state_bytes(p7, "mixed precision + Adam")

    layers, tokens, width = 32, 2048, 4096
    per_sample = activation_bytes(1, layers, tokens, width, 2)
    device = 80 * GiB                                       # an invented device with 80 GiB
    small_model = 1.0e9
    small_states = state_bytes(small_model, "mixed precision + Adam")
    batch_fit = largest_batch(device, small_states, per_sample)
    batch_fit_after_halving = largest_batch(device, small_states, per_sample / 2)

    # Part B: formats.
    eps = {"float32": 2.0 ** -23, "float16": 2.0 ** -10, "bfloat16": 2.0 ** -7}
    fp16_max = round_fp16(65504.0)
    fp16_over = round_fp16(70000.0)
    bf16_70000 = round_bf16(70000.0)
    tiny = 1e-8
    fp16_tiny, bf16_tiny = round_fp16(tiny), round_bf16(tiny)
    scale = 1024.0
    scaled_back = round_fp16(tiny * scale) / scale          # loss scaling: multiply, store, divide
    stall16 = accumulate(1.0, 1e-4, 10000, round_fp16)
    stall32 = accumulate(1.0, 1e-4, 10000, round_fp32)
    stall_bf = accumulate(1.0, 1e-4, 10000, round_bf16)
    largest = {"float32": struct.unpack("<f", struct.pack("<I", 0x7F7FFFFF))[0],
               "bfloat16": struct.unpack("<f", struct.pack("<I", 0x7F7F0000))[0]}
    rounders = {"float32": round_fp32, "float16": round_fp16, "bfloat16": round_bf16}
    step_ok = {name: (rounders[name](1.0 + e) == 1.0 + e, rounders[name](1.0 + e / 2) == 1.0)
               for name, e in eps.items()}
    smallest16 = (round_fp16(2.0 ** -24), round_fp16(2.0 ** -26))
    return dict(states=states, weights_fp16=weights_fp16, infer7=infer7, train7=train7, per_sample=per_sample,
                batch_fit=batch_fit, batch_fit_half=batch_fit_after_halving, small_states=small_states,
                eps=eps, fp16_max=fp16_max, fp16_over=fp16_over, bf16_70000=bf16_70000, fp16_tiny=fp16_tiny,
                bf16_tiny=bf16_tiny, scaled_back=scaled_back, stall_bf=stall_bf, largest=largest, step_ok=step_ok, smallest16=smallest16,
                stall16=stall16, stall32=stall32,
                one_plus_fp16=round_fp16(1.0 + 2.0 ** -11), one_plus_bf16=round_bf16(1.0 + 2.0 ** -8))


if __name__ == "__main__":
    r = main()
    print("model state for a 1.5 billion parameter model (GiB):")
    for name, b in r["states"].items():
        print(f"  {name:24s} {b / GiB:6.1f} GiB  ({b / 1.5e9:.0f} bytes per parameter)")
    print(f"weights alone at float16: {r['weights_fp16'] / GiB:.1f} GiB")
    print(f"7 billion parameters: inference at float16 {r['infer7'] / GiB:.0f} GiB; "
          f"training state with mixed precision + Adam {r['train7'] / GiB:.0f} GiB, before any activations")
    print(f"activations per sample (invented 32-layer model, 2,048 tokens, width 4,096, float16): {r['per_sample'] / GiB:.2f} GiB")
    print(f"1B-parameter model on an 80 GiB device: state {r['small_states'] / GiB:.0f} GiB, largest batch {r['batch_fit']}; "
          f"with half the activation memory per sample: {r['batch_fit_half']}")
    print("machine epsilon (smallest step near 1.0):", {k: f"{v:.2e}" for k, v in r["eps"].items()})
    print(f"float16 holds 65504 as {r['fp16_max']:.0f}, but 70000 becomes {r['fp16_over']}; bfloat16 keeps 70000 as {r['bf16_70000']:.0f}")
    print(f"1e-8 becomes {r['fp16_tiny']} in float16 and {r['bf16_tiny']:.3e} in bfloat16")
    print(f"loss scaling: 1e-8 x 1024, stored in float16, divided back = {r['scaled_back']:.4e}")
    print(f"adding 0.0001 ten thousand times to 1.0: float16 gives {r['stall16']}, bfloat16 gives {r['stall_bf']}, float32 gives {r['stall32']:.4f}")
    s = r["states"]
    assert s["fp32 + Adam"] == 24e9 and s["mixed precision + Adam"] == 24e9      # 16 bytes per parameter, 1.5e9 parameters
    assert s["fp32 + SGD"] == 12e9 and s["fp32 + SGD momentum"] == 18e9
    assert [round(s[k] / GiB, 1) for k in SCHEMES] == [11.2, 16.8, 22.4, 22.4]
    assert r["weights_fp16"] == 3e9 and round(r["weights_fp16"] / GiB, 1) == 2.8
    assert r["infer7"] == 14e9 and r["train7"] == 112e9
    assert round(r["infer7"] / GiB, 1) == 13.0 and round(r["train7"] / GiB, 1) == 104.3
    assert r["per_sample"] == GiB // 2
    assert round(r["small_states"] / GiB, 1) == 14.9 and round(80 - r["small_states"] / GiB, 1) == 65.1
    assert r["batch_fit"] == 130 and r["batch_fit_half"] == 260
    assert r["eps"] == {"float32": 2.0 ** -23, "float16": 2.0 ** -10, "bfloat16": 2.0 ** -7}
    assert all(all(pair) for pair in r["step_ok"].values())
    assert [f"{r['eps'][k]:.1e}" for k in ("float32", "float16", "bfloat16")] == ["1.2e-07", "9.8e-04", "7.8e-03"]
    assert [f"{v:.1e}" for v in r["largest"].values()] == ["3.4e+38", "3.4e+38"]
    assert r["fp16_max"] == 65504.0 and math.isinf(r["fp16_over"]) and r["bf16_70000"] == 70144.0
    assert r["fp16_tiny"] == 0.0 and f"{r['bf16_tiny']:.4e}" == "1.0012e-08"
    assert r["smallest16"] == (2.0 ** -24, 0.0)
    assert f"{r['scaled_back']:.4e}" == "1.0012e-08"
    assert r["stall16"] == 1.0 and r["stall_bf"] == 1.0 and round(r["stall32"], 4) == 2.0002
    assert r["one_plus_fp16"] == 1.0 and r["one_plus_bf16"] == 1.0
    assert round(60e9 / GiB) == 56                                  # the ZeRO paper's "about 60 GB" activation example
    print("lesson 4 ok")
