"""JFET transfer-curve (Shockley) model - N-channel only.

This module implements only the transfer part:
ID = IDSS * (1 - VGS/VP)^2 for VP <= VGS <= 0, with VP < 0.
VGS <= VP is treated as cutoff (ID = 0).
"""


def validate_transfer_params(idss_ma, vp_v):
    """Validate JFET transfer parameters.

    Inputs:
        idss_ma (float): Saturation drain current IDSS in mA. Must be > 0.
        vp_v (float): Pinch-off voltage VP = VGS(off) in V. Must be < 0 for N-channel.

    Output:
        None. Raises ValueError if a parameter is invalid.
    """
    if idss_ma <= 0:
        raise ValueError("IDSS must be > 0 mA.")
    if vp_v >= 0:
        raise ValueError("VP (VGS(off)) must be < 0 V for an N-channel JFET.")


def shockley_id(idss_ma, vgs_v, vp_v):
    """Calculate drain current using the Shockley equation.

    Inputs:
        idss_ma (float): IDSS in mA.
        vgs_v (float): Gate-source voltage VGS in V.
        vp_v (float): Pinch-off voltage VP (VGS(off)) in V, negative.

    Output:
        float: Drain current ID in mA.
            - 0.0 when VGS <= VP (cutoff)
            - IDSS * (1 - VGS/VP)^2 when VP < VGS <= 0
            - Raises ValueError when VGS > 0 (outside valid N-channel transfer range)
    """
    validate_transfer_params(idss_ma, vp_v)
    if vgs_v > 0:
        raise ValueError("VGS must be <= 0 V for this N-channel transfer model.")
    if vgs_v <= vp_v:
        return 0.0
    return idss_ma * (1 - (vgs_v / vp_v)) ** 2


def generate_transfer_curve(idss_ma, vp_v, num_points=41):
    """Generate transfer-curve data points.

    Inputs:
        idss_ma (float): IDSS in mA.
        vp_v (float): VP (VGS(off)) in V, negative.
        num_points (int): Number of VGS samples from VP to 0 V (inclusive).

    Output:
        tuple[list[float], list[float]]: (vgs_values, id_values)
            - vgs_values: VGS points in V (from VP to 0)
            - id_values: corresponding ID points in mA
    """
    validate_transfer_params(idss_ma, vp_v)
    if num_points < 2:
        raise ValueError("num_points must be >= 2.")

    vgs_values = []
    id_values = []
    step = (0 - vp_v) / (num_points - 1)  # VP is negative, so step is positive
    for i in range(num_points):
        vgs = vp_v + i * step
        # Clamp tiny floating-point drift at the ends.
        if abs(vgs) < 1e-12:
            vgs = 0.0
        if abs(vgs - vp_v) < 1e-12:
            vgs = vp_v
        id_ma = shockley_id(idss_ma, vgs, vp_v)
        vgs_values.append(vgs)
        id_values.append(id_ma)
    return vgs_values, id_values


def plot_transfer_curve(vgs_values, id_values, vp_v, idss_ma, output_path="transfer_curve.png"):
    """Plot ID (mA) vs VGS (V) and save the figure.

    Inputs:
        vgs_values (list[float]): VGS data in V.
        id_values (list[float]): ID data in mA.
        vp_v (float): VP (VGS(off)) in V, used for labels/title context.
        idss_ma (float): IDSS in mA, used for labels/title context.
        output_path (str): File path for the saved plot image.

    Output:
        str: The saved plot path.
    """
    import matplotlib.pyplot as plt

    plt.figure(figsize=(7, 4.5))
    plt.plot(vgs_values, id_values, "b-", linewidth=2, label="Shockley transfer curve")
    plt.scatter([vgs_values[0], vgs_values[-1]], [id_values[0], id_values[-1]], color="red", zorder=3)
    plt.title(f"N-channel JFET Transfer Curve (IDSS={idss_ma} mA, VP={vp_v} V)")
    plt.xlabel("VGS (V)")
    plt.ylabel("ID (mA)")
    plt.xlim(vp_v, 0)
    plt.ylim(bottom=0)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    return output_path


def main():
    # Example parameters (from the agreed baseline case): N-channel JFET
    idss_ma = 8.0
    vp_v = -4.0  # VGS(off) = VP, negative for N-channel

    validate_transfer_params(idss_ma, vp_v)
    vgs_values, id_values = generate_transfer_curve(idss_ma, vp_v, num_points=9)

    print("N-channel JFET transfer curve data")
    print(f"IDSS = {idss_ma} mA, VP = VGS(off) = {vp_v} V")
    print("Valid range: VP <= VGS <= 0; VGS <= VP => cutoff (ID = 0)")
    print()
    print(f"{'VGS (V)':>10} {'ID (mA)':>10}")
    for vgs, id_ma in zip(vgs_values, id_values):
        print(f"{vgs:>10.2f} {id_ma:>10.3f}")

    # Cutoff demonstration
    cutoff_vgs = -4.0
    print()
    print(f"Cutoff check: VGS = {cutoff_vgs} V -> ID = {shockley_id(idss_ma, cutoff_vgs, vp_v):.3f} mA")

    try:
        output_path = plot_transfer_curve(vgs_values, id_values, vp_v, idss_ma)
        print(f"Plot saved to: {output_path}")
    except ModuleNotFoundError as e:
        print(f"Plot skipped: {e}. Install matplotlib to generate the plot.")


if __name__ == "__main__":
    main()
