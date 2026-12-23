#!/usr/bin/env python3
"""气动气缸推力计算器（零依赖）。

理论推力 = π/4 × D² × P
理论拉力 = π/4 × (D² − d²) × P

其中 D 为缸径（mm），d 为活塞杆径（mm），P 为使用压力（MPa）。
因为 1 MPa = 1 N/mm²，缸径用 mm、压力用 MPa 时，结果直接是 N。

注意：算出的是理论值。实际出力受摩擦、背压、速度等影响会更小，
选型时请留负载率余量，或用 --efficiency 给一个效率系数估算。
"""

import argparse
import math
import sys

KGF_PER_N = 1.0 / 9.80665  # 1 kgf = 9.80665 N


def calc(bore_mm, rod_mm=0.0, pressure_mpa=0.5, efficiency=1.0):
    """计算气缸推力/拉力。

    参数：
        bore_mm: 缸径（mm），必须 > 0
        rod_mm: 活塞杆径（mm），默认 0，必须 >= 0 且 < 缸径
        pressure_mpa: 使用压力（MPa），必须 > 0
        efficiency: 效率系数，默认 1.0（理论值），必须在 (0, 1] 内

    返回 dict，含推力/拉力的 N 与 kgf（已乘效率系数）。
    参数非法时抛 ValueError。
    """
    if bore_mm <= 0:
        raise ValueError("缸径必须大于 0")
    if rod_mm < 0:
        raise ValueError("杆径不能为负数")
    if rod_mm >= bore_mm:
        raise ValueError("杆径必须小于缸径")
    if pressure_mpa <= 0:
        raise ValueError("使用压力必须大于 0")
    if not 0 < efficiency <= 1:
        raise ValueError("效率系数必须在 (0, 1] 之间")

    push_n = math.pi / 4 * bore_mm**2 * pressure_mpa * efficiency
    pull_n = math.pi / 4 * (bore_mm**2 - rod_mm**2) * pressure_mpa * efficiency
    return {
        "bore_mm": bore_mm,
        "rod_mm": rod_mm,
        "pressure_mpa": pressure_mpa,
        "efficiency": efficiency,
        "push_n": push_n,
        "push_kgf": push_n * KGF_PER_N,
        "pull_n": pull_n,
        "pull_kgf": pull_n * KGF_PER_N,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="气动气缸推力计算器：按缸径、杆径和使用压力算理论推力/拉力。"
    )
    parser.add_argument("--bore", type=float, required=True, help="缸径（mm）")
    parser.add_argument(
        "--rod", type=float, default=0.0, help="活塞杆径（mm），可选，默认 0"
    )
    parser.add_argument(
        "--pressure", type=float, required=True, help="使用压力（MPa）"
    )
    parser.add_argument(
        "--efficiency",
        type=float,
        default=1.0,
        help="效率系数（0~1），可选，默认 1.0 即理论值；如 0.85 估算实际出力",
    )
    args = parser.parse_args(argv)

    try:
        r = calc(args.bore, args.rod, args.pressure, args.efficiency)
    except ValueError as e:
        print(f"错误：{e}", file=sys.stderr)
        return 2

    print(f"缸径：{r['bore_mm']:g} mm")
    print(f"杆径：{r['rod_mm']:g} mm")
    print(f"使用压力：{r['pressure_mpa']:g} MPa")
    if r["efficiency"] == 1.0:
        print("效率系数：1.0（以下为理论值）")
    else:
        print(f"效率系数：{r['efficiency']:g}（以下为实际出力估算）")
    print(f"推力：{r['push_n']:.1f} N（{r['push_kgf']:.1f} kgf）")
    print(f"拉力：{r['pull_n']:.1f} N（{r['pull_kgf']:.1f} kgf）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
