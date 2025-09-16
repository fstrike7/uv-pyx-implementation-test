"""CLI entry point for the GPU simulation demo."""
from __future__ import annotations

import argparse
from typing import Sequence

from .gpu import backend_name, run_simulation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the GPU simulation demo")
    parser.add_argument(
        "--vector-size",
        type=int,
        default=100_000,
        help="Length of the input vector to process",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=5,
        help="How many times to repeat the workload",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    result = run_simulation(vector_size=args.vector_size, iterations=args.iterations)
    print(f"Backend       : {backend_name()}")
    print(f"Vector size   : {result.vector_size}")
    print(f"Iterations    : {args.iterations}")
    print(f"Checksum      : {result.checksum:.4f}")
    print(f"Elapsed (s)   : {result.elapsed_seconds:.6f}")


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    main()
