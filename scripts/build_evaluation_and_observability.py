#!/usr/bin/env python3
"""Build the standalone "Evaluation & observability" module (Generative AI family,
module 9).

A thin config wrapper around build_standalone.build_track. Source is
evaluation-and-observability/; output is evaluation-and-observability-html/.
Two lessons, because the topic is also taught in content/04-evals-observability/
(evals, observability), agentic-ai/reliability-and-evals.md,
technical-product-management/tpm-for-ai-products.md and
building-ai-native-products/from-pixels-to-evals.md. The module README maps where the
depth lives. See GENERATIVE_AI_ROADMAP.md.
Run:  python3 scripts/build_evaluation_and_observability.py
"""
import os
from build_standalone import build_track

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CFG = {
    "src": os.path.join(ROOT, "evaluation-and-observability"),
    "out": os.path.join(ROOT, "evaluation-and-observability-html"),
    "brand": "Evaluation & observability",
    "tagline": "a Generative AI module",
    "title": "Evaluation & observability for the product leader",
    "lede": "Why the eval set is the product spec for a non-deterministic system, "
            "the order to build the eval and observability stack in, who decides "
            "pass or fail, and how far to trust a model judge.",
    "insight": "An AI system's biggest risk is failing quietly. The defence is measurement built in the right order, starting with reading real failures.",
    "meta": ["2 lessons", "+ recap", "knowledge graph", "diagrams included"],
    "callout": "For the product leader",
    "lessons": [
        "why-eval-investment-is-the-job",
        "building-the-eval-stack-in-the-right-order",
    ],
}

if __name__ == "__main__":
    build_track(CFG)
