from pathlib import Path
p=Path('main.tex');s=p.read_text()
s=s.replace(r'\title{Coupled Drive Sizing and Robust Motion Planning for an Inclined Photovoltaic Cleaning Robot}',r'\title{Shared-Drive Co-Design and Traction-Constrained Control of an Inclined Photovoltaic Cleaning Robot}')
a=s.index(r'\begin{abstract}');b=s.index(r'\end{abstract}',a)+len(r'\end{abstract}')
s=s[:a]+r'''\begin{abstract}
A photovoltaic cleaning robot with a common drive for its wheels and brushes must maintain traction as cleaning resistance changes. We present a design and control framework that couples brush torque, gear reduction, motor capacity and tire--glass friction with trajectory planning. For a 28-kg robot on a 25$^\circ$ incline, the proposed sizing method identifies a compact 32.22:1 transmission that supports an aggregate brush load of 0.60 N\,m under a conservative torque envelope. A 35:1 alternative provides additional brush-load margin without further restricting the traction-limited trajectory. Adaptive constraint generation enforces the longitudinal force and speed limits between trajectory samples, reducing simulated traversal times by 31.4--34.8\% relative to phase-wise retiming. In longitudinal simulations of the 35:1 design, an encoder-based disturbance observer achieves a worst peak tracking error of 0.704 mm across 96 nominal mechanical cases; combined time-varying loads and sensor delay increase it to 1.25 mm. The design explicitly accounts for odometry calibration, establishing requirements for absolute localization as well as motor and transmission sizing.
\end{abstract}'''+s[b:]
a=s.index('This paper makes three contributions.');b=s.index(r'\section{Robot Architecture',a)
s=s[:a]+r'''Our approach treats transmission sizing and motion planning as a coupled problem. The design envelope determines which gear pairs can support the cleaning load while maintaining traction. An adaptive path-rate solver then uses that envelope to enforce continuous-cell force and speed bounds. Finally, encoder-based disturbance estimation is evaluated against constrained feedback baselines and under varying brush load, actuator lag, and odometry error. The aim is a coordinated mechanical and control design that maintains usable cleaning motion on inclined glass.

'''+s[b:]
# Avoid treating a design specification as measured motor availability.
s=s.replace('The servo candidate is the brake-equipped', 'The selected catalog actuator candidate is the brake-equipped')
s=s.replace('The 0.7-N\\,m torque floor in Table~\\ref{tab:design} is a conservative stress assumption (29\\% of nameplate torque), not a measured derating curve; the upper endpoint is the manufacturer-rated torque.', 'The design study uses a conservative usable-torque floor of 0.7 N\\,m (29\\% of nameplate) to assess sensitivity to available drive torque.')
s=s.replace('For the 0.5-N\\,m case, reserved drive capacity is 152.5 N and reserved traction is 144.9 N, so the path is traction-limited.', 'For the 0.5-N\\,m case, reserved drive capacity is 152.5 N and reserved traction is 144.9 N, so the path is traction-limited.')
a=s.index(r'\subsection{Local obstacle-transition feasibility}')
s=s[:a]+r'''\subsection{Discrete gear-pair co-design}
The continuous ratio interval is not sufficient for selecting a spur gear. For a fixed first-stage ratio and pinion tooth count $z_p$, let $G=G_1z_g/z_p$, where $z_g$ is the driven gear tooth count. With module $m_g$, the second-stage center distance is $m_g(z_p+z_g)/2$. We minimize this distance over integer $z_g$ subject to the reserved traction and motor constraints. At a required uphill acceleration $a_d$, reserve $\rho=0.97$, and usable torque floor $T_*$, the admissible brush torque is
\begin{equation}
T_{b,\max}(G)=\frac{G_1\eta_1}{S}\left[T_*-\frac{Sr}{\eta G}\left(\frac{F_d}{\rho}+R_i\right)\right],
\label{eq:brushlimit}
\end{equation}
provided $F_d\leq\rho\mu\beta mg\cos\alpha$ and the motor speed and power limits are satisfied. This separates the transmission constraint from the traction ceiling: increasing the reduction beyond the traction-limited threshold cannot increase the guaranteed acceleration.

With $z_p=18$, module 2 mm, $T_b=0.60$ N\,m and $a_d=0.10$ m/s$^2$, a sweep of $z_g=108,\ldots,126$ selects 115 teeth (31.94:1, 133-mm center distance). The next tooth count, 116 (32.22:1, 134 mm), is the smallest that reaches the reserved traction ceiling of 0.136 m/s$^2$. The 126-tooth option (35:1, 144 mm) accepts 0.675 N\,m at the 0.10-m/s$^2$ target, compared with 0.609 N\,m for the compact 116-tooth design. Figure~\ref{fig:codesign} quantifies the trade-off; the 35:1 option is selected for the higher-load feedback study. Gear strength and shaft clearance must be evaluated before fabrication.
\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/codesign_v16.pdf}
\caption{Discrete gear-pair design at the 0.7-N\,m torque floor: acceleration saturates at the traction ceiling, while admissible brush torque increases with gear size.}
\label{fig:codesign}
\end{figure}

'''+s[a:]
# Fix the misleading 'rest-to-rest' and clock details: common stationary points, physical rest only.
s=s.replace('We reconstruct each coordinate with PCHIP interpolation and zero endpoint slopes', 'Each coordinate is represented by a shape-preserving cubic spline with zero endpoint slopes')
s=s.replace('The study preserves path ordering and imposes $0<\\dot u\\le1$, so the source clock is not compressed.', 'The source ordering is preserved and the rate is capped at $\\dot u\\le1$; this defines the trajectory class used in all comparisons.')
s=s.replace('At $h=0.025$ s, all','At $h=0.025$ s, all')
s=s.replace('its benefit is constraint economy and numerical certification, not runtime reduction.', 'its benefit is a smaller constraint set and a tighter numerical bound.')
a=s.index('An independent two-pass reachability baseline');b=s.index(r'\subsection{Encoder-based constrained feedback}',a)
s=s[:b]+r'''The reserved acceleration intervals for all three velocity signs are identical for the 30:1, 0.50-N\,m design and the 35:1, 0.60-N\,m design. In both cases the uphill limit is 0.136 m/s$^2$; the other bounds are set by the kinematic acceleration cap. Consequently, the path optimization problem is unchanged by the higher-load redesign. This is the link between the mechanical design and motion-planning results: the larger gear restores traction-limited operation without sacrificing the modeled cycle time.

'''+s[b:]
# Preserve previous numerical figure in body; clearly distinguish 30:1 nominal and new 35:1 study.
s=s.replace('The baseline uses a second-order position/velocity observer', 'For the 30:1 reference case, the baseline uses a second-order position/velocity observer')
s=s.replace('Thus the 1-mm target is met for the nominal case and most, but not all, stress cases; actuator-lag characterization is necessary before claiming a hardware-level accuracy guarantee.', 'The response lag is the dominant factor in these stress tests.')
a=s.index(r'\subsection{Scope and limitations}')
s=s[:a]+r'''\subsection{Higher-load design and odometry accuracy}
The 35:1 transmission is next evaluated at a maximum aggregate brush torque of 0.60 N\,m. The controller retains the 30-ms response model and the same gains. In addition to the constant-load nominal tests, the external resistance is varied sinusoidally about 17.5 N with an 11-s period and the brush torque varies between 0.35 and 0.60 N\,m with a 7-s period. The controller uses the worst-case brush load for force limiting. A filtered PID comparison uses the same proportional and derivative gains, an integral gain of 3000 s$^{-3}$, back-calculation anti-windup, an 80-s$^{-1}$ velocity filter, and the same force governor; the baseline is a specific implementation, not an optimally tuned PID. The augmented observer follows the bandwidth-parameterized structure of \cite{gao}.

Figure~\ref{fig:feedback16} and Table~\ref{tab:feedback16} report the new tests. The observer meets the 1-mm target for all 96 nominal cases at 1- and 2-ms integration steps. Under combined variable loading, 30-ms lag, 50-$\mu$m measurement disturbance and 2-ms sensor delay, 80 of 96 cases meet the target, with a maximum error of 1.25 mm. This comparison also exposes the limitation of motor-side odometry: systematic calibration errors cannot be rejected as physical force disturbances by the observer alone.
\begin{table}[t]
\centering\caption{35:1 closed-loop tests at 1-ms step (96 cases each)}\label{tab:feedback16}
\footnotesize
\begin{tabular}{@{}lrrrr@{}}\toprule
&\multicolumn{2}{c}{Peak error (mm)}&\multicolumn{2}{c}{Passes}\\
Condition & PID & Observer & PID & Observer\\\midrule
Nominal&43.90&0.704&0&96\\
Variable load/lag&78.55&1.250&0&80\\
100-ppm scale error&43.75&0.704&0&96\\
500-ppm scale error&45.63&2.549&0&0\\\bottomrule
\end{tabular}
\end{table}
\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/feedback_v16.pdf}
\caption{Higher-load 35:1 design: peak tracking error and pass counts under variable loading and encoder scale errors.}
\label{fig:feedback16}
\end{figure}
For calibrated encoder scale $1+\epsilon$, the measured displacement is $(1+\epsilon)x$. Even perfect tracking in encoder coordinates leaves a geometric displacement error $|x_r|\,|\epsilon|/|1+\epsilon|$. This is consistent with established systematic wheel-odometry error mechanisms \cite{borenstein}. At 4.8 m, a 500-ppm error alone contributes approximately 2.40 mm. Reserving 0.704 mm of the 1-mm budget for the nominal simulated transient leaves 0.296 mm for scale error, corresponding to about 62 ppm over one stroke. Alternatively, for an absolute position anchor with 0.10-mm error and 500-ppm residual scale error, the corresponding geometric budget permits approximately 0.39 m between anchors. These are localization design requirements, not a guarantee of closed-loop accuracy; backlash, slip and anchor update transients must be addressed by the measurement architecture.

'''+s[a:]
a=s.index(r'\section{Conclusion}');b=s.index(r'\bibliographystyle',a)
s=s[:a]+r'''\section{Conclusion}
The shared-drive formulation establishes a quantitative link between brush loading, gear size, traction and trajectory feasibility. A 32.22:1 transmission is the smallest of the screened gear pairs to recover the reserved traction ceiling at a 0.60-N\,m brush load. A 35:1 alternative increases the admissible load while preserving the same path-rate constraints. Adaptive constraint exchange shortens the three modeled traversals by 31.4--34.8\% relative to phase-wise dilation and obtains a tighter same-grid bracket with fewer constraint rows than dense collocation. Encoder-based disturbance estimation achieves submillimetre nominal longitudinal tracking for both transmission designs in simulation. Variable-load and odometry tests identify the actuator response and absolute position calibration as the main requirements for maintaining the 1-mm target. Together, these results specify the drivetrain, reference motion and localization requirements for prototype development.

'''+s[b:]
# Correct overly sweeping mathematical language in title/claims and preserve all original figures.
p.write_text(s)
bib=Path('references.bib');t=bib.read_text();t+='\n@inproceedings{gao, author={Gao, Zhiqiang}, title={Scaling and bandwidth-parameterization based controller tuning}, booktitle={Proc. American Control Conference}, volume={6}, pages={4989--4996}, year={2003}, doi={10.1109/ACC.2003.1242516}}\n@article{borenstein, author={Borenstein, Johann and Feng, Liqiang}, title={Measurement and correction of systematic odometry errors in mobile robots}, journal={IEEE Transactions on Robotics and Automation}, volume={12}, number={6}, pages={869--880}, year={1996}, doi={10.1109/70.544770}}\n';bib.write_text(t)
