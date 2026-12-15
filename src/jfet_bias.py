"""N-channel JFET voltage-divider bias / Q-point analysis.

Topology (DC): VDD -> R1/R2 divider to gate, RD to drain, RS to source.
Assumptions: N-channel JFET, IG ~= 0 (gate reverse-biased), Shockley model.
Units (fixed): VDD/VGS/VP in V, IDSS/ID in mA, R1/R2/RD/RS in kOhm.
Note: mA * kOhm = V (consistent), so no unit conversion is needed.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from jfet_transfer import generate_transfer_curve, shockley_id, validate_transfer_params


def validate_bias_inputs(vdd_v, r1_kohm, r2_kohm, rd_kohm, rs_kohm, idss_ma, vgs_off_v):
    """Validate voltage-divider bias inputs.

    Inputs:
        vdd_v (float): Supply voltage in V. Must be > 0.
        r1_kohm (float): Upper divider resistor in kOhm. Must be >= 0.
        r2_kohm (float): Lower divider resistor in kOhm. Must be >= 0.
        rd_kohm (float): Drain resistor in kOhm. Must be >= 0.
        rs_kohm (float): Source resistor in kOhm. Must be >= 0.
        idss_ma (float): IDSS in mA. Must be > 0.
        vgs_off_v (float): VP = VGS(off) in V. Must be < 0 for N-channel.

    Output:
        list[str]: validation error messages (empty if all inputs are valid).
    """
    errors = []
    if vdd_v <= 0:
        errors.append("VDD must be > 0 V.")
    if r1_kohm < 0 or r2_kohm < 0 or rd_kohm < 0 or rs_kohm < 0:
        errors.append("Resistances (R1, R2, RD, RS) must be >= 0 kOhm.")
    if (r1_kohm + r2_kohm) == 0:
        errors.append("R1 + R2 must be > 0 kOhm (to avoid divide-by-zero in VG).")
    # Reuse transfer-parameter checks (IDSS > 0, VP < 0).
    try:
        validate_transfer_params(idss_ma, vgs_off_v)
    except ValueError as e:
        errors.append(str(e))
    return errors


def calculate_vg(vdd_v, r1_kohm, r2_kohm):
    """Calculate gate voltage from the divider (IG ~= 0).

    Inputs:
        vdd_v (float): VDD in V.
        r1_kohm (float): R1 in kOhm.
        r2_kohm (float): R2 in kOhm.

    Output:
        float: VG in V. (kOhm ratio is unitless, so result is V.)
    """
    return vdd_v * r2_kohm / (r1_kohm + r2_kohm)


def solve_q_point(vdd_v, r1_kohm, r2_kohm, rd_kohm, rs_kohm, idss_ma, vgs_off_v):
    """Solve N-channel JFET voltage-divider bias Q-point.

    Inputs:
        vdd_v, r1_kohm, r2_kohm, rd_kohm, rs_kohm, idss_ma, vgs_off_v
        (same units as validate_bias_inputs).

    Output:
        dict with:
            vg_v (float): gate voltage in V
            vgsq_v (float): VGSQ in V
            idq_ma (float): IDQ in mA
            vdsq_v (float): VDSQ in V
            region (str): Cutoff / Ohmic/Triode / Saturation/Active / Boundary
            warnings (list[str]): warning messages (empty means no warning)
            assumption_note (str): note when saturation-model assumptions fail
    """
    vg_v = calculate_vg(vdd_v, r1_kohm, r2_kohm)
    warnings = []
    assumption_note = ""

    # Bias line: VGS = VG - ID*RS  (mA*kOhm = V)
    # Shockley:  ID = IDSS*(1 - VGS/VP)^2, VP = VGS(off) < 0
    if rs_kohm == 0:
        # No quadratic needed: VGS is fixed by divider.
        vgsq_v = vg_v
    else:
        # Quadratic A*VGS^2 + B*VGS + C = 0 derived from:
        # (VG - VGS)/RS = IDSS*(1 - VGS/VP)^2
        vp = vgs_off_v
        a = (idss_ma * rs_kohm) / (vp ** 2)
        b = (-2 * idss_ma * rs_kohm / vp) + 1
        c = (idss_ma * rs_kohm) - vg_v
        discriminant = b ** 2 - 4 * a * c
        if discriminant < 0:
            # No real intersection; treat as cutoff-like/non-physical for this model.
            vgsq_v = vg_v
            idq_ma = 0.0
            vdsq_v = vdd_v
            warnings.append("No real Shockley/load-line intersection; result forced to cutoff-like state.")
            return {
                "vg_v": vg_v, "vgsq_v": vgsq_v, "idq_ma": idq_ma, "vdsq_v": vdsq_v,
                "region": "Cutoff", "warnings": warnings,
                "assumption_note": "Model assumptions failed (no valid operating intersection).",
            }

        sqrt_disc = discriminant ** 0.5
        root1 = (-b + sqrt_disc) / (2 * a)
        root2 = (-b - sqrt_disc) / (2 * a)
        candidates = [root1, root2]

        # Physically valid for N-channel transfer model: VP <= VGS <= 0.
        valid = [r for r in candidates if (vgs_off_v <= r <= 0)]
        if len(valid) == 1:
            vgsq_v = valid[0]
        elif len(valid) > 1:
            # Prefer the root closer to 0 (less negative) as the normal operating root.
            vgsq_v = max(valid)
            warnings.append("Multiple valid roots found; selected the less-negative VGS root.")
        else:
            # No valid root in [VP, 0]. Pick the closest root for reporting but warn.
            # This can indicate cutoff or forward-bias condition.
            vgsq_v = min(candidates, key=lambda r: abs(r))
            warnings.append("No physically valid root in VP <= VGS <= 0; reporting nearest root with warning.")

    # Compute IDQ from Shockley model where applicable.
    if vgsq_v <= vgs_off_v:
        idq_ma = 0.0
        if vgsq_v < vgs_off_v:
            warnings.append("VGS is below VP (VGS(off)); device is in cutoff (ID ~= 0).")
    elif vgsq_v > 0:
        # Outside normal N-channel reverse-bias assumption; still compute model value cautiously.
        idq_ma = idss_ma * (1 - (vgsq_v / vgs_off_v)) ** 2
        warnings.append("VGS > 0 V: gate may be forward-biased (outside normal N-channel assumption).")
    else:
        idq_ma = shockley_id(idss_ma, vgsq_v, vgs_off_v)

    # VDS from KVL: VDD = ID*RD + VDS + ID*RS (mA*kOhm = V)
    vdsq_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)

    # Region classification (n-channel, VP/VGS(off) negative)
    vp = vgs_off_v
    saturation_limit = vgsq_v - vp  # VDS must be >= this for saturation

    if vgsq_v <= vp or idq_ma <= 1e-9:
        region = "Cutoff"
        if "cutoff" not in " ".join(warnings).lower():
            warnings.append("Cutoff region: IDQ is approximately 0 mA (not a normal amplifying Q-point).")
        assumption_note = "Saturation Shockley operating-point assumption is not valid in cutoff."
    elif abs(vdsq_v - saturation_limit) < 1e-9:
        region = "Boundary (Saturation/Ohmic)"
        warnings.append("Q-point is at the saturation/ohmic boundary (VDS == VGS - VP).")
        assumption_note = "Boundary condition; check model assumptions carefully."
    elif vdsq_v >= saturation_limit:
        region = "Saturation/Active"
    else:
        region = "Ohmic/Triode"
        warnings.append("VDS < VGS - VP: outside saturation. Shockley result may not represent real ohmic behavior.")
        assumption_note = "Saturation-model assumptions FAIL in ohmic/triode region (not a false success)."

    if vdsq_v < 0:
        warnings.append("VDS is negative; circuit parameters are not physically realistic for this DC model.")

    return {
        "vg_v": vg_v,
        "vgsq_v": vgsq_v,
        "idq_ma": idq_ma,
        "vdsq_v": vdsq_v,
        "region": region,
        "warnings": warnings,
        "assumption_note": assumption_note,
        "saturation_limit_v": saturation_limit,
    }


def plot_transfer_and_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vgs_off_v, result, output_path="qpoint_plot.png"):
    """Plot transfer curve, bias/load line, and Q-point.

    Inputs:
        vdd_v, rd_kohm, rs_kohm, idss_ma, vgs_off_v: circuit/device values (V, kOhm, mA, V).
        result (dict): output from solve_q_point().
        output_path (str): image filename.

    Output:
        str: saved plot path.
    """
    import matplotlib.pyplot as plt

    vgs_curve, id_curve = generate_transfer_curve(idss_ma, vgs_off_v, num_points=200)
    vg = result["vg_v"]

    plt.figure(figsize=(7.5, 5))
    plt.plot(vgs_curve, id_curve, "b-", linewidth=2, label="Shockley transfer curve")

    # Bias/load line: VGS = VG - ID*RS => ID = (VG - VGS)/RS
    if rs_kohm == 0:
        # Vertical line at VGS = VG
        y_max = max(idss_ma, result["idq_ma"], 1.0) * 1.1
        plt.plot([vg, vg], [0, y_max], "g--", linewidth=1.8, label=f"Bias line (RS=0, VGS=VG={vg:.3f} V)")
    else:
        # Two points: at ID=0 -> VGS=VG; at VGS=VP -> ID=(VG-VP)/RS
        id_at_vp = (vg - vgs_off_v) / rs_kohm
        vgs_line = [vgs_off_v, vg]
        id_line = [id_at_vp, 0.0]
        plt.plot(vgs_line, id_line, "g--", linewidth=1.8, label="Bias/load line")

    # Q-point
    plt.scatter([result["vgsq_v"]], [result["idq_ma"]], color="red", zorder=5, label="Q-point")
    plt.annotate(
        f"Q ({result['vgsq_v']:.3f} V, {result['idq_ma']:.3f} mA)\n{result['region']}",
        xy=(result["vgsq_v"], result["idq_ma"]),
        xytext=(10, 10), textcoords="offset points",
        fontsize=9,
        bbox={"boxstyle": "round,pad=0.2", "fc": "white", "alpha": 0.8},
    )

    # Warning label on plot
    if result["warnings"]:
        warn_text = "WARNING: " + result["warnings"][0]
        plt.text(
            0.02, 0.02, warn_text, transform=plt.gca().transAxes,
            fontsize=8, color="darkred", va="bottom",
            bbox={"boxstyle": "round,pad=0.3", "fc": "#fff3f3", "ec": "darkred", "alpha": 0.9},
        )

    plt.title("N-channel JFET Voltage-Divider Bias (Transfer Curve + Load Line)")
    plt.xlabel("VGS (V)")
    plt.ylabel("ID (mA)")
    plt.xlim(min(vgs_off_v, result["vgsq_v"]) - 0.5, max(0.5, vg + 0.5, result["vgsq_v"] + 0.5))
    plt.ylim(bottom=0)
    plt.grid(True, alpha=0.3)
    plt.legend(loc="best")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    return output_path


def format_number(value, decimals=3):
    return f"{value:.{decimals}f}"


def print_result(result):
    """Print calculation result to CLI."""
    print()
    print("=== DC Bias / Q-point Result ===")
    print(f"VG   = {format_number(result['vg_v'])} V")
    print(f"VGSQ = {format_number(result['vgsq_v'])} V")
    print(f"IDQ  = {format_number(result['idq_ma'])} mA")
    print(f"VDSQ = {format_number(result['vdsq_v'])} V")
    print(f"Region: {result['region']}")
    print(f"Saturation check: VDSQ >= VGSQ - VP ?  {format_number(result['vdsq_v'])} >= {format_number(result['saturation_limit_v'])} V")
    if result["warnings"]:
        for w in result["warnings"]:
            print(f"WARNING: {w}")
    if result["assumption_note"]:
        print(f"NOTE: {result['assumption_note']}")
    else:
        print("NOTE: Q-point is within saturation-model assumptions.")


def prompt_float(label):
    """Read a float from interactive prompt."""
    while True:
        raw = input(label).strip()
        try:
            return float(raw)
        except ValueError:
            print("Invalid number. Please enter a numeric value.")


def main():
    print("N-channel JFET Voltage-Divider Bias Analyzer (DC Q-point)")
    print("Units (fixed): VDD/VGS(off) in V, IDSS in mA, R1/R2/RD/RS in kOhm")
    print("Convention: VP = VGS(off) is negative for N-channel. IG ~= 0.")
    print()

    vdd_v = prompt_float("Enter VDD (V): ")
    r1_kohm = prompt_float("Enter R1 (kOhm): ")
    r2_kohm = prompt_float("Enter R2 (kOhm): ")
    rd_kohm = prompt_float("Enter RD (kOhm): ")
    rs_kohm = prompt_float("Enter RS (kOhm): ")
    idss_ma = prompt_float("Enter IDSS (mA): ")
    vgs_off_v = prompt_float("Enter VGS(off)=VP (V, negative): ")

    errors = validate_bias_inputs(vdd_v, r1_kohm, r2_kohm, rd_kohm, rs_kohm, idss_ma, vgs_off_v)
    if errors:
        print()
        print("INPUT ERROR:")
        for err in errors:
            print(f"- {err}")
        sys.exit(1)

    result = solve_q_point(vdd_v, r1_kohm, r2_kohm, rd_kohm, rs_kohm, idss_ma, vgs_off_v)
    print_result(result)

    try:
        out = plot_transfer_and_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vgs_off_v, result)
        print(f"Plot saved to: {out}")
    except ModuleNotFoundError as e:
        print(f"Plot skipped: {e}. Install matplotlib to generate the plot.")


if __name__ == "__main__":
    main()
