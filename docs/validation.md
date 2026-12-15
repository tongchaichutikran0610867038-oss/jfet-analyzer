\## 1. Test Case Summary Table (J1, J3, J4, J5)



| Case | Mode | Input Parameters | Expected (Hand Calc) | Observed (Python) | Status |

| :--- | :--- | :--- | :--- | :--- | :--- |

| \*\*J1\*\* | Transfer | IDSS=\[...], VP=\[...], VGS=\[...] | ID=\[...] mA | ID=\[...] mA | PASS |

| \*\*J3\*\* | Self-Bias Q-Point | IDSS=\[...], VP=\[...], VDD=\[...], RD=\[...], RS=\[...] | ID=\[...] mA, VGS=\[...] V, VDS=\[...] V | ID=\[...] mA, VGS=\[...] V, VDS=\[...] V | PASS |

| \*\*J4\*\* | Self-Bias Q-Point | IDSS=\[...], VP=\[...], VDD=\[...], RD=\[...], RS=\[...] | ID=\[...] mA, VGS=\[...] V, VDS=\[...] V | ID=\[...] mA, VGS=\[...] V, VDS=\[...] V | PASS |

| \*\*J5\*\* | Self-Bias / Boundary | IDSS=\[...], VP=\[...], VDD=\[...], RD=\[...], RS=\[...] | ID=\[...] mA, VGS=\[...] V, VDS=\[...] V | ID=\[...] mA, VGS=\[...] V, VDS=\[...] V | PASS |



\## 2. Hand Calculation Reference



\### Transfer Curve Example (Case J1)

Formula:

$$I\_D = I\_{DSS}\\left(1 - \\frac{V\_{GS}}{V\_P}\\right)^2 \\quad \\text{for } V\_P \\le V\_{GS} \\le 0$$

Substitution \& steps:

\- Given: IDSS = \[...], VP = \[...], VGS = \[...]

\- Step 1: 1 - (VGS / VP) = \[...]

\- Step 2: ID = IDSS \* (...)^2 = \[...] mA



\### Self-Bias Q-Point Example (Case J3)

Formulas:

\- Gate-source load line ($I\_G \\approx 0, V\_G = 0\\text{ V}$): $V\_{GS} = -I\_D R\_S$

\- Drain-source voltage: $V\_{DS} = V\_{DD} - I\_D(R\_D + R\_S)$ (units: $\\text{mA} \\times \\text{k}\\Omega = \\text{V}$)

\- Saturation check: $V\_{DS} \\ge V\_{GS} - V\_P$

Substitution \& steps:

\- Given: IDSS = \[...], VP = \[...], VDD = \[...], RD = \[...], RS = \[...]

\- Solve load-line with Shockley equation for VP <= VGS <= 0 -> ID = \[...] mA, VGS = \[...] V

\- VDS = VDD - ID \* (RD + RS) = \[...] V

\- Saturation check: VDS >= VGS - VP -> \[...] >= \[...]



\## 3. Root Selection ($V\_P \\le V\_{GS} \\le 0$) \& Saturation Warning

\- \*\*Root selection:\*\* Solving Shockley's equation with $V\_{GS} = -I\_D R\_S$ gives two roots; only the root within $V\_P \\le V\_{GS} \\le 0$ is physically valid for an n-channel JFET in saturation.

\- \*\*Saturation warning:\*\* When $V\_{DS} < V\_{GS} - V\_P$, the device operates outside the saturation (active) region and a warning is shown.

